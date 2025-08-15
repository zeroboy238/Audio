#!/usr/bin/env python3
"""
Demo script for Video Auto-Splitter & Beat Matcher
Demonstrates the functionality with synthetic audio examples.
"""

import numpy as np
import matplotlib.pyplot as plt
import os
from audio_analyzer import AudioAnalyzer


def create_demo_audio():
    """Create a synthetic audio signal for demonstration."""
    print("Creating synthetic audio demonstration...")
    
    # Parameters
    duration = 30  # seconds
    sample_rate = 22050
    t = np.linspace(0, duration, int(duration * sample_rate))
    
    # Create base audio track with rhythm
    base_freq = 220  # A3
    rhythm_pattern = np.sin(2 * np.pi * 2 * t)  # 2 Hz rhythm (120 BPM)
    base_audio = 0.5 * np.sin(2 * np.pi * base_freq * t) * (0.5 + 0.5 * rhythm_pattern)
    
    # Add high-pitch segments at specific times
    high_pitch_segments = [
        (5, 8),    # Segment 1: 5-8 seconds
        (15, 18),  # Segment 2: 15-18 seconds  
        (22, 25),  # Segment 3: 22-25 seconds
    ]
    
    print(f"Adding high-pitch segments at: {high_pitch_segments}")
    
    # Add high-frequency content to specific segments
    for start, end in high_pitch_segments:
        start_idx = int(start * sample_rate)
        end_idx = int(end * sample_rate)
        
        # Add higher frequency content (octave higher)
        high_freq = base_freq * 2
        high_content = 0.4 * np.sin(2 * np.pi * high_freq * t[start_idx:end_idx])
        
        # Add even higher harmonics for more spectral energy
        high_content += 0.2 * np.sin(2 * np.pi * high_freq * 2 * t[start_idx:end_idx])
        high_content += 0.1 * np.sin(2 * np.pi * high_freq * 3 * t[start_idx:end_idx])
        
        base_audio[start_idx:end_idx] += high_content
    
    # Add some background noise
    noise = 0.05 * np.random.normal(0, 1, len(base_audio))
    final_audio = base_audio + noise
    
    # Normalize
    final_audio = final_audio / np.max(np.abs(final_audio)) * 0.8
    
    return final_audio, sample_rate, high_pitch_segments


def demo_audio_analysis():
    """Demonstrate the audio analysis functionality."""
    print("=" * 60)
    print("VIDEO AUTO-SPLITTER DEMO")
    print("=" * 60)
    
    # Create synthetic audio
    audio, sample_rate, true_segments = create_demo_audio()
    
    # Initialize analyzer
    analyzer = AudioAnalyzer(sample_rate=sample_rate)
    
    print(f"\nAudio created: {len(audio)} samples at {sample_rate} Hz")
    print(f"Duration: {len(audio) / sample_rate:.1f} seconds")
    print(f"True high-pitch segments: {true_segments}")
    
    # Analyze pitch levels
    print("\n" + "=" * 40)
    print("AUDIO ANALYSIS")
    print("=" * 40)
    
    analysis = analyzer.analyze_pitch_levels(audio, threshold_db=3.0)
    
    print(f"Baseline level: {analysis['baseline_db']:.2f} dB")
    print(f"Threshold level: {analysis['threshold_level']:.2f} dB")
    print(f"Detected segments: {len(analysis['segments'])}")
    
    for i, (start, end) in enumerate(analysis['segments']):
        print(f"  Detected segment {i+1}: {start:.2f}s - {end:.2f}s ({end-start:.2f}s)")
    
    # Beat detection
    print("\n" + "=" * 40)
    print("BEAT DETECTION")
    print("=" * 40)
    
    beat_times, tempo = analyzer.detect_beats(audio)
    print(f"Estimated tempo: {tempo.item():.1f} BPM")
    print(f"Detected {len(beat_times)} beats")
    print(f"Beat times (first 10): {beat_times[:10]}")
    
    # Find optimal cut points
    optimal_cuts = analyzer.find_optimal_cut_points(audio, analysis['segments'], beat_times)
    
    print("\n" + "=" * 40)
    print("OPTIMAL CUT POINTS")
    print("=" * 40)
    
    print("Beat-aligned cut points:")
    for i, (start, end) in enumerate(optimal_cuts):
        print(f"  Cut {i+1}: {start:.2f}s - {end:.2f}s ({end-start:.2f}s)")
    
    # Create visualization
    print("\n" + "=" * 40)
    print("CREATING VISUALIZATION")
    print("=" * 40)
    
    try:
        analyzer.visualize_analysis(analysis, "demo_analysis.png")
        print("✓ Analysis visualization saved as 'demo_analysis.png'")
    except Exception as e:
        print(f"✗ Could not save visualization: {e}")
    
    # Summary
    print("\n" + "=" * 40)
    print("PROCESSING SUMMARY")
    print("=" * 40)
    
    total_high_pitch_duration = sum(end - start for start, end in optimal_cuts)
    remaining_duration = analysis['audio_duration'] - total_high_pitch_duration
    
    print(f"Total audio duration: {analysis['audio_duration']:.2f}s")
    print(f"High-pitch segments duration: {total_high_pitch_duration:.2f}s")
    print(f"Remaining duration (after removal): {remaining_duration:.2f}s")
    print(f"Reduction: {(total_high_pitch_duration / analysis['audio_duration'] * 100):.1f}%")
    
    # Comparison with ground truth
    print("\n" + "=" * 40)
    print("ACCURACY ASSESSMENT")
    print("=" * 40)
    
    print("Ground truth segments:", true_segments)
    print("Detected segments:    ", [(round(s, 1), round(e, 1)) for s, e in analysis['segments']])
    
    if len(analysis['segments']) == len(true_segments):
        print("✓ Correct number of segments detected!")
    else:
        print(f"✗ Expected {len(true_segments)} segments, detected {len(analysis['segments'])}")
    
    return analysis


def demo_video_processing_simulation():
    """Simulate the video processing workflow."""
    print("\n" + "=" * 60)
    print("VIDEO PROCESSING SIMULATION")
    print("=" * 60)
    
    # Simulate video processing steps
    segments = [(5.2, 7.8), (15.1, 17.9), (22.3, 24.7)]
    target_tempo = 120.0
    
    print("Simulating video processing workflow...")
    print(f"Input: example_video.mp4 (30 seconds)")
    print(f"High-pitch segments to process: {segments}")
    print(f"Target tempo: {target_tempo} BPM")
    
    print("\nProcessing steps:")
    print("1. ✓ Extract audio from video")
    print("2. ✓ Analyze pitch levels and detect segments")
    print("3. ✓ Detect beats and tempo")
    print("4. ✓ Find optimal cut points aligned to beats")
    print("5. → Split video into segments")
    print("6. → Apply beat matching to segments")
    print("7. → Rejoin segments with crossfades")
    print("8. → Save final processed video")
    
    print(f"\nSimulated output: processed_video.mp4")
    print(f"Processing would reduce video by {len(segments)} segments")
    print(f"Total reduction: {sum(e-s for s,e in segments):.1f} seconds")


def main():
    """Run the complete demo."""
    try:
        # Run audio analysis demo
        analysis = demo_audio_analysis()
        
        # Run video processing simulation
        demo_video_processing_simulation()
        
        print("\n" + "=" * 60)
        print("DEMO COMPLETE")
        print("=" * 60)
        
        print("\nTo use the application with real video files:")
        print("1. Command line: python video_splitter.py input.mp4 output.mp4")
        print("2. GUI interface: python video_splitter_gui.py")
        print("3. Analysis only: python video_splitter.py input.mp4 --analyze-only")
        
        if os.path.exists("demo_analysis.png"):
            print("\n✓ Check 'demo_analysis.png' for the audio analysis visualization")
        
        print("\nDemo completed successfully! 🎉")
        
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()