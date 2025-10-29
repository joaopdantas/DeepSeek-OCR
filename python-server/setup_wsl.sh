#!/bin/bash

echo "==============================================="
echo "DeepSeek-OCR Server Setup (WSL/Linux)"
echo "==============================================="
echo ""

# Update system packages
echo "Updating system packages..."
sudo apt update
sudo apt install -y python3-pip python3-venv poppler-utils

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install vLLM from nightly builds (required until v0.11.1 release)
echo "Installing vLLM from nightly builds..."
echo "This may take several minutes..."
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly

# Install other dependencies
echo "Installing other dependencies..."
pip install pillow pdf2image flask flask-cors

echo ""
echo "==============================================="
echo "Setup Complete!"
echo "==============================================="
echo ""
echo "To run the server:"
echo "1. Make sure you're in the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Start the server:"
echo "   python server.py"
echo ""
echo "The server will be accessible from Windows at:"
echo "  http://localhost:5000"
echo "==============================================="
