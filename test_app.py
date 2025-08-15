#!/usr/bin/env python3
"""
Test script for Video Pitch Splitter & Joiner
This script tests the core functionality without requiring the web interface
"""

import os
import sys
import tempfile
import numpy as np
import librosa
from app import analyze_audio_pitch, detect_beats

def create_test_audio(duration=10, sample_rate=22050):
    """Create a test audio signal with varying pitch"""
    print(f"🎵 Creating test audio ({duration}s, {sample_rate}Hz)...")
    
    # Generate time array
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Create a signal with varying pitch
    # Start with low frequency, then high frequency, then back to low
    signal = np.zeros_like(t)
    
    # First 3 seconds: low pitch (200 Hz)
    signal[:int(3 * sample_rate)] = 0.5 * np.sin(2 * np.pi * 200 * t[:int(3 * sample_rate)])
    
    # Middle 4 seconds: high pitch (800 Hz) - this should be detected
    signal[int(3 * sample_rate):int(7 * sample_rate)] = 0.5 * np.sin(2 * np.pi * 800 * t[int(3 * sample_rate):int(7 * sample_rate)])
    
    # Last 3 seconds: low pitch (200 Hz)
    signal[int(7 * sample_rate):] = 0.5 * np.sin(2 * np.pi * 200 * t[int(7 * sample_rate):])
    
    # Add some noise
    signal += 0.01 * np.random.randn(len(signal))
    
    return signal, sample_rate

def test_pitch_analysis():
    """Test the pitch analysis functionality"""
    print("\n🔍 Testing Pitch Analysis...")
    
    try:
        # Create test audio
        signal, sr = create_test_audio()
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            librosa.output.write_wav(tmp_file.name, signal, sr)
            tmp_path = tmp_file.name
        
        # Test pitch analysis
        print("   Analyzing pitch variations...")
        result = analyze_audio_pitch(tmp_path, threshold_db=3.0)
        
        # Clean up
        os.unlink(tmp_path)
        
        if result['success']:
            print(f"   ✅ Pitch analysis successful!")
            print(f"   📊 Total duration: {result['total_duration']:.2f}s")
            print(f"   🎯 Segments found: {len(result['segments'])}")
            print(f"   📈 Pitch statistics:")
            print(f"      - Mean pitch: {result['pitch_statistics']['mean_pitch']:.2f}")
            print(f"      - Max pitch dB: {result['pitch_statistics']['max_pitch_db']:.2f}")
            
            for i, segment in enumerate(result['segments']):
                print(f"      - Segment {i+1}: {segment['start_time']:.2f}s - {segment['end_time']:.2f}s (duration: {segment['duration']:.2f}s)")
            
            return True
        else:
            print(f"   ❌ Pitch analysis failed: {result['error']}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error during pitch analysis: {e}")
        return False

def test_beat_detection():
    """Test the beat detection functionality"""
    print("\n🥁 Testing Beat Detection...")
    
    try:
        # Create test audio with beats
        signal, sr = create_test_audio()
        
        # Add some rhythmic elements
        t = np.linspace(0, 10, len(signal), False)
        # Add kick drum at 120 BPM
        kick_times = np.arange(0, 10, 60/120)  # 120 BPM
        for kick_time in kick_times:
            kick_idx = int(kick_time * sr)
            if kick_idx < len(signal):
                signal[kick_idx:kick_idx+int(0.01*sr)] += 0.3 * np.exp(-np.linspace(0, 10, int(0.01*sr)))
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            librosa.output.write_wav(tmp_file.name, signal, sr)
            tmp_path = tmp_file.name
        
        # Test beat detection
        print("   Detecting beats...")
        result = detect_beats(tmp_path)
        
        # Clean up
        os.unlink(tmp_path)
        
        if result['success']:
            print(f"   ✅ Beat detection successful!")
            print(f"   🎵 Tempo: {result['tempo']:.1f} BPM")
            print(f"   🥁 Total beats: {result['total_beats']}")
            print(f"   ⏱️  First few beat times: {result['beat_times'][:5]}")
            return True
        else:
            print(f"   ❌ Beat detection failed: {result['error']}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error during beat detection: {e}")
        return False

def test_dependencies():
    """Test if all required dependencies are available"""
    print("🔧 Testing Dependencies...")
    
    required_modules = [
        'librosa', 'numpy', 'scipy', 'cv2', 'ffmpeg', 
        'flask', 'pydub', 'soundfile'
    ]
    
    all_good = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module} - NOT FOUND")
            all_good = False
    
    return all_good

def main():
    """Main test function"""
    print("🎬 Video Pitch Splitter & Joiner - Test Suite")
    print("=" * 50)
    
    # Test dependencies first
    if not test_dependencies():
        print("\n❌ Some dependencies are missing. Please install them first.")
        print("   Run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Test core functionality
    pitch_success = test_pitch_analysis()
    beat_success = test_beat_detection()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print(f"   Dependencies: ✅ All available")
    print(f"   Pitch Analysis: {'✅ PASSED' if pitch_success else '❌ FAILED'}")
    print(f"   Beat Detection: {'✅ PASSED' if beat_success else '❌ FAILED'}")
    
    if pitch_success and beat_success:
        print("\n🎉 All tests passed! The application is ready to use.")
        print("   Run './start.sh' to start the web application.")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()