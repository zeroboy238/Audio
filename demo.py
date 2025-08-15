#!/usr/bin/env python3
"""
Demo script for Video Pitch Splitter & Joiner
Shows how to use the core functions programmatically
"""

import os
import sys
import json
from app import analyze_audio_pitch, detect_beats, split_video_by_pitch, join_video_segments

def demo_pitch_analysis():
    """Demonstrate pitch analysis functionality"""
    print("🎵 Demo: Pitch Analysis")
    print("-" * 40)
    
    # This would normally be a real video/audio file
    # For demo purposes, we'll show the expected output format
    print("1. Upload a video/audio file")
    print("2. Set pitch threshold (e.g., 3.0 dB)")
    print("3. Run analysis")
    
    # Simulate analysis results
    demo_results = {
        "pitch_analysis": {
            "success": True,
            "segments": [
                {
                    "start_time": 15.2,
                    "end_time": 18.7,
                    "duration": 3.5,
                    "max_pitch_db": 4.2
                },
                {
                    "start_time": 45.1,
                    "end_time": 48.9,
                    "duration": 3.8,
                    "max_pitch_db": 5.1
                }
            ],
            "total_duration": 120.5,
            "pitch_statistics": {
                "mean_pitch": 440.0,
                "std_pitch": 88.0,
                "max_pitch_db": 5.1
            }
        },
        "beat_analysis": {
            "success": True,
            "tempo": 128.5,
            "total_beats": 257,
            "beat_times": [0.0, 0.47, 0.94, 1.41, 1.88]
        }
    }
    
    print("\n📊 Analysis Results:")
    print(f"   Total Duration: {demo_results['pitch_analysis']['total_duration']:.1f}s")
    print(f"   Segments Found: {len(demo_results['pitch_analysis']['segments'])}")
    print(f"   Tempo: {demo_results['beat_analysis']['tempo']:.1f} BPM")
    
    for i, segment in enumerate(demo_results['pitch_analysis']['segments']):
        print(f"   Segment {i+1}: {segment['start_time']:.1f}s - {segment['end_time']:.1f}s")
    
    return demo_results

def demo_video_splitting():
    """Demonstrate video splitting functionality"""
    print("\n✂️  Demo: Video Splitting")
    print("-" * 40)
    
    print("1. Use detected segments to split video")
    print("2. Each segment becomes a separate file")
    print("3. Files maintain original quality")
    
    # Simulate splitting results
    split_results = {
        "success": True,
        "segments": [
            {
                "filename": "segment_1_15.2s_3.5s.mp4",
                "path": "/processed/video/segment_1_15.2s_3.5s.mp4",
                "start_time": 15.2,
                "duration": 3.5
            },
            {
                "filename": "segment_2_45.1s_3.8s.mp4",
                "path": "/processed/video/segment_2_45.1s_3.8s.mp4",
                "start_time": 45.1,
                "duration": 3.8
            }
        ]
    }
    
    print(f"\n📁 Split Results:")
    print(f"   Segments Created: {len(split_results['segments'])}")
    for segment in split_results['segments']:
        print(f"   - {segment['filename']} ({segment['duration']:.1f}s)")
    
    return split_results

def demo_video_joining():
    """Demonstrate video joining functionality"""
    print("\n🔗 Demo: Video Joining")
    print("-" * 40)
    
    print("1. Select segments to join")
    print("2. Specify output filename")
    print("3. Combine into single video")
    
    # Simulate joining results
    join_results = {
        "success": True,
        "output_path": "/processed/video/joined_video.mp4",
        "output_filename": "joined_video.mp4"
    }
    
    print(f"\n📹 Join Results:")
    print(f"   Output File: {join_results['output_filename']}")
    print(f"   Location: {join_results['output_path']}")
    
    return join_results

def demo_workflow():
    """Demonstrate complete workflow"""
    print("\n🔄 Demo: Complete Workflow")
    print("-" * 40)
    
    print("1. Upload video with varying audio pitch")
    print("2. Analyze and detect pitch variations")
    print("3. Split video at pitch transition points")
    print("4. Optionally join segments back together")
    print("5. Download processed files")
    
    print("\n💡 Use Cases:")
    print("   - Remove high-pitch noise segments")
    print("   - Extract vocal sections from music")
    print("   - Split content by audio characteristics")
    print("   - Create highlight reels")
    print("   - Audio quality improvement")

def main():
    """Main demo function"""
    print("🎬 Video Pitch Splitter & Joiner - Demo")
    print("=" * 50)
    
    # Run demos
    demo_pitch_analysis()
    demo_video_splitting()
    demo_video_joining()
    demo_workflow()
    
    print("\n" + "=" * 50)
    print("🚀 Ready to try it yourself?")
    print("   1. Run './start.sh' to start the web app")
    print("   2. Open http://localhost:5000 in your browser")
    print("   3. Upload a video and start processing!")
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()