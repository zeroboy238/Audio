# Video Auto-Splitter & Beat Matcher

An intelligent video processing application that automatically splits videos based on audio pitch analysis and rejoins them with matched audio beats.

## Features

- **Audio Pitch Detection**: Analyzes audio pitch levels and identifies segments above specified thresholds
- **Beat Detection**: Detects audio beats and tempo for matching purposes
- **Smart Video Splitting**: Automatically cuts video at pitch threshold points
- **Beat Matching**: Aligns audio segments based on beat patterns
- **Video Rejoining**: Seamlessly combines processed segments into final output

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. For video processing, you may need additional system dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

## Usage

### Quick Start
```bash
# Activate virtual environment
source venv/bin/activate

# Run demo to see how it works
python demo.py

# Basic usage - remove high-pitch segments
python video_splitter.py input_video.mp4 output_video.mp4

# Keep high-pitch segments but process them
python video_splitter.py input_video.mp4 output_video.mp4 --keep-high-pitch

# Analysis only (no video processing)
python video_splitter.py input_video.mp4 --analyze-only --visualize
```

### GUI Interface
```bash
python video_splitter_gui.py
```

### Advanced Usage
```bash
# Custom parameters
python video_splitter.py input.mp4 output.mp4 \
    --pitch-threshold 8.0 \
    --target-tempo 120 \
    --min-segment-length 2.0 \
    --visualize

# Batch processing
python video_splitter.py input_directory/ output_directory/ --batch
```

## Parameters

- `--pitch-threshold`: Pitch difference in dB above which segments will be cut (default: 6)
- `--min-segment-length`: Minimum segment length in seconds (default: 1.0)
- `--beat-match-tolerance`: Tolerance for beat matching in BPM (default: 5)
- `--output`: Output file path

## How It Works

1. **Audio Extraction**: Extracts audio track from input video
2. **Pitch Analysis**: Analyzes pitch levels across the entire audio
3. **Threshold Detection**: Identifies segments where pitch exceeds threshold
4. **Beat Analysis**: Detects beats and tempo in each segment
5. **Smart Cutting**: Cuts video at optimal points near beat boundaries
6. **Beat Matching**: Processes segments to match tempo and phase
7. **Video Assembly**: Rejoins processed segments into final video

## Project Structure

```
video-auto-splitter/
├── README.md                 # Project documentation
├── requirements.txt          # Python dependencies
├── demo.py                  # Interactive demonstration
├── audio_analyzer.py        # Core audio analysis engine
├── video_processor.py       # Video processing and manipulation
├── video_splitter.py        # Main CLI application
├── video_splitter_gui.py    # GUI interface
└── venv/                    # Python virtual environment
```

## Demo

Run the included demo to see the system in action:

```bash
python demo.py
```

This will:
- Create synthetic audio with embedded high-pitch segments
- Demonstrate pitch detection and beat analysis
- Show how optimal cut points are calculated
- Generate a visualization of the analysis
- Simulate the complete video processing workflow

## Features

### Audio Analysis Engine
- **Pitch Detection**: Uses librosa's piptrack for accurate pitch tracking
- **Spectral Analysis**: Analyzes spectral centroid for brightness detection
- **Beat Detection**: Automatic tempo estimation and beat tracking
- **Smart Thresholding**: Adaptive threshold based on audio characteristics

### Video Processing
- **Intelligent Cutting**: Cuts are aligned to beat boundaries for seamless transitions
- **Beat Matching**: Tempo synchronization between segments
- **Audio Crossfading**: Smooth transitions between rejoined segments
- **Multiple Formats**: Supports MP4, AVI, MOV, MKV, WMV, FLV

### User Interfaces
- **Command Line**: Full-featured CLI with extensive options
- **GUI**: User-friendly graphical interface with real-time feedback
- **Batch Processing**: Process multiple videos automatically
- **Visualization**: Generate analysis plots for debugging and verification

## System Requirements

- Python 3.8 or higher
- FFmpeg (for video processing)
- At least 4GB RAM (8GB recommended for large videos)
- Audio/video codecs support

## Performance Tips

1. **Start with Analysis**: Use `--analyze-only` to preview results before processing
2. **Adjust Threshold**: Lower values (3-4 dB) for subtle detection, higher (8-10 dB) for obvious segments
3. **Minimum Segment Length**: Set to 1-2 seconds to avoid tiny fragments
4. **Temp Directory**: Use fast storage (SSD) for temporary files with `--temp-dir`
5. **Batch Processing**: Process multiple files efficiently with the `--batch` option

## Troubleshooting

### Common Issues

**No segments detected:**
- Lower the `--pitch-threshold` value (try 3.0 or 4.0)
- Check the audio content - algorithm works best with clear pitch differences
- Use `--visualize` to see the analysis plot

**Processing is slow:**
- Use a faster temp directory with `--temp-dir`
- Reduce video resolution/quality before processing
- Ensure sufficient RAM and CPU resources

**Audio/video sync issues:**
- Keep segments above 1 second with `--min-segment-length`
- Use `--keep-high-pitch` to process rather than remove segments
- Check that beat detection is working correctly

### Getting Help

1. Run the demo: `python demo.py`
2. Check analysis visualization: `--analyze-only --visualize`
3. Use verbose logging in GUI interface
4. Test with different threshold values

## Contributing

This is a functional implementation that can be extended with:
- Additional audio analysis techniques
- Machine learning-based segment detection
- Real-time processing capabilities
- Support for more video formats
- Advanced tempo matching algorithms

## License

This project is provided as-is for educational and practical use. Feel free to modify and extend for your needs.