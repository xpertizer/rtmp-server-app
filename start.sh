#!/bin/bash
# RTMP Server Quick Start Script

echo "🚀 Starting RTMP Server Application..."
echo "======================================"

# Check if we're in the right directory
if [ ! -f "app.py" ] || [ ! -f "server.js" ]; then
    echo "❌ Error: Please run this script from the RTMPSERVER directory"
    exit 1
fi

# Check Python dependencies
echo "📦 Checking Python dependencies..."
python -c "import cv2, PyQt6, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Python dependencies missing. Run: pip install -r requirements.txt"
    exit 1
fi

# Check Node.js dependencies
if [ ! -d "node_modules" ]; then
    echo "📦 Installing Node.js dependencies..."
    npm install
fi

echo "✅ Dependencies OK"
echo ""

# Choose mode
if [ "$1" = "--console" ] || [ "$1" = "--no-gui" ]; then
    echo "🎮 Starting in Console Mode (OpenCV)..."
    python app.py --console
else
    echo "🖥️  Starting in GUI Mode (PyQt6)..."
    python app.py
fi