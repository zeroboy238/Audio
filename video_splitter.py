#!/usr/bin/env python3
"""
Video Auto-Splitter & Beat Matcher
Main application that automatically splits videos based on audio pitch analysis
and rejoins them with matched audio beats.
"""

import argparse
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Optional, List, Tuple

from audio_analyzer import AudioAnalyzer
from video_processor import VideoProcessor


class VideoAutoSplitter:
    """
    Main application class for automatic video splitting and beat matching.
    """
    
    def __init__(self, temp_dir: Optional[str] = None):
        """
        Initialize the VideoAutoSplitter.
        
        Args:
            temp_dir: Directory for temporary files
        """
        self.audio_analyzer = AudioAnalyzer()
        self.video_processor = VideoProcessor(temp_dir)
        self.temp_dir = temp_dir or tempfile.gettempdir()
        
    def process_video(self,
                     input_path: str,
                     output_path: str,
                     pitch_threshold: float = 6.0,
                     min_segment_length: float = 1.0,
                     target_tempo: Optional[float] = None,
                     beat_match_tolerance: float = 5.0,
                     keep_high_pitch: bool = False,
                     visualize: bool = False) -> str:
        """
        Process a video file with automatic splitting and beat matching.
        
        Args:
            input_path: Path to input video file
            output_path: Path for output video file
            pitch_threshold: Pitch difference in dB above median for cutting
            min_segment_length: Minimum segment length in seconds
            target_tempo: Target tempo for beat matching (auto-detected if None)
            beat_match_tolerance: Tolerance for beat matching in BPM
            keep_high_pitch: Whether to keep high-pitch segments or remove them
            visualize: Whether to save analysis visualization
            
        Returns:
            Path to processed video file
        """
        print(f"Processing video: {input_path}")
        print(f"Output: {output_path}")
        print(f"Pitch threshold: {pitch_threshold} dB")
        print(f"Min segment length: {min_segment_length}s")
        print(f"Keep high-pitch segments: {keep_high_pitch}")
        
        # Step 1: Extract and analyze audio
        print("\n=== Step 1: Audio Analysis ===")
        audio, sample_rate = self.audio_analyzer.extract_audio_from_video(input_path)
        
        # Analyze pitch levels
        analysis = self.audio_analyzer.analyze_pitch_levels(
            audio, 
            threshold_db=pitch_threshold
        )
        
        # Filter segments by minimum length
        segments = [(start, end) for start, end in analysis['segments'] 
                   if end - start >= min_segment_length]
        
        print(f"Detected {len(segments)} high-pitch segments:")
        for i, (start, end) in enumerate(segments):
            print(f"  Segment {i+1}: {start:.2f}s - {end:.2f}s ({end-start:.2f}s)")
        
        # Step 2: Beat detection and tempo analysis
        print("\n=== Step 2: Beat Analysis ===")
        beat_times, detected_tempo = self.audio_analyzer.detect_beats(audio)
        
        # Determine target tempo
        if target_tempo is None:
            target_tempo = detected_tempo
            print(f"Using detected tempo: {target_tempo:.1f} BPM")
        else:
            print(f"Using specified tempo: {target_tempo:.1f} BPM")
            print(f"Detected tempo: {detected_tempo:.1f} BPM")
        
        # Find optimal cut points aligned to beats
        optimal_cuts = self.audio_analyzer.find_optimal_cut_points(
            audio, segments, beat_times
        )
        
        print(f"Optimized cut points aligned to beats:")
        for i, (start, end) in enumerate(optimal_cuts):
            print(f"  Cut {i+1}: {start:.2f}s - {end:.2f}s ({end-start:.2f}s)")
        
        # Step 3: Visualization (optional)
        if visualize:
            print("\n=== Step 3: Visualization ===")
            viz_path = os.path.splitext(output_path)[0] + "_analysis.png"
            self.audio_analyzer.visualize_analysis(analysis, viz_path)
        
        # Step 4: Video processing
        print("\n=== Step 4: Video Processing ===")
        if not optimal_cuts:
            print("No high-pitch segments detected. Copying original video...")
            # If no segments to process, just copy the original
            import shutil
            shutil.copy2(input_path, output_path)
            return output_path
        
        # Process video with smart cutting
        result_path = self.video_processor.process_video_smart_cut(
            input_path=input_path,
            high_pitch_segments=optimal_cuts,
            target_tempo=target_tempo,
            output_path=output_path,
            keep_high_pitch=keep_high_pitch
        )
        
        print(f"\n=== Processing Complete ===")
        print(f"Output saved to: {result_path}")
        
        return result_path
    
    def batch_process(self,
                     input_dir: str,
                     output_dir: str,
                     **kwargs) -> List[str]:
        """
        Process multiple video files in a directory.
        
        Args:
            input_dir: Directory containing input video files
            output_dir: Directory for output video files
            **kwargs: Arguments to pass to process_video
            
        Returns:
            List of paths to processed video files
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Find video files
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv'}
        video_files = [f for f in input_path.iterdir() 
                      if f.suffix.lower() in video_extensions]
        
        if not video_files:
            print(f"No video files found in {input_dir}")
            return []
        
        print(f"Found {len(video_files)} video files to process")
        
        processed_files = []
        for i, video_file in enumerate(video_files, 1):
            print(f"\n{'='*60}")
            print(f"Processing file {i}/{len(video_files)}: {video_file.name}")
            print(f"{'='*60}")
            
            output_file = output_path / f"processed_{video_file.name}"
            
            try:
                result = self.process_video(
                    str(video_file),
                    str(output_file),
                    **kwargs
                )
                processed_files.append(result)
                print(f"✓ Successfully processed: {video_file.name}")
                
            except Exception as e:
                print(f"✗ Error processing {video_file.name}: {e}")
                continue
        
        print(f"\nBatch processing complete: {len(processed_files)}/{len(video_files)} files processed")
        return processed_files
    
    def analyze_only(self, input_path: str, 
                    pitch_threshold: float = 6.0,
                    save_visualization: bool = True) -> dict:
        """
        Analyze video audio without processing (for preview/testing).
        
        Args:
            input_path: Path to input video file
            pitch_threshold: Pitch threshold for analysis
            save_visualization: Whether to save analysis plot
            
        Returns:
            Analysis results dictionary
        """
        print(f"Analyzing video: {input_path}")
        
        # Extract and analyze audio
        audio, sample_rate = self.audio_analyzer.extract_audio_from_video(input_path)
        analysis = self.audio_analyzer.analyze_pitch_levels(audio, pitch_threshold)
        
        # Beat detection
        beat_times, tempo = self.audio_analyzer.detect_beats(audio)
        
        # Add beat info to analysis
        analysis['beat_times'] = beat_times
        analysis['tempo'] = tempo
        
        print(f"Analysis Results:")
        print(f"  Duration: {analysis['audio_duration']:.2f}s")
        print(f"  Detected tempo: {tempo:.1f} BPM")
        print(f"  High-pitch segments: {len(analysis['segments'])}")
        print(f"  Total high-pitch duration: {sum(end-start for start, end in analysis['segments']):.2f}s")
        
        if save_visualization:
            viz_path = os.path.splitext(input_path)[0] + "_analysis.png"
            self.audio_analyzer.visualize_analysis(analysis, viz_path)
        
        return analysis


def main():
    """Main entry point for the command-line interface."""
    parser = argparse.ArgumentParser(
        description='Automatically split and rejoin videos based on audio pitch analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage - remove high-pitch segments
  python video_splitter.py input.mp4 output.mp4

  # Keep high-pitch segments but process them
  python video_splitter.py input.mp4 output.mp4 --keep-high-pitch

  # Custom pitch threshold and tempo
  python video_splitter.py input.mp4 output.mp4 --pitch-threshold 8 --target-tempo 120

  # Analyze only (no processing)
  python video_splitter.py input.mp4 --analyze-only

  # Batch process directory
  python video_splitter.py input_dir/ output_dir/ --batch
        """
    )
    
    parser.add_argument('input', help='Input video file or directory (for batch processing)')
    parser.add_argument('output', nargs='?', help='Output video file or directory')
    
    parser.add_argument('--pitch-threshold', type=float, default=6.0,
                       help='Pitch difference in dB above median for cutting (default: 6.0)')
    parser.add_argument('--min-segment-length', type=float, default=1.0,
                       help='Minimum segment length in seconds (default: 1.0)')
    parser.add_argument('--target-tempo', type=float,
                       help='Target tempo for beat matching (auto-detected if not specified)')
    parser.add_argument('--beat-match-tolerance', type=float, default=5.0,
                       help='Tolerance for beat matching in BPM (default: 5.0)')
    
    parser.add_argument('--keep-high-pitch', action='store_true',
                       help='Keep high-pitch segments with processing instead of removing them')
    parser.add_argument('--visualize', action='store_true',
                       help='Save analysis visualization plot')
    parser.add_argument('--analyze-only', action='store_true',
                       help='Only analyze audio without processing video')
    parser.add_argument('--batch', action='store_true',
                       help='Process all video files in input directory')
    
    parser.add_argument('--temp-dir', help='Directory for temporary files')
    
    args = parser.parse_args()
    
    # Validate arguments
    if not os.path.exists(args.input):
        print(f"Error: Input path '{args.input}' does not exist")
        return 1
    
    if args.analyze_only:
        if not os.path.isfile(args.input):
            print("Error: --analyze-only requires a single input video file")
            return 1
    elif not args.output:
        print("Error: Output path is required unless using --analyze-only")
        return 1
    
    # Create application instance
    app = VideoAutoSplitter(temp_dir=args.temp_dir)
    
    try:
        if args.analyze_only:
            # Analysis only mode
            app.analyze_only(
                input_path=args.input,
                pitch_threshold=args.pitch_threshold,
                save_visualization=True
            )
            
        elif args.batch:
            # Batch processing mode
            if not os.path.isdir(args.input):
                print("Error: --batch requires input to be a directory")
                return 1
                
            app.batch_process(
                input_dir=args.input,
                output_dir=args.output,
                pitch_threshold=args.pitch_threshold,
                min_segment_length=args.min_segment_length,
                target_tempo=args.target_tempo,
                beat_match_tolerance=args.beat_match_tolerance,
                keep_high_pitch=args.keep_high_pitch,
                visualize=args.visualize
            )
            
        else:
            # Single file processing mode
            if not os.path.isfile(args.input):
                print("Error: Input must be a video file for single file processing")
                return 1
                
            start_time = time.time()
            
            app.process_video(
                input_path=args.input,
                output_path=args.output,
                pitch_threshold=args.pitch_threshold,
                min_segment_length=args.min_segment_length,
                target_tempo=args.target_tempo,
                beat_match_tolerance=args.beat_match_tolerance,
                keep_high_pitch=args.keep_high_pitch,
                visualize=args.visualize
            )
            
            processing_time = time.time() - start_time
            print(f"\nTotal processing time: {processing_time:.2f}s")
    
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())