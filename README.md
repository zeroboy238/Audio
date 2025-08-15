# Video Pitch Split & Beat Sync App

An intelligent video processing application that automatically splits and joins videos based on audio pitch changes and beat synchronization. Perfect for content creators, musicians, and video editors who want to create seamless transitions based on audio characteristics.

## 🎯 Features

### Core Functionality
- **Automatic Pitch Detection**: Detects significant changes in audio pitch using advanced signal processing
- **Beat Synchronization**: Aligns video cuts with audio beats for smoother transitions
- **Smart Video Splitting**: Automatically splits videos at optimal points based on pitch changes
- **Intelligent Joining**: Rejoins segments with beat-aligned timing for professional results

### Technical Capabilities
- **Audio Analysis**: Uses librosa for high-quality pitch and beat detection
- **Video Processing**: Leverages OpenCV and MoviePy for efficient video manipulation
- **Multiple Formats**: Supports MP4, AVI, MOV, MKV, WMV, and FLV formats
- **Configurable Thresholds**: Adjustable pitch change sensitivity (1-10 dB)
- **Real-time Processing**: Live progress tracking and status updates

### User Experience
- **Modern Web Interface**: Beautiful, responsive design with drag-and-drop functionality
- **Real-time Feedback**: Progress bars and status updates during processing
- **Detailed Results**: Comprehensive analysis reports with processing statistics
- **Easy Download**: One-click download of processed videos

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- FFmpeg (for video processing)

### Install FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [FFmpeg official website](https://ffmpeg.org/download.html)

### Install Python Dependencies

1. Clone the repository:
```bash
git clone <repository-url>
cd video-pitch-split-app
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install required packages:
```bash
pip install -r requirements.txt
```

## 🎬 Usage

### Starting the Application

1. Run the Flask application:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

### Processing Videos

1. **Upload Video**: Drag and drop your video file or click to browse
   - Supported formats: MP4, AVI, MOV, MKV, WMV, FLV
   - Maximum file size: 500MB

2. **Configure Settings**:
   - **Pitch Threshold**: Adjust sensitivity for pitch change detection (1-10 dB)
   - **Beat Sync**: Enable/disable beat synchronization for smoother cuts

3. **Process**: Click "Process Video" and wait for completion

4. **Download**: Get your processed video with automatic pitch-based cuts and beat synchronization

## 🔧 How It Works

### Audio Analysis Pipeline

1. **Audio Extraction**: Converts video to audio and samples at 22.05 kHz
2. **Pitch Detection**: Uses librosa's piptrack algorithm to detect pitch changes
3. **Beat Detection**: Identifies musical beats using onset strength analysis
4. **Segment Identification**: Groups consecutive pitch changes into meaningful segments

### Video Processing

1. **Smart Splitting**: Cuts video at detected pitch change boundaries
2. **Beat Alignment**: Adjusts segment boundaries to align with nearby beats
3. **Segment Joining**: Reassembles video with optimized timing
4. **Output Generation**: Creates final video with H.264 encoding

### Algorithm Details

- **Pitch Detection**: 
  - Frequency range: C2 (65.41 Hz) to C7 (2093 Hz)
  - Hop length: 512 samples for temporal resolution
  - Threshold-based change detection with dB scaling

- **Beat Synchronization**:
  - Onset strength analysis for beat detection
  - Optimal alignment within 2-second search windows
  - Smooth transitions between segments

## 📊 Configuration Options

### Pitch Threshold Settings
- **1-2 dB**: Very sensitive - detects subtle pitch changes
- **3-5 dB**: Balanced - good for most music and speech
- **6-10 dB**: Less sensitive - only major pitch changes

### Beat Synchronization
- **Enabled**: Cuts align with musical beats for professional results
- **Disabled**: Cuts at exact pitch change points

## 🎵 Use Cases

### Music Videos
- Split at chorus/verse transitions
- Align cuts with drum beats
- Create dynamic music video edits

### Podcasts & Speech
- Remove filler words and pauses
- Split at topic changes
- Maintain natural speech flow

### Content Creation
- Create engaging social media clips
- Split long videos into digestible segments
- Maintain audio-visual synchronization

## 🛠️ Technical Architecture

### Backend Components
- **Flask Web Server**: RESTful API for video processing
- **VideoProcessor Class**: Core processing logic
- **Audio Analysis Engine**: librosa-based signal processing
- **Video Manipulation**: OpenCV and MoviePy integration

### Frontend Components
- **Modern UI**: Responsive design with CSS Grid and Flexbox
- **Drag & Drop**: Intuitive file upload interface
- **Real-time Updates**: Progress tracking and status feedback
- **Error Handling**: Comprehensive error messages and validation

### File Management
- **Upload Handling**: Secure file upload with size validation
- **Temporary Storage**: Efficient file management during processing
- **Output Generation**: Processed video storage and download

## 🔍 Troubleshooting

### Common Issues

**"FFmpeg not found" Error**
- Ensure FFmpeg is installed and in your system PATH
- Restart your terminal after installation

**"Memory Error" During Processing**
- Reduce video file size (compress before upload)
- Close other applications to free memory
- Process shorter video segments

**"Audio Analysis Failed"**
- Check video has valid audio track
- Ensure audio format is supported
- Try different pitch threshold values

**"Processing Takes Too Long"**
- Large files require more processing time
- Consider processing shorter segments
- Check system resources (CPU, memory)

### Performance Tips

1. **File Optimization**: Compress videos before upload
2. **Threshold Tuning**: Start with 3-5 dB for best results
3. **Batch Processing**: Process multiple short clips instead of one long video
4. **System Resources**: Ensure adequate RAM and CPU for processing

## 📈 Future Enhancements

### Planned Features
- **Batch Processing**: Process multiple videos simultaneously
- **Advanced Audio Filters**: Noise reduction and audio enhancement
- **Custom Cut Points**: Manual override for automatic cuts
- **Export Formats**: Support for more video codecs
- **Cloud Processing**: Remote processing for large files

### API Extensions
- **REST API**: External integration capabilities
- **Webhook Support**: Processing completion notifications
- **Authentication**: User management and file privacy

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines for:
- Code style and standards
- Testing requirements
- Pull request process
- Issue reporting

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **librosa**: Advanced audio analysis capabilities
- **OpenCV**: Computer vision and video processing
- **MoviePy**: Python video editing framework
- **Flask**: Web framework for the API

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

---

**Happy Video Processing! 🎬✨**