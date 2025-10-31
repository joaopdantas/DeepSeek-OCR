from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor
from pdf2image import convert_from_path
import io
import os
import tempfile

app = Flask(__name__)
CORS(app)

# Global variable to store the model
llm = None

def load_model():
    """Load the DeepSeek-OCR model using vLLM"""
    global llm

    print("Loading DeepSeek-OCR model with vLLM...")
    print("This may take a few minutes on first run...")

    # Initialize vLLM model optimized for RTX 3090 (24GB VRAM)
    # This configuration maximizes throughput and speed
    llm = LLM(
        model="deepseek-ai/DeepSeek-OCR",
        enable_prefix_caching=True,  # Cache common prompts for faster repeat requests
        mm_processor_cache_gb=2,  # Cache vision processing (2GB for multi-modal)
        logits_processors=[NGramPerReqLogitsProcessor],
        gpu_memory_utilization=0.92,  # Use 92% of 24GB = ~22GB for vLLM
        max_model_len=8192,  # Support full context (8K tokens)
        max_num_seqs=4,  # Process up to 4 requests in parallel
        enforce_eager=False,  # Enable CUDA graphs for 10-30% speedup
        tensor_parallel_size=1,  # Single GPU
        dtype="bfloat16",  # Optimal precision for RTX 3090
    )

    print("Model loaded successfully!")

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

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model_loaded": llm is not None
    })

@app.route('/ocr', methods=['POST'])
def process_ocr():
    """Process OCR request for images or PDFs"""
    try:
        if llm is None:
            return jsonify({"error": "Model not loaded"}), 500

        # Get the file from the request
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        prompt = request.form.get('prompt', '<image>\nFree OCR.')
        dpi = int(request.form.get('dpi', 300))  # DPI for PDF conversion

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

            # Prepare batch input for vLLM
            model_input = []
            for idx, image in enumerate(images):
                model_input.append({
                    "prompt": prompt,
                    "multi_modal_data": {"image": image}
                })

            print(f"Processing {len(images)} image(s)...")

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
