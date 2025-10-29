# Quick Setup Guide

Follow these steps to get the DeepSeek-OCR application running on your machine.

## System Requirements

Before starting, ensure you have:

- **Node.js 18+** ([download here](https://nodejs.org/))
- **Python 3.8+** ([download here](https://www.python.org/downloads/))
- **NVIDIA GPU** with CUDA 11.8+ (optional but recommended for speed)

## Step-by-Step Setup

### Step 1: Install Python Dependencies

Open a terminal and run:

```bash
cd python-server

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Install dependencies (this will take 5-10 minutes on first run)
pip install --upgrade pip
pip install -r requirements.txt
```

**Important:** The first installation will download ~6GB of model files. Make sure you have a stable internet connection.

### Step 2: Test Python Setup

While still in the `python-server` directory with the virtual environment activated:

```bash
python test_ocr.py
```

You should see:
- Device check (CUDA or CPU)
- Model loading messages
- Success confirmation

If you see errors, check the [Troubleshooting](#troubleshooting) section below.

### Step 3: Start the Python Server

Keep the virtual environment activated and run:

```bash
python server.py
```

You should see:
```
Loading DeepSeek-OCR model...
Using device: cuda  # or cpu
Model loaded successfully!
Starting Flask server on port 5000...
```

**Leave this terminal window open!** The server must stay running.

### Step 4: Install Node.js Dependencies

Open a **NEW terminal window** and run:

```bash
# Navigate to project root
cd deepseek-ocr-app

# Install dependencies
npm install
```

### Step 5: Configure Environment

```bash
# Copy example env file
cp .env.example .env.local
```

The `.env.local` file should contain:
```
PYTHON_SERVER_URL=http://localhost:5000
```

### Step 6: Start the Next.js App

In the same terminal (from project root):

```bash
npm run dev
```

### Step 7: Open the Application

Open your browser and navigate to:
```
http://localhost:3000
```

## You're Done!

You should now see the DeepSeek OCR interface. Try uploading an image with text to test it out.

## Running the App Later

After initial setup, you only need to:

1. **Terminal 1** (Python server):
   ```bash
   cd python-server
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python server.py
   ```

2. **Terminal 2** (Next.js app):
   ```bash
   npm run dev
   ```

## Troubleshooting

### Python Installation Issues

**"flash-attn installation failed"**
- Edit `python-server/requirements.txt` and remove the line `flash-attn==2.7.3`
- Run `pip install -r requirements.txt` again
- The app will still work, just slightly slower

**"CUDA not available"**
- The app will use CPU mode automatically
- Processing will be slower (30-60 seconds per image instead of 2-5 seconds)
- This is normal if you don't have an NVIDIA GPU

**"Out of memory"**
- Close other GPU-intensive applications
- Try smaller images
- Use CPU mode by editing server.py (change `device = "cuda"` to `device = "cpu"`)

### Server Connection Issues

**"Cannot connect to Python server"**
1. Check that Python server is running in another terminal
2. Verify it's on port 5000: http://localhost:5000/health
3. Check `.env.local` has `PYTHON_SERVER_URL=http://localhost:5000`

**"Port 5000 already in use"**
- Kill the process using port 5000: `lsof -i :5000` then `kill -9 <PID>`
- Or use a different port: `PORT=8000 python server.py`
- Update `.env.local`: `PYTHON_SERVER_URL=http://localhost:8000`

### Model Loading Issues

**"Model download is slow"**
- First run downloads 6GB, this can take 10-30 minutes on slower connections
- The download only happens once
- Check your internet connection

**"Model loading failed"**
- Clear cache and retry:
  ```bash
  rm -rf ~/.cache/huggingface/hub
  python test_ocr.py
  ```

## Performance Expectations

### With GPU (CUDA):
- Model loading: 30-60 seconds
- Per-image processing: 2-5 seconds
- Recommended for regular use

### With CPU:
- Model loading: 1-2 minutes
- Per-image processing: 30-60 seconds
- Works but slower

## Need More Help?

- Check [README.md](./README.md) for detailed documentation
- Check [python-server/README.md](./python-server/README.md) for Python-specific help
- Review the model documentation: https://huggingface.co/deepseek-ai/DeepSeek-OCR
