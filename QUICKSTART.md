# 🚀 Quick Start Guide

Get your Video Pitch Splitter & Joiner running in minutes!

## ⚡ Super Quick Start

### 1. Install FFmpeg
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows: Download from https://ffmpeg.org/download.html
```

### 2. Run the Application
```bash
# Make startup script executable
chmod +x start.sh

# Start the app
./start.sh
```

### 3. Open Your Browser
Navigate to: **http://localhost:5000**

## 🎯 What You Can Do

1. **Upload** any video/audio file (MP4, AVI, MOV, WAV, MP3, etc.)
2. **Analyze** for pitch variations and beats
3. **Split** video at high-pitch segments
4. **Join** segments back together
5. **Download** processed files

## 🔧 Alternative Installation Methods

### Using Docker
```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build manually
docker build -t video-pitch-processor .
docker run -p 5000:5000 video-pitch-processor
```

### Manual Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

## 🧪 Test the Installation

```bash
# Run the test suite
python test_app.py

# Or run the demo
python demo.py
```

## 📱 Supported File Formats

- **Video**: MP4, AVI, MOV, MKV
- **Audio**: WAV, MP3, M4A
- **Max Size**: 500MB (configurable)

## ⚙️ Key Settings

- **Pitch Threshold**: 1-10 dB (default: 3 dB)
- **Min Segment Duration**: 0.1-10 seconds (default: 0.5s)
- **Processing Quality**: Maintains original quality

## 🆘 Need Help?

- Check the full [README.md](README.md)
- Run `python test_app.py` to diagnose issues
- Ensure FFmpeg is properly installed
- Check Python version (3.8+ required)

## 🎬 Example Workflow

1. **Upload** a music video with vocal sections
2. **Set threshold** to 3 dB to detect high-pitch vocals
3. **Analyze** to find vocal segments
4. **Split** to create separate vocal clips
5. **Download** individual segments or join them back

---

**Ready to process some videos? Run `./start.sh` and get started! 🎵**