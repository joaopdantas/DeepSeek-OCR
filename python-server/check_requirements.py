"""
System requirements checker for DeepSeek-OCR
Run this before installing to verify your system meets the requirements
"""

import sys
import platform

def check_python_version():
    """Check if Python version is compatible"""
    print("\n📋 Checking Python version...")
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"

    if version.major >= 3 and version.minor >= 8:
        print(f"   ✅ Python {version_str} (compatible)")
        return True
    else:
        print(f"   ❌ Python {version_str} (requires Python 3.8 or higher)")
        return False

def check_cuda():
    """Check if CUDA is available"""
    print("\n🎮 Checking for CUDA (GPU support)...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"   ✅ CUDA is available")
            print(f"      GPU: {torch.cuda.get_device_name(0)}")
            print(f"      CUDA Version: {torch.version.cuda}")
            return True
        else:
            print(f"   ⚠️  CUDA not available - will use CPU mode (slower)")
            print(f"      This is fine but processing will take longer")
            return False
    except ImportError:
        print(f"   ⚠️  PyTorch not installed yet - will check after installation")
        return False

def check_disk_space():
    """Check available disk space"""
    print("\n💾 Checking disk space...")
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_gb = free // (2**30)

        if free_gb >= 10:
            print(f"   ✅ {free_gb}GB free (need ~10GB for model and dependencies)")
            return True
        else:
            print(f"   ❌ Only {free_gb}GB free (need at least 10GB)")
            return False
    except:
        print(f"   ⚠️  Could not check disk space")
        return True

def check_ram():
    """Check available RAM"""
    print("\n🧠 Checking RAM...")
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total / (1024**3)

        if ram_gb >= 8:
            print(f"   ✅ {ram_gb:.1f}GB RAM (recommended: 8GB+)")
            return True
        else:
            print(f"   ⚠️  {ram_gb:.1f}GB RAM (recommended: 8GB+, may run slower)")
            return False
    except ImportError:
        # psutil not installed, skip this check
        print(f"   ⚠️  Could not check RAM (psutil not installed)")
        return True

def main():
    print("=" * 60)
    print("DeepSeek-OCR System Requirements Checker")
    print("=" * 60)
    print(f"\nSystem: {platform.system()} {platform.release()}")
    print(f"Architecture: {platform.machine()}")

    checks = {
        "Python Version": check_python_version(),
        "Disk Space": check_disk_space(),
        "RAM": check_ram(),
        "CUDA Support": check_cuda()
    }

    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)

    for check, result in checks.items():
        status = "✅ PASS" if result else "⚠️  WARNING"
        print(f"{status} - {check}")

    print("\n" + "=" * 60)

    if checks["Python Version"] and checks["Disk Space"]:
        print("✅ Your system meets the minimum requirements!")
        if not checks["CUDA Support"]:
            print("\n⚠️  Note: Without CUDA, processing will be slow (30-60s per image)")
            print("   Consider using a GPU instance if you need faster processing.")
        print("\nYou can proceed with installation:")
        print("   pip install -r requirements.txt")
    else:
        print("❌ Your system does not meet the minimum requirements")
        print("\nRequired:")
        if not checks["Python Version"]:
            print("   - Python 3.8 or higher")
        if not checks["Disk Space"]:
            print("   - At least 10GB free disk space")

    print("=" * 60)

if __name__ == "__main__":
    main()
