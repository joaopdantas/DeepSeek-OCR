# DeepSeek OCR Application

A Next.js application that uses the DeepSeek-OCR model running locally via Python to extract text from images and PDFs using advanced AI-powered optical character recognition.

## Features

- Upload images (PNG, JPG, etc.) or PDF files
- Customize prompts for OCR processing
- Real-time image preview
- Beautiful UI built with Shadcn UI components
- Responsive design for mobile and desktop
- Dark mode support
- Local inference with DeepSeek-OCR (no API costs!)

## Architecture

This application consists of two parts:
1. **Next.js Frontend** - Modern web interface for uploading files and displaying results
2. **Python Backend** - Runs the DeepSeek-OCR model locally for inference

### Network Setup Option

**Want to run the Python server on a different machine?**

You can run the GPU-intensive Python server on a Windows PC and access it from your Mac over WiFi! See **[NETWORK_SETUP.md](./NETWORK_SETUP.md)** for complete instructions.

This is ideal if:
- Your Mac doesn't have an NVIDIA GPU
- You have a Windows PC with a powerful GPU
- Both devices are on the same network

## Getting Started

### Prerequisites

- **Node.js 18+** installed
- **Python 3.8+** (Python 3.12.9 recommended)
- **NVIDIA GPU with CUDA 11.8+** (highly recommended, CPU mode available but slow)
- **8GB+ GPU VRAM** or 16GB+ RAM for CPU mode

### Installation

#### Part 1: Set Up the Python Server

The DeepSeek-OCR model must run locally as it's not available via Hugging Face's Inference API.

1. Navigate to the python-server directory:

```bash
cd python-server
```

2. Create and activate a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate it
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate
```

3. Install Python dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** First-time installation will take 5-10 minutes and download ~6GB of model files.

4. Test the setup:

```bash
python test_ocr.py
```

This verifies that the model loads correctly.

5. Start the Python server:

```bash
python server.py
```

The server will start on port 5000. Keep this terminal window open.

**See [python-server/README.md](./python-server/README.md) for detailed Python setup instructions and troubleshooting.**

#### Part 2: Set Up the Next.js Frontend

In a **new terminal window**:

1. Navigate to the project root:

```bash
cd deepseek-ocr-app
```

2. Install Node.js dependencies:

```bash
npm install
```

3. Set up environment variables:

```bash
cp .env.example .env.local
```

The `.env.local` file should contain:
```
PYTHON_SERVER_URL=http://localhost:5000
```

4. Run the Next.js development server:

```bash
npm run dev
```

5. Open [http://localhost:3000](http://localhost:3000) in your browser

## Usage

1. **Upload a File**: Click the file input to select an image or PDF
2. **Customize Prompt** (optional): Modify the prompt in the text area. The default prompt converts documents to markdown with grounding.
3. **Process**: Click "Process Document" to submit
4. **View Results**: The OCR results will appear in the right panel

### Example Prompts

- `<image>\n<|grounding|>Convert the document to markdown.` (default)
- `<image>\nExtract all text from this image.`
- `<image>\n<|grounding|>Extract tables from this document.`

## About DeepSeek-OCR

DeepSeek-OCR is a powerful vision-language model designed for optical character recognition tasks. It can:
- Convert documents to markdown
- Extract text with high accuracy
- Handle complex layouts and tables
- Support multiple languages

Learn more: [https://huggingface.co/deepseek-ai/DeepSeek-OCR](https://huggingface.co/deepseek-ai/DeepSeek-OCR)

## Technology Stack

- **Frontend**: Next.js 15 (App Router)
- **UI Components**: Shadcn UI
- **Styling**: Tailwind CSS
- **Backend**: Flask (Python)
- **AI Model**: DeepSeek-OCR (local inference)
- **Languages**: TypeScript, Python

## API Routes

### Next.js API

**POST /api/ocr**

Proxies requests to the Python server.

**Request Body** (FormData):
- `file`: The image or PDF file to process
- `prompt`: The prompt to guide OCR processing

**Response**:
```json
{
  "result": "Extracted text content..."
}
```

### Python Server API

**GET http://localhost:5000/health**

Health check endpoint.

**POST http://localhost:5000/ocr**

Direct OCR processing endpoint.

## Troubleshooting

### "Cannot connect to Python server" Error

Make sure:
1. The Python server is running: `python server.py` in the `python-server` directory
2. The server is accessible at http://localhost:5000
3. Your `.env.local` has `PYTHON_SERVER_URL=http://localhost:5000`

### Python Server Won't Start

Common issues:
1. **Missing dependencies**: Run `pip install -r requirements.txt`
2. **Port already in use**: Change port with `PORT=8000 python server.py`
3. **CUDA errors**: If you don't have an NVIDIA GPU, the model will use CPU (slower)
4. **Out of memory**: Close other applications or use a smaller image

### Model Loading Errors

1. Delete the Hugging Face cache and retry:
   ```bash
   rm -rf ~/.cache/huggingface/hub
   python test_ocr.py
   ```

2. Check your internet connection (first run downloads ~6GB)

### Flash Attention Installation Fails

Flash attention is optional. If it fails to install:
1. Edit `python-server/requirements.txt` and remove the line `flash-attn==2.7.3`
2. Reinstall: `pip install -r requirements.txt`

The model will still work without it.

## License

MIT

## Learn More

- [Next.js Documentation](https://nextjs.org/docs)
- [Shadcn UI](https://ui.shadcn.com/)
- [DeepSeek-OCR Model](https://huggingface.co/deepseek-ai/DeepSeek-OCR)
- [Hugging Face Inference API](https://huggingface.co/docs/api-inference/index)
