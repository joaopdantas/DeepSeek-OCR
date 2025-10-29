# Network Setup Guide

## Run Python Server on PC (Windows) with GPU, Access from Mac over WiFi

This guide shows you how to run the DeepSeek-OCR Python server on your Windows PC (with NVIDIA GPU) and use the Next.js app on your Mac, all over your local WiFi network.

## Architecture

```
PC (Windows)                 WiFi Network           Mac
┌──────────────┐                                   ┌──────────────┐
│ Python Server│◄─────── Local Network ──────────►│  Next.js App │
│ Port 5000    │         (e.g., 192.168.1.x)      │  Port 3000   │
│ + GPU        │                                   │              │
└──────────────┘                                   └──────────────┘
```

## Prerequisites

- Both PC and Mac connected to the same WiFi network
- PC has NVIDIA GPU with CUDA installed
- Python installed on PC
- Node.js installed on Mac

## Step 1: Set Up Python Server on Windows PC

### 1.1 Install Python and Dependencies

On your **Windows PC**, open Command Prompt or PowerShell:

```bash
# Navigate to the project
cd path\to\deepseek-ocr-app\python-server

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 1.2 Configure Windows Firewall

You need to allow incoming connections on port 5000:

**Option A: Using Windows Firewall UI (Recommended)**

1. Press `Win + R`, type `wf.msc`, press Enter
2. Click "Inbound Rules" → "New Rule..."
3. Select "Port" → Next
4. Select "TCP", enter "5000" → Next
5. Select "Allow the connection" → Next
6. Check all (Domain, Private, Public) → Next
7. Name it "DeepSeek OCR Server" → Finish

**Option B: Using Command Line (Run as Administrator)**

```powershell
netsh advfirewall firewall add rule name="DeepSeek OCR Server" dir=in action=allow protocol=TCP localport=5000
```

### 1.3 Find Your PC's Local IP Address

In Command Prompt or PowerShell:

```bash
ipconfig
```

Look for "IPv4 Address" under your WiFi adapter. It will look like:
```
IPv4 Address: 192.168.1.100
```

**Write this IP address down!** You'll need it on your Mac.

### 1.4 Start the Python Server

```bash
# Make sure venv is activated
venv\Scripts\activate

# Start server
python server.py
```

The server will display something like:

```
============================================================
Flask Server Starting
============================================================
Port: 5000

Local access:
  http://localhost:5000
  http://127.0.0.1:5000

Network access:
  http://192.168.1.100:5000    ← THIS IS YOUR PC'S IP

Endpoints:
  GET  /health - Health check
  POST /ocr    - OCR processing
============================================================
```

**Keep this terminal window open!**

### 1.5 Test the Server on PC (Optional)

Open a browser on your PC and visit:
```
http://localhost:5000/health
```

You should see:
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

## Step 2: Set Up Next.js App on Mac

### 2.1 Install Dependencies

On your **Mac**, open Terminal:

```bash
cd ~/Documents/deepseek-ocr/deepseek-ocr-app

# Install dependencies (if not already done)
npm install
```

### 2.2 Configure Environment Variables

Edit `.env.local` on your Mac:

```bash
nano .env.local
```

Change the Python server URL to your PC's IP address:

```env
# Replace 192.168.1.100 with YOUR PC's IP address from Step 1.3
PYTHON_SERVER_URL=http://192.168.1.100:5000
```

Save and exit (Ctrl+O, Enter, Ctrl+X in nano).

### 2.3 Test Connection from Mac

In Terminal on your Mac:

```bash
# Replace 192.168.1.100 with your PC's IP
curl http://192.168.1.100:5000/health
```

You should see:
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

If this works, you're ready! If not, see [Troubleshooting](#troubleshooting) below.

### 2.4 Start the Next.js App

```bash
npm run dev
```

### 2.5 Open the App

Open your browser on Mac and visit:
```
http://localhost:3000
```

Upload an image and test the OCR!

## Troubleshooting

### Can't Connect from Mac to PC

**Check 1: Are they on the same network?**
- On Mac: Run `ipconfig getifaddr en0` (WiFi) or `ipconfig getifaddr en1`
- On PC: Run `ipconfig`
- Both should have IP addresses in the same range (e.g., 192.168.1.x)

**Check 2: Ping the PC from Mac**
```bash
# Replace with your PC's IP
ping 192.168.1.100
```

If ping fails:
- Check both devices are on the same WiFi network
- Restart your router
- Disable VPN if active

**Check 3: Test Windows Firewall**

On PC, temporarily disable firewall to test:
1. Settings → Windows Security → Firewall & network protection
2. Turn off firewall (only for testing!)
3. Try connecting from Mac
4. Turn firewall back on and add the rule properly

**Check 4: Check if Python server is running**

On PC:
```bash
netstat -an | findstr 5000
```

You should see:
```
TCP    0.0.0.0:5000    0.0.0.0:0    LISTENING
```

### "Connection Refused" Error

- Make sure Python server is running on PC
- Verify firewall rule is created correctly
- Try using PC's IP address in browser on PC first: `http://192.168.1.100:5000/health`

### Slow Performance

- Normal: GPU processing takes 2-5 seconds per image
- Slow: If taking 30+ seconds, check if GPU is being used
  - On PC, open Task Manager → Performance → GPU
  - You should see GPU usage spike when processing

### IP Address Changed

If your PC's IP address changes (common with DHCP):

**Quick Fix:**
1. Find new IP on PC: `ipconfig`
2. Update `.env.local` on Mac with new IP
3. Restart Next.js app: `npm run dev`

**Permanent Fix (Set Static IP):**
1. On PC: Settings → Network → WiFi → Properties
2. Edit IP settings → Manual
3. Set a static IP (e.g., 192.168.1.100)
4. Save gateway and DNS from current settings

## Using on Different Networks

### Option 1: Port Forwarding (Home Network)

If you want to access from outside your home:
1. Set up port forwarding on your router (port 5000 → PC's local IP)
2. Use your public IP on Mac: `PYTHON_SERVER_URL=http://YOUR_PUBLIC_IP:5000`
3. **Security Warning:** Only do this temporarily, not recommended for production

### Option 2: Tailscale/ZeroTier (Recommended)

For secure remote access:
1. Install Tailscale on both PC and Mac
2. Get PC's Tailscale IP (e.g., 100.64.0.1)
3. Use Tailscale IP in `.env.local`: `PYTHON_SERVER_URL=http://100.64.0.1:5000`
4. Access from anywhere securely

### Option 3: ngrok (Quick & Easy)

On PC:
```bash
# Download ngrok from ngrok.com
ngrok http 5000
```

ngrok will give you a public URL like:
```
Forwarding: https://abc123.ngrok.io -> http://localhost:5000
```

On Mac, use this URL:
```env
PYTHON_SERVER_URL=https://abc123.ngrok.io
```

## Performance Tips

1. **Use 5GHz WiFi**: Faster than 2.4GHz for image uploads
2. **Wired Connection**: Connect PC to router via Ethernet for best stability
3. **Close Unused Apps**: On PC, close other GPU-intensive apps
4. **Compress Images**: Smaller images = faster upload over network

## Summary

✅ **On PC (Windows):**
- Install Python dependencies
- Add firewall rule for port 5000
- Start server with `python server.py`
- Note your IP address (from `ipconfig`)

✅ **On Mac:**
- Install Node.js dependencies
- Set `PYTHON_SERVER_URL=http://YOUR_PC_IP:5000` in `.env.local`
- Run `npm run dev`
- Open http://localhost:3000

That's it! Your Mac app will send images over WiFi to your PC for GPU-accelerated processing.
