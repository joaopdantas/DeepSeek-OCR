from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import torch
from transformers import AutoModel, AutoTokenizer
import io
import base64
import os

app = Flask(__name__)
CORS(app)

# Global variables to store the model and tokenizer
model = None
tokenizer = None

def load_model():
    """Load the DeepSeek-OCR model and tokenizer"""
    global model, tokenizer

    print("Loading DeepSeek-OCR model...")
    print("This may take a few minutes on first run...")

    model_name = "deepseek-ai/DeepSeek-OCR"

    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

    # Load model - adjust device based on your hardware
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")

    model = AutoModel.from_pretrained(
        model_name,
        trust_remote_code=True,
        torch_dtype=torch.bfloat16 if device == "cuda" else torch.float32
    )

    if device == "cuda":
        model = model.cuda()

    model.eval()
    print("Model loaded successfully!")

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None
    })

@app.route('/ocr', methods=['POST'])
def process_ocr():
    """Process OCR request"""
    try:
        if model is None or tokenizer is None:
            return jsonify({"error": "Model not loaded"}), 500

        # Get the file from the request
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        prompt = request.form.get('prompt', '<image>\n<|grounding|>Convert the document to markdown.')

        # Read and process the image
        image_bytes = file.read()
        image = Image.open(io.BytesIO(image_bytes))

        # Convert image to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')

        print(f"Processing image with prompt: {prompt}")

        # Process with the model
        with torch.no_grad():
            # Prepare inputs
            inputs = tokenizer(prompt, return_tensors="pt")

            # Move to appropriate device
            device = next(model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}

            # Generate output
            # Note: The exact inference method may vary based on the model's implementation
            # Check the model card for specific inference examples
            outputs = model.generate(
                **inputs,
                images=image,
                max_new_tokens=1024,
                do_sample=False
            )

            # Decode the output
            result = tokenizer.decode(outputs[0], skip_special_tokens=True)

        print(f"OCR completed successfully")

        return jsonify({
            "result": result,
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
    print(f"  POST /ocr    - OCR processing")
    print(f"{'='*60}\n")

    app.run(host='0.0.0.0', port=port, debug=False)
