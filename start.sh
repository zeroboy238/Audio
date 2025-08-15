#!/bin/bash

# Video Pitch Split & Beat Sync App - Startup Script

echo "🚀 Starting Video Pitch Split & Beat Sync App..."
echo "=================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    echo "💡 Please install Python 3.8+ and try again"
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $python_version detected, but Python $required_version+ is required"
    exit 1
fi

echo "✅ Python $python_version detected"

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "🔧 Activating virtual environment..."
    source venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "⚠️  No virtual environment found"
    echo "💡 Consider creating one: python3 -m venv venv"
fi

# Check if requirements are installed
echo "📦 Checking dependencies..."
if ! python3 -c "import librosa, opencv-python, moviepy, flask" 2>/dev/null; then
    echo "❌ Some dependencies are missing"
    echo "💡 Installing requirements..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install requirements"
        exit 1
    fi
    echo "✅ Requirements installed"
else
    echo "✅ Dependencies are available"
fi

# Check if FFmpeg is available
echo "🎬 Checking FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is not installed or not in PATH"
    echo "💡 Please install FFmpeg:"
    echo "   Ubuntu/Debian: sudo apt install ffmpeg"
    echo "   macOS: brew install ffmpeg"
    echo "   Windows: Download from https://ffmpeg.org/download.html"
    exit 1
fi

echo "✅ FFmpeg is available"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads processed
echo "✅ Directories created"

# Test the installation
echo "🧪 Testing installation..."
python3 test_installation.py
if [ $? -ne 0 ]; then
    echo "❌ Installation test failed"
    echo "💡 Please fix the issues above before starting the app"
    exit 1
fi

echo ""
echo "🎉 All checks passed! Starting the application..."
echo "🌐 The app will be available at: http://localhost:5000"
echo "🛑 Press Ctrl+C to stop the application"
echo ""

# Start the Flask application
python3 app.py