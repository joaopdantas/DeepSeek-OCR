# DeepSeek-OCR Python Server

This directory contains the Python server that runs the DeepSeek-OCR model locally.

## Prerequisites

Before you begin, make sure you have:

1. **Python 3.12.9** (recommended) or Python 3.8+
2. **CUDA 11.8** and compatible NVIDIA GPU (highly recommended)
   - The model can run on CPU but will be significantly slower
3. **At least 8GB of GPU VRAM** (or 16GB+ RAM for CPU mode)

## Installation

### Step 1: Create a Virtual Environment

```bash
# Navigate to the python-server directory
cd python-server

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** Installing `flash-attn==2.7.3` requires:
- CUDA toolkit installed
- Compilation tools (gcc, g++, etc.)

If you encounter issues with flash-attn, you can try:
```bash
pip install flash-attn --no-build-isolation
```

Or skip it and the model will fall back to standard attention (slower):
```bash
# Remove flash-attn from requirements.txt before installing
```

### Step 3: Test the Installation

```bash
python test_ocr.py
```

This will:
- Check if CUDA is available
- Load the DeepSeek-OCR model
- Verify everything is working

**First run will download the model (~6GB), so it may take several minutes.**

## Running the Server

Once installation is complete and tested:

```bash
python server.py
```

The server will:
1. Load the DeepSeek-OCR model (takes 1-2 minutes)
2. Start on port 5000
3. Accept OCR requests at `http://localhost:5000/ocr`

### Server Endpoints

#### `GET /health`
Health check endpoint to verify the server is running and model is loaded.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

#### `POST /ocr`
Process OCR on uploaded images.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body:
  - `file`: Image file (PNG, JPG, etc.)
  - `prompt`: (Optional) Custom prompt for OCR

**Response:**
```json
{
  "result": "Extracted text...",
  "status": "success"
}
```

## Troubleshooting

### CUDA Out of Memory

If you get CUDA out of memory errors:
1. Close other GPU-intensive applications
2. Reduce image resolution before uploading
3. Consider using CPU mode (edit `server.py` to force CPU)

### Model Loading Issues

If the model fails to load:
```bash
# Clear Hugging Face cache and re-download
rm -rf ~/.cache/huggingface/hub
python test_ocr.py
```

### Flash Attention Installation Fails

Flash attention is optional but improves performance. If installation fails:
1. Remove `flash-attn==2.7.3` from `requirements.txt`
2. Reinstall: `pip install -r requirements.txt`

The model will still work, just slightly slower.

### Server Doesn't Start

Make sure:
- Virtual environment is activated
- All dependencies are installed
- Port 5000 is not in use: `lsof -i :5000`

## Performance Tips

1. **Use GPU**: CUDA is significantly faster than CPU
2. **Batch Processing**: Process multiple images in sequence rather than restarting the server
3. **Image Resolution**: Smaller images process faster
4. **Model Caching**: Keep the server running to avoid reload time

## Hardware Requirements

### Minimum (CPU):
- 16GB RAM
- Modern multi-core CPU
- Processing time: 30-60 seconds per image

### Recommended (GPU):
- NVIDIA GPU with 8GB+ VRAM
- 8GB+ RAM
- CUDA 11.8+
- Processing time: 2-5 seconds per image

## Environment Variables

You can customize the server with environment variables:

```bash
# Change server port
PORT=8000 python server.py
```

## Next Steps

Once the server is running, start your Next.js app:

```bash
# In a new terminal, from the root directory
npm run dev
```

The Next.js app will automatically connect to the Python server at `http://localhost:5000`.
