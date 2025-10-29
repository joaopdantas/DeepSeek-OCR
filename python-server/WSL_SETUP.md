# DeepSeek-OCR Server - WSL Setup Guide

This guide will help you set up the DeepSeek-OCR server in WSL (Windows Subsystem for Linux) using the official vLLM implementation.

## Why WSL?

vLLM (the official DeepSeek-OCR implementation) doesn't support Windows directly, but works perfectly in WSL. This gives you:
- ✅ Official vLLM implementation
- ✅ Full PDF support
- ✅ Better performance
- ✅ Batch processing capabilities

## Prerequisites

- Windows 10/11 with WSL2 installed
- At least 16GB RAM (32GB recommended for better performance)
- GPU support is optional but recommended for faster processing

## Setup Instructions

### 1. Open WSL Terminal

Open your WSL terminal (Ubuntu recommended). You can do this by:
- Opening Windows Terminal and selecting your WSL distribution
- Or running `wsl` in PowerShell/Command Prompt

### 2. Navigate to Project Directory

```bash
# Access your Windows files from WSL
cd /mnt/c/Users/leona/Documents/projects/deepseek-ocr/python-server
```

### 3. Run Setup Script

```bash
# Make the script executable
chmod +x setup_wsl.sh

# Run the setup script
./setup_wsl.sh
```

The script will:
- Install system dependencies (Python, poppler-utils for PDF support)
- Create a Python virtual environment
- Install vLLM from nightly builds
- Install all required Python packages

**Note:** The installation may take 10-15 minutes as vLLM is a large package.

### 4. Activate Virtual Environment

```bash
source venv/bin/activate
```

### 5. Start the Server

```bash
python server.py
```

The first run will download the DeepSeek-OCR model (~4GB), which may take several minutes.

## Accessing the Server from Windows

Once the server is running in WSL, you can access it from Windows at:
- `http://localhost:5000` (from Windows browser or applications)
- `http://127.0.0.1:5000`

## API Endpoints

### Health Check
```bash
GET http://localhost:5000/health
```

### OCR Processing
```bash
POST http://localhost:5000/ocr
Content-Type: multipart/form-data

Parameters:
- file: Image or PDF file
- prompt: (optional) OCR prompt (default: "<image>\nFree OCR.")
- dpi: (optional) DPI for PDF conversion (default: 300)
```

## Supported File Formats

- **Images:** PNG, JPG, JPEG, BMP, GIF, TIFF, WebP
- **Documents:** PDF (multi-page supported)

## Example Usage

### Test with curl from Windows PowerShell:
```powershell
# Health check
curl http://localhost:5000/health

# OCR an image
curl -X POST -F "file=@C:\path\to\your\image.png" http://localhost:5000/ocr

# OCR a PDF
curl -X POST -F "file=@C:\path\to\your\document.pdf" -F "dpi=300" http://localhost:5000/ocr
```

### Test with curl from WSL:
```bash
# Health check
curl http://localhost:5000/health

# OCR an image
curl -X POST -F "file=@/mnt/c/path/to/your/image.png" http://localhost:5000/ocr

# OCR a PDF with custom prompt
curl -X POST -F "file=@/mnt/c/path/to/your/document.pdf" \
     -F "prompt=<image>\n<|grounding|>Convert the document to markdown." \
     -F "dpi=300" http://localhost:5000/ocr
```

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, set a different port:
```bash
PORT=5001 python server.py
```

### Out of Memory
If you run out of memory during model loading:
- Close other applications
- Ensure you have at least 16GB RAM available
- Consider using a smaller batch size in the code

### vLLM Installation Issues
If vLLM installation fails:
```bash
# Try installing with specific CUDA version (if you have NVIDIA GPU)
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly

# Or check vLLM documentation for latest installation instructions
```

### PDF Processing Errors
If PDF processing fails, ensure poppler-utils is installed:
```bash
sudo apt install poppler-utils
```

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

## Performance Tips

1. **Use GPU if available:** vLLM will automatically use NVIDIA GPUs if detected
2. **Adjust DPI for PDFs:** Lower DPI (200-250) is faster but less accurate for small text
3. **Batch processing:** Send multiple images in separate requests for parallel processing
4. **Keep server running:** The first OCR after startup is slower; subsequent requests are much faster

## Accessing from Your Next.js App

Your Next.js app running on Windows can access the WSL server at `http://localhost:5000`. No special configuration needed!

Example fetch from Next.js:
```typescript
const formData = new FormData();
formData.append('file', file);
formData.append('prompt', '<image>\nFree OCR.');

const response = await fetch('http://localhost:5000/ocr', {
  method: 'POST',
  body: formData,
});

const result = await response.json();
console.log(result.result); // OCR text
```

## Additional Resources

- [DeepSeek-OCR GitHub](https://github.com/deepseek-ai/DeepSeek-OCR)
- [vLLM Documentation](https://docs.vllm.ai/)
- [DeepSeek-OCR Hugging Face](https://huggingface.co/deepseek-ai/DeepSeek-OCR)
