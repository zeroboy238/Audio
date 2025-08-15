#!/usr/bin/env python3
"""
Demo script for VideoProcessor class
Shows how to use the video processing functionality programmatically
"""

import os
import sys
from video_processor import VideoProcessor

def demo_basic_processing():
    """Demonstrate basic video processing"""
    print("🎬 Basic Video Processing Demo")
    print("=" * 50)
    
    # Initialize processor
    processor = VideoProcessor()
    
    # Example video path (replace with your video file)
    video_path = "sample_video.mp4"
    
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        print("💡 Please place a sample video file in the current directory")
        return False
    
    try:
        print(f"📹 Processing video: {video_path}")
        
        # Process with default settings
        result = processor.process_video(
            input_path=video_path,
            pitch_threshold=3.0,  # 3 dB threshold
            beat_sync=True,        # Enable beat synchronization
            output_folder="processed"
        )
        
        print("\n✅ Processing completed successfully!")
        print(f"📊 Results:")
        print(f"   - Output file: {result['output_file']}")
        print(f"   - Segments created: {result['segments_created']}")
        print(f"   - Pitch changes detected: {result['pitch_changes_detected']}")
        print(f"   - Beats detected: {result['beats_detected']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        return False

def demo_custom_settings():
    """Demonstrate processing with custom settings"""
    print("\n🎛️ Custom Settings Demo")
    print("=" * 50)
    
    processor = VideoProcessor()
    video_path = "sample_video.mp4"
    
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return False
    
    try:
        print("🔧 Testing different pitch thresholds...")
        
        # Test different threshold values
        thresholds = [2.0, 5.0, 8.0]
        
        for threshold in thresholds:
            print(f"\n📊 Testing threshold: {threshold} dB")
            
            result = processor.process_video(
                input_path=video_path,
                pitch_threshold=threshold,
                beat_sync=True,
                output_folder="processed"
            )
            
            print(f"   - Segments: {result['segments_created']}")
            print(f"   - Pitch changes: {result['pitch_changes_detected']}")
            
            # Clean up output file for demo
            output_file = os.path.join("processed", result['output_file'])
            if os.path.exists(output_file):
                os.remove(output_file)
        
        return True
        
    except Exception as e:
        print(f"❌ Custom settings demo failed: {e}")
        return False

def demo_audio_analysis():
    """Demonstrate audio analysis capabilities"""
    print("\n🎵 Audio Analysis Demo")
    print("=" * 50)
    
    processor = VideoProcessor()
    video_path = "sample_video.mp4"
    
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return False
    
    try:
        print("🔍 Analyzing audio characteristics...")
        
        # Load video and extract audio
        from moviepy.editor import VideoFileClip
        
        video_clip = VideoFileClip(video_path)
        audio = video_clip.audio
        
        # Extract audio features
        audio_array = audio.to_soundarray(fps=processor.sample_rate)
        if len(audio_array.shape) > 1:
            audio_array = audio_array.mean(axis=1)  # Convert to mono
        
        print(f"📊 Audio Analysis:")
        print(f"   - Duration: {video_clip.duration:.2f} seconds")
        print(f"   - Sample rate: {processor.sample_rate} Hz")
        print(f"   - Audio length: {len(audio_array)} samples")
        
        # Detect pitch changes
        pitch_segments = processor._detect_pitch_changes(audio_array, 3.0)
        print(f"   - Pitch change segments: {len(pitch_segments)}")
        
        # Detect beats
        beat_times = processor._detect_beats(audio_array)
        print(f"   - Beats detected: {len(beat_times)}")
        
        if beat_times:
            estimated_tempo = len(beat_times) / max(beat_times) * 60
            print(f"   - Estimated tempo: {estimated_tempo:.1f} BPM")
        
        # Clean up
        video_clip.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Audio analysis demo failed: {e}")
        return False

def demo_batch_processing():
    """Demonstrate batch processing capabilities"""
    print("\n🔄 Batch Processing Demo")
    print("=" * 50)
    
    processor = VideoProcessor()
    
    # Look for video files in current directory
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']
    video_files = [f for f in os.listdir('.') 
                   if os.path.isfile(f) and 
                   any(f.lower().endswith(ext) for ext in video_extensions)]
    
    if not video_files:
        print("❌ No video files found in current directory")
        print("💡 Supported formats: MP4, AVI, MOV, MKV, WMV, FLV")
        return False
    
    print(f"📁 Found {len(video_files)} video files:")
    for file in video_files:
        print(f"   - {file}")
    
    print("\n🔄 Processing files with consistent settings...")
    
    results = []
    for i, video_file in enumerate(video_files[:3]):  # Limit to 3 files for demo
        print(f"\n📹 Processing {i+1}/{min(3, len(video_files))}: {video_file}")
        
        try:
            result = processor.process_video(
                input_path=video_file,
                pitch_threshold=4.0,
                beat_sync=True,
                output_folder="processed"
            )
            
            results.append({
                'file': video_file,
                'success': True,
                'result': result
            })
            
            print(f"   ✅ Success: {result['segments_created']} segments")
            
        except Exception as e:
            results.append({
                'file': video_file,
                'success': False,
                'error': str(e)
            })
            
            print(f"   ❌ Failed: {e}")
    
    # Summary
    successful = sum(1 for r in results if r['success'])
    print(f"\n📊 Batch Processing Summary:")
    print(f"   - Total files: {len(results)}")
    print(f"   - Successful: {successful}")
    print(f"   - Failed: {len(results) - successful}")
    
    return successful > 0

def main():
    """Run all demos"""
    print("🚀 Video Pitch Split & Beat Sync App - Demo Suite")
    print("=" * 70)
    
    # Check if sample video exists
    sample_video = "sample_video.mp4"
    if not os.path.exists(sample_video):
        print(f"⚠️  No sample video found: {sample_video}")
        print("💡 To run the demos, please:")
        print("   1. Place a video file named 'sample_video.mp4' in the current directory")
        print("   2. Or modify the demo scripts to use your video file path")
        print("\n📁 Current directory contents:")
        for item in os.listdir('.'):
            if os.path.isfile(item):
                print(f"   - {item}")
        return
    
    demos = [
        ("Basic Processing", demo_basic_processing),
        ("Custom Settings", demo_custom_settings),
        ("Audio Analysis", demo_audio_analysis),
        ("Batch Processing", demo_batch_processing)
    ]
    
    results = []
    for name, demo_func in demos:
        try:
            print(f"\n{'='*70}")
            result = demo_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Demo '{name}' crashed: {e}")
            results.append((name, False))
    
    # Final summary
    print(f"\n{'='*70}")
    print("📊 Demo Suite Results Summary")
    print("=" * 70)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {name}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\n🎯 Overall: {passed}/{total} demos passed")
    
    if passed == total:
        print("🎉 All demos completed successfully!")
        print("\n🚀 Your VideoProcessor is working perfectly!")
    else:
        print("⚠️  Some demos failed. Check the output above for details.")

if __name__ == "__main__":
    main()