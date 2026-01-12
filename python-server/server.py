from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
from vllm import LLM, SamplingParams
from pdf2image import convert_from_path
from transformers import AutoModel, AutoTokenizer
import io
import os
import tempfile
import warnings

try:
    import torch
except ImportError:
    torch = None

try:
    from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor  # type: ignore
    _DEEPSEEK_LOGITS_PROCESSORS = [NGramPerReqLogitsProcessor]
except ModuleNotFoundError:
    NGramPerReqLogitsProcessor = None  # type: ignore
    _DEEPSEEK_LOGITS_PROCESSORS = []
    warnings.warn(
        "vLLM DeepSeek-OCR logits processor not found. "
        "Install the latest vLLM nightly to enable n-gram constraint handling.",
        RuntimeWarning,
    )

app = Flask(__name__)
CORS(app)

# Global variables to store the model/backends
llm = None
llm_backend = None  # "vllm" or "transformers"
hf_tokenizer = None
hf_model = None
hf_device = None
runtime_device = None

def load_model():
    """Load the DeepSeek-OCR model using vLLM or fallback to Transformers."""
    global llm, llm_backend, hf_tokenizer, hf_model, hf_device, runtime_device

    print("Loading DeepSeek-OCR model...")
    print("This may take a few minutes on first run...")
    force_cpu = os.environ.get("FORCE_CPU", "").lower() in ("1", "true", "yes")
    gpu_available = bool(torch and torch.cuda.is_available())
    use_cpu = force_cpu or not gpu_available
    runtime_device = "cpu" if use_cpu else "cuda"

    if not _DEEPSEEK_LOGITS_PROCESSORS:
        print(
            "DeepSeek-specific logits processor not available. "
            "Proceeding without n-gram constraints."
        )

    def _load_vllm():
        if use_cpu:
            print("Running vLLM in CPU mode (dtype=float32). Expect significantly slower inference.")
        llm_kwargs = dict(
            model="deepseek-ai/DeepSeek-OCR",
            enable_prefix_caching=True,
            mm_processor_cache_gb=2,
            logits_processors=_DEEPSEEK_LOGITS_PROCESSORS,
            gpu_memory_utilization=0.92,
            max_model_len=8192,
            max_num_seqs=4,
            enforce_eager=False,
            tensor_parallel_size=1,
            dtype="float32" if use_cpu else "bfloat16",
        )
        if use_cpu:
            llm_kwargs["device"] = "cpu"

        while True:
            try:
                return LLM(**llm_kwargs), "vllm"
            except TypeError as exc:
                message = str(exc)
                if "mm_processor_cache_gb" in message and "mm_processor_cache_gb" in llm_kwargs:
                    warnings.warn(
                        "Installed vLLM does not support mm_processor_cache_gb; retrying without it.",
                        RuntimeWarning,
                    )
                    llm_kwargs.pop("mm_processor_cache_gb", None)
                    continue
                if "logits_processors" in message and "logits_processors" in llm_kwargs:
                    warnings.warn(
                        "Installed vLLM does not support logits_processors; falling back to default decoding.",
                        RuntimeWarning,
                    )
                    llm_kwargs.pop("logits_processors", None)
                    continue
                raise

    def _load_transformers():
        if torch is None:
            raise RuntimeError("PyTorch is required for the Transformers fallback.")
        dtype = torch.float32 if use_cpu else torch.bfloat16
        device = "cpu" if use_cpu else "cuda"
        if use_cpu:
            print("Running Transformers fallback in CPU mode. Expect slow inference.")
        else:
            print("Running Transformers fallback on GPU.")

        tokenizer = AutoTokenizer.from_pretrained(
            "deepseek-ai/DeepSeek-OCR",
            trust_remote_code=True,
        )

        model_kwargs = dict(
            trust_remote_code=True,
            use_safetensors=True,
            torch_dtype=dtype,
        )
        if not use_cpu:
            model_kwargs["_attn_implementation"] = "eager"

        model = AutoModel.from_pretrained("deepseek-ai/DeepSeek-OCR", **model_kwargs)
        if not use_cpu:
            model = model.cuda()
        model = model.eval()
        return tokenizer, model, device

    try:
        llm, llm_backend = _load_vllm()
        print("Model loaded successfully with vLLM!")
        return
    except ValueError as exc:
        message = str(exc)
        if "not supported" not in message:
            raise
        warnings.warn(
            "vLLM build does not support DeepSeek-OCR architecture. Falling back to Transformers.",
            RuntimeWarning,
        )

    hf_tokenizer, hf_model, hf_device = _load_transformers()
    llm_backend = "transformers"
    print("Model loaded successfully with Transformers fallback!")

def process_pdf(pdf_path, dpi=300):
    """Convert PDF to images"""
    print(f"Converting PDF to images at {dpi} DPI...")
    images = convert_from_path(pdf_path, dpi=dpi)
    print(f"Converted PDF to {len(images)} pages")
    return images

def process_image_file(file_path):
    """Load and convert image file to RGB"""
    image = Image.open(file_path)
    if image.mode != 'RGB':
        image = image.convert('RGB')
    return image

def _transformers_infer(images, prompt, temp_dir, base_size, image_size, crop_mode):
    """Run inference using the Transformers fallback."""
    results = []

    for idx, image in enumerate(images):
        temp_image_path = os.path.join(temp_dir, f"transformers_input_{idx}.png")
        if image.mode != "RGB":
            image = image.convert("RGB")
        image.save(temp_image_path, "PNG")

        page_output_dir = os.path.join(temp_dir, f"output_page_{idx}")
        os.makedirs(page_output_dir, exist_ok=True)

        # Run DeepSeek-OCR inference and let it save files as it wants
        hf_model.infer(
            hf_tokenizer,
            prompt=prompt,
            image_file=temp_image_path,
            output_path=page_output_dir,
            base_size=base_size,
            image_size=image_size,
            crop_mode=crop_mode,
            save_results=True,
            test_compress=False,
        )

        # Try to find any text/markdown file in the output directory
        result_text = None
        try:
            candidates = [
                name
                for name in os.listdir(page_output_dir)
                if name.lower().endswith((".mmd", ".md", ".txt"))
            ]
            candidates.sort()  # deterministic order

            if candidates:
                first_file = os.path.join(page_output_dir, candidates[0])
                with open(first_file, "r", encoding="utf-8") as f:
                    result_text = f.read()
        except Exception as e:
            print(f"Error reading OCR result files for page {idx + 1}: {e}")

        results.append({
            "page": idx + 1 if len(images) > 1 else None,
            "text": result_text,
        })

    return results


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model_loaded": (llm is not None) or (hf_model is not None),
        "backend": llm_backend,
        "device": runtime_device,
    })

@app.route('/ocr', methods=['POST'])
def process_ocr():
    """Process OCR request for images or PDFs"""
    try:
        if llm_backend != "transformers" and llm is None:
            if hf_model is not None:
                # Transformers fallback is loaded; continue
                pass
            else:
                return jsonify({"error": "Model not loaded"}), 500
        elif llm_backend == "transformers" and hf_model is None:
            return jsonify({"error": "Model not loaded"}), 500

        # Get the file from the request
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        prompt = request.form.get('prompt', '<image>\nFree OCR.')
        dpi = int(request.form.get('dpi', 300))  # DPI for PDF conversion
        base_size = int(request.form.get('base_size', 1024))
        image_size = int(request.form.get('image_size', 640))
        crop_mode = request.form.get('crop_mode', 'true').lower() in ('1', 'true', 'yes')

        # Get file extension
        filename = file.filename.lower() if file.filename else ''
        is_pdf = filename.endswith('.pdf')

        # Create temporary directory for processing
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_file_path = os.path.join(temp_dir, 'input_file')
            file.save(temp_file_path)

            print(f"Processing {'PDF' if is_pdf else 'image'} with prompt: {prompt}")

            # Process based on file type
            if is_pdf:
                # Convert PDF to images
                images = process_pdf(temp_file_path, dpi=dpi)
            else:
                # Load single image
                images = [process_image_file(temp_file_path)]

            print(f"Processing {len(images)} image(s)...")

            if llm_backend == "transformers":
                results = _transformers_infer(
                    images,
                    prompt,
                    temp_dir,
                    base_size,
                    image_size,
                    crop_mode,
                )
            else:
                # Prepare batch input for vLLM
                model_input = []
                for image in images:
                    model_input.append({
                        "prompt": prompt,
                        "multi_modal_data": {"image": image}
                    })

                # Configure sampling parameters
                sampling_param = SamplingParams(
                    temperature=0.0,
                    max_tokens=8192,
                    extra_args=dict(
                        ngram_size=30,
                        window_size=90,
                        whitelist_token_ids={128821, 128822},  # whitelist: <td>, </td>
                    ),
                    skip_special_tokens=False,
                )

                # Generate OCR output
                model_outputs = llm.generate(model_input, sampling_param)

                # Extract results
                results = []
                for idx, output in enumerate(model_outputs):
                    result_text = output.outputs[0].text
                    results.append({
                        "page": idx + 1 if is_pdf else None,
                        "text": result_text
                    })

            print(f"OCR completed successfully for {len(results)} page(s)")

            # Return combined result
            if len(results) == 1:
                return jsonify({
                    "result": results[0]["text"],
                    "status": "success"
                })
            else:
                return jsonify({
                    "results": results,
                    "total_pages": len(results),
                    "status": "success"
                })

    except Exception as e:
        print(f"Error processing OCR: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Load model on startup
    load_model()

    # Run the server
    port = int(os.environ.get('PORT', 5000))

    # Get local IP addresses
    import socket
    hostname = socket.gethostname()
    try:
        local_ip = socket.gethostbyname(hostname)
    except:
        local_ip = "unknown"

    print(f"\n{'='*60}")
    print(f"Flask Server Starting")
    print(f"{'='*60}")
    print(f"Port: {port}")
    print(f"\nLocal access:")
    print(f"  http://localhost:{port}")
    print(f"  http://127.0.0.1:{port}")
    print(f"\nNetwork access:")
    print(f"  http://{local_ip}:{port}")
    print(f"\nEndpoints:")
    print(f"  GET  /health - Health check")
    print(f"  POST /ocr    - OCR processing (supports images and PDFs)")
    print(f"\nSupported formats:")
    print(f"  Images: PNG, JPG, JPEG, BMP, GIF, TIFF, WebP")
    print(f"  Documents: PDF")
    print(f"{'='*60}\n")

    app.run(host='0.0.0.0', port=port, debug=False)
