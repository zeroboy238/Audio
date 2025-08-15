# Video Pitch Splitter & Joiner

A sophisticated web application that automatically splits and joins videos based on audio pitch detection and beat matching. Perfect for content creators, musicians, and video editors who need to process videos with varying audio characteristics.

## 🚀 Features

### Core Functionality
- **Audio Pitch Analysis**: Automatically detects segments where audio pitch is higher than a configurable threshold
- **Beat Detection**: Identifies musical beats and tempo for synchronization
- **Smart Video Splitting**: Cuts videos at precise pitch transition points
- **Video Joining**: Seamlessly recombines processed segments
- **Multiple Format Support**: Handles MP4, AVI, MOV, MKV, WAV, MP3, M4A files

### Advanced Features
- **Configurable Thresholds**: Adjustable pitch detection sensitivity (1-10 dB)
- **Segment Duration Control**: Set minimum segment duration for optimal results
- **Real-time Processing**: Live progress updates and status monitoring
- **Batch Operations**: Process multiple segments simultaneously
- **Quality Preservation**: Maintains original video/audio quality during processing

### User Experience
- **Modern Web Interface**: Beautiful, responsive design with Tailwind CSS
- **Drag & Drop Upload**: Intuitive file handling
- **Real-time Feedback**: Instant analysis results and processing status
- **Keyboard Shortcuts**: Quick access to common functions
- **Download Management**: Easy access to processed files

## 🛠️ Technology Stack

### Backend
- **Python 3.8+**: Core processing engine
- **Flask**: Web framework and API endpoints
- **Librosa**: Advanced audio analysis and pitch detection
- **FFmpeg**: Video processing and manipulation
- **OpenCV**: Computer vision capabilities
- **NumPy/SciPy**: Scientific computing and signal processing

### Frontend
- **HTML5/CSS3**: Modern web standards
- **Tailwind CSS**: Utility-first CSS framework
- **Vanilla JavaScript**: No framework dependencies
- **Chart.js**: Data visualization
- **Font Awesome**: Icon library

## 📋 Prerequisites

### System Requirements
- **Operating System**: Linux (Ubuntu 18.04+ recommended), macOS, or Windows
- **Python**: 3.8 or higher
- **FFmpeg**: Latest stable version
- **Memory**: Minimum 4GB RAM (8GB+ recommended for large files)
- **Storage**: Adequate space for video processing

### Dependencies
- FFmpeg with audio/video codec support
- Python packages (see requirements.txt)
- System audio libraries (libsndfile, etc.)

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd video-pitch-processor
```

### 2. Install FFmpeg

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install ffmpeg
```

#### macOS (using Homebrew)
```bash
brew install ffmpeg
```

#### Windows
Download from [FFmpeg official website](https://ffmpeg.org/download.html)

### 3. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 4. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 5. Verify Installation
```bash
python -c "import librosa, cv2, ffmpeg; print('All dependencies installed successfully!')"
```

## 🎯 Usage

### 1. Start the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

### 2. Upload Your Video/Audio File
- Drag and drop your file onto the upload area
- Or click to browse and select a file
- Supported formats: MP4, AVI, MOV, MKV, WAV, MP3, M4A

### 3. Configure Analysis Settings
- **Pitch Threshold**: Set the dB level for pitch detection (1-10 dB)
- **Minimum Duration**: Define the shortest acceptable segment length

### 4. Analyze and Process
- Click "Analyze" to detect pitch variations and beats
- Review the detected segments in the results table
- Use "Split Video" to create individual segments
- Use "Join Segments" to recombine processed files

### 5. Download Results
- Individual segments are available for download
- Joined videos can be downloaded as complete files
- All files maintain original quality

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
FLASK_ENV=development
FLASK_DEBUG=True
UPLOAD_FOLDER=uploads
PROCESSED_FOLDER=processed
MAX_FILE_SIZE=500MB
```

### Custom Settings
Modify `app.py` to adjust:
- File size limits
- Supported formats
- Processing parameters
- Output quality settings

## 📊 API Endpoints

### Analysis
- `POST /api/analyze` - Analyze video/audio for pitch variations
- `GET /api/health` - Health check endpoint

### Processing
- `POST /api/split` - Split video into segments
- `POST /api/join` - Join video segments

### File Management
- `GET /api/download/<filename>` - Download processed files

## 🎵 Audio Processing Details

### Pitch Detection Algorithm
1. **Audio Loading**: Load audio with librosa at native sample rate
2. **Pitch Tracking**: Use piptrack for fundamental frequency detection
3. **Threshold Analysis**: Calculate dB relative to mean pitch
4. **Segment Identification**: Group consecutive high-pitch frames
5. **Boundary Detection**: Find precise start/end times

### Beat Detection
- **Tempo Estimation**: Automatic BPM detection
- **Beat Tracking**: Precise beat timing identification
- **Interval Analysis**: Beat spacing calculations

### Quality Preservation
- **Codec Copying**: Maintain original video/audio codecs
- **No Re-encoding**: Preserve quality during splitting/joining
- **Metadata Retention**: Keep original file information

## 🚨 Troubleshooting

### Common Issues

#### FFmpeg Not Found
```bash
# Check FFmpeg installation
ffmpeg -version

# Add to PATH if needed
export PATH=$PATH:/path/to/ffmpeg
```

#### Audio Library Errors
```bash
# Install system audio libraries
sudo apt install libsndfile1-dev  # Ubuntu/Debian
brew install libsndfile           # macOS
```

#### Memory Issues
- Reduce file size or use lower quality settings
- Close other applications to free memory
- Process files in smaller batches

#### Processing Errors
- Check file format compatibility
- Verify file integrity
- Ensure adequate disk space

### Performance Optimization
- Use SSD storage for faster I/O
- Increase system RAM for large files
- Close unnecessary applications
- Use appropriate pitch thresholds

## 🔒 Security Considerations

- File upload validation and sanitization
- Secure file handling and cleanup
- CORS configuration for web access
- Input validation and error handling

## 📈 Performance Metrics

### Processing Times (approximate)
- **Audio Analysis**: 1-5 seconds per minute of audio
- **Video Splitting**: 2-10 seconds per segment
- **Video Joining**: 1-3 seconds per minute of video

### File Size Considerations
- **Input**: Up to 500MB per file (configurable)
- **Output**: Segments maintain original quality
- **Storage**: Temporary files are automatically cleaned up

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Librosa**: Advanced audio analysis capabilities
- **FFmpeg**: Video processing foundation
- **Tailwind CSS**: Beautiful UI framework
- **Open Source Community**: Continuous improvement and support

## 📞 Support

For issues, questions, or contributions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation
- Contact the development team

---

**Happy Video Processing! 🎬🎵**