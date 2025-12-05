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

#### Quick CUDA 11.8 Setup (Recommended)

If you have an NVIDIA GPU with CUDA 11.8 drivers, you can install the entire matching PyTorch stack plus the project requirements in one go:

```bash
pip install --upgrade --force-reinstall \
  torch==2.5.1+cu118 torchaudio==2.5.1+cu118 torchvision==0.20.1+cu118 xformers==0.0.28.post3 \
  --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
python test_ocr.py
```

For CPU-only systems, drop the `+cu118` suffix and use the default or CPU index (e.g. `https://download.pytorch.org/whl/cpu`).

To run the server on CPU (extremely slow, but useful for validation) set `FORCE_CPU=1` before launching:

```bash
FORCE_CPU=1 python server.py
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
  - `dpi`: (Optional) DPI for PDF conversion (default 300)
  - `base_size`, `image_size`, `crop_mode`: (Optional) Advanced resolution controls used by the Transformers fallback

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

### `vllm.model_executor.models.deepseek_ocr` Missing

If `python server.py` fails with `ModuleNotFoundError: No module named 'vllm.model_executor.models.deepseek_ocr'`, your vLLM build predates the DeepSeek-specific logits processor. The server now degrades gracefully (it will simply skip the n-gram constraint), but you can regain the tighter decoding by installing the nightly vLLM wheels:

```bash
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly
pip install -r requirements.txt
```

### `mm_processor_cache_gb` TypeError

Older vLLM releases also lack the `mm_processor_cache_gb` and `logits_processors` arguments. The server automatically retries without these options (you'll see warnings), but for best performance keep vLLM updated (`pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly`).

### vLLM Unsupported Architecture (Transformers Fallback)

If vLLM raises `ValueError: Model architectures ['DeepseekOCRForCausalLM'] are not supported for now`, the server automatically falls back to a pure Transformers pipeline (the same one used in `test_ocr.py`). You will see a warning and inference will run—albeit more slowly—without vLLM. To get back to the faster vLLM backend, upgrade to a release/nightly that advertises DeepSeek-OCR support.

### `LlamaFlashAttention2` ImportError

If you see `cannot import name 'LlamaFlashAttention2' from 'transformers.models.llama.modeling_llama'`, the installed `transformers` package is outside the supported range (the DeepSeek remote code requires the legacy `LlamaFlashAttention2` class that only exists in 4.34–4.47). Reinstall within that range:

```bash
pip install --upgrade "transformers>=4.34.0,<4.48"
pip install -r requirements.txt
```

### Torch / Torchaudio / XFormers Version Mismatch

`vllm`, `xformers`, `torchvision`, and `torchaudio` all pin **exact** PyTorch versions. Mixing builds causes resolver errors such as:

- `torchaudio 2.6.0 requires torch==2.6.0`
- `vllm 0.7.0 requires torch==2.5.1`
- `xformers 0.0.28.post3 requires torch==2.5.1`
- `torchvision 0.20.1 requires torch==2.5.1`

Pick a stack and reinstall every component in that stack **before** running `pip install -r requirements.txt`:

```bash
# Stack A: default vLLM 0.7.x / xformers 0.0.28 (CUDA 11.8 wheels)
pip install --upgrade --force-reinstall \
  torch==2.5.1 torchaudio==2.5.1 torchvision==0.20.1 xformers==0.0.28.post3 \
  --index-url https://download.pytorch.org/whl/cu118

# Stack B: newer vLLM releases (>=0.12) that expect PyTorch 2.6
pip install --upgrade --force-reinstall \
  torch==2.6.0 torchaudio==2.6.0 torchvision==0.21.0 xformers==0.0.29 \
  --index-url https://download.pytorch.org/whl/cu118

# CPU-only wheels (pick the versions that match the stack you chose)
pip install --upgrade --force-reinstall torch==2.5.1 torchaudio==2.5.1 torchvision==0.20.1 xformers==0.0.28.post3
```

After installing a consistent stack, rerun `pip install -r requirements.txt`. Always keep these packages on matching versions to avoid resolver complaints.

### `torchvision::nms` Operator Missing

If `test_ocr.py` fails with `operator torchvision::nms does not exist`, your `torchvision` wheel was built without the custom C++/CUDA ops. Reinstall it (matching your torch version) from the official PyTorch wheels index:

```bash
# Example for torch==2.5.1 CUDA 11.8 build
pip install --upgrade --force-reinstall \
  torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu118

# CPU-only wheels live on the CPU index
pip install --upgrade --force-reinstall \
  torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu
```

After reinstalling, run `python - <<'PY'` to verify the operator exists:

```bash
python - <<'PY'
import torch, torchvision
print(torch.__version__, torchvision.__version__)
from torchvision.ops import nms
print("nms ok")
PY
```

Once verification passes, rerun `python test_ocr.py`.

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
