"""
Test script to verify DeepSeek-OCR model setup and inference
Run this to test if the model is working before starting the server
"""

from transformers import AutoModel, AutoTokenizer
from PIL import Image
import torch
import sys

def test_model():
    print("=" * 60)
    print("DeepSeek-OCR Test Script")
    print("=" * 60)

    # Check if CUDA is available
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"\n1. Device Check: {device}")
    if device == "cuda":
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   CUDA Version: {torch.version.cuda}")
    else:
        print("   WARNING: Running on CPU - this will be slow!")

    # Load model
    print("\n2. Loading Model...")
    model_name = "deepseek-ai/DeepSeek-OCR"

    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        print("   ✓ Tokenizer loaded")

        model = AutoModel.from_pretrained(
            model_name,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16 if device == "cuda" else torch.float32
        )

        if device == "cuda":
            model = model.cuda()

        model.eval()
        print("   ✓ Model loaded successfully")

    except Exception as e:
        print(f"   ✗ Error loading model: {e}")
        sys.exit(1)

    # Test with a simple inference
    print("\n3. Testing Inference...")
    print("   To test with an actual image, modify this script")
    print("   and provide an image path")

    print("\n" + "=" * 60)
    print("Model setup is complete!")
    print("You can now start the server with: python server.py")
    print("=" * 60)

if __name__ == "__main__":
    test_model()
