# Quick Start: Network Setup (PC + Mac)

## TL;DR - Run on PC with GPU, access from Mac

### On Windows PC (with NVIDIA GPU):

```bash
# 1. Setup (first time only)
cd python-server
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Add firewall rule (Run PowerShell as Administrator)
netsh advfirewall firewall add rule name="DeepSeek OCR" dir=in action=allow protocol=TCP localport=5000

# 3. Find your PC's IP
ipconfig
# Look for IPv4 Address, e.g., 192.168.1.100

# 4. Start server
python server.py
# Note the "Network access" IP address shown
```

### On Mac:

```bash
# 1. Setup (first time only)
npm install

# 2. Configure .env.local
echo "PYTHON_SERVER_URL=http://192.168.1.100:5000" > .env.local
# ☝️ Replace 192.168.1.100 with YOUR PC's IP

# 3. Test connection
curl http://192.168.1.100:5000/health
# Should return: {"status":"healthy","model_loaded":true}

# 4. Start app
npm run dev

# 5. Open browser
open http://localhost:3000
```

## Common Issues

**Can't connect?**
- ✅ Both devices on same WiFi?
- ✅ Firewall rule added on PC?
- ✅ Python server running on PC?
- ✅ Correct IP in .env.local on Mac?

**Need detailed instructions?** See [NETWORK_SETUP.md](./NETWORK_SETUP.md)
