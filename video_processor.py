"""
Video Processing Module for Video Auto-Splitter
Handles video splitting, joining, and audio synchronization.
"""

import os
import tempfile
from typing import List, Tuple, Optional, Dict
import numpy as np
from moviepy import VideoFileClip, concatenate_videoclips, AudioFileClip
from pydub import AudioSegment
from pydub.effects import normalize
import librosa
import soundfile as sf


class VideoProcessor:
    """
    Handles video file operations including splitting, joining, and audio processing.
    """
    
    def __init__(self, temp_dir: Optional[str] = None):
        """
        Initialize the VideoProcessor.
        
        Args:
            temp_dir: Directory for temporary files. If None, uses system temp.
        """
        self.temp_dir = temp_dir or tempfile.gettempdir()
        self.temp_files = []  # Track temp files for cleanup
        
    def __del__(self):
        """Cleanup temporary files."""
        self.cleanup_temp_files()
    
    def cleanup_temp_files(self):
        """Remove all temporary files created during processing."""
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception as e:
                print(f"Warning: Could not remove temp file {temp_file}: {e}")
        self.temp_files.clear()
    
    def split_video_by_segments(self, input_path: str, 
                               segments: List[Tuple[float, float]],
                               output_dir: str) -> List[str]:
        """
        Split video into segments based on time ranges.
        
        Args:
            input_path: Path to input video file
            segments: List of (start_time, end_time) tuples in seconds
            output_dir: Directory to save split video files
            
        Returns:
            List of paths to created segment files
        """
        os.makedirs(output_dir, exist_ok=True)
        segment_paths = []
        
        print(f"Loading video: {input_path}")
        video = VideoFileClip(input_path)
        
        try:
            for i, (start_time, end_time) in enumerate(segments):
                # Extract segment
                segment = video.subclip(start_time, end_time)
                
                # Create output filename
                base_name = os.path.splitext(os.path.basename(input_path))[0]
                segment_path = os.path.join(output_dir, f"{base_name}_segment_{i+1:03d}.mp4")
                
                # Write segment
                print(f"Creating segment {i+1}: {start_time:.2f}s - {end_time:.2f}s")
                segment.write_videofile(
                    segment_path,
                    codec='libx264',
                    audio_codec='aac',
                    temp_audiofile=os.path.join(self.temp_dir, f'temp_audio_{i}.m4a'),
                    remove_temp=True,
                    verbose=False,
                    logger=None
                )
                
                segment_paths.append(segment_path)
                segment.close()
                
        finally:
            video.close()
        
        return segment_paths
    
    def extract_remaining_segments(self, input_path: str,
                                 high_pitch_segments: List[Tuple[float, float]],
                                 output_dir: str) -> List[str]:
        """
        Extract the segments between high-pitch regions (the "normal" segments).
        
        Args:
            input_path: Path to input video file
            high_pitch_segments: List of high-pitch segments to exclude
            output_dir: Directory to save remaining segments
            
        Returns:
            List of paths to remaining segment files
        """
        video = VideoFileClip(input_path)
        total_duration = video.duration
        
        # Find gaps between high-pitch segments
        remaining_segments = []
        current_time = 0
        
        # Sort segments by start time
        sorted_segments = sorted(high_pitch_segments, key=lambda x: x[0])
        
        for start, end in sorted_segments:
            # Add segment before current high-pitch segment
            if current_time < start:
                remaining_segments.append((current_time, start))
            current_time = max(current_time, end)
        
        # Add final segment if needed
        if current_time < total_duration:
            remaining_segments.append((current_time, total_duration))
        
        video.close()
        
        # Extract remaining segments
        return self.split_video_by_segments(input_path, remaining_segments, output_dir)
    
    def match_audio_tempo(self, audio_path: str, 
                         target_tempo: float,
                         output_path: str) -> str:
        """
        Match audio tempo using time-stretching while preserving pitch.
        
        Args:
            audio_path: Path to input audio file
            target_tempo: Target tempo in BPM
            output_path: Path for output audio file
            
        Returns:
            Path to tempo-matched audio file
        """
        # Load audio
        audio, sr = librosa.load(audio_path, sr=None)
        
        # Detect current tempo
        current_tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
        
        # Calculate stretch ratio
        stretch_ratio = target_tempo / current_tempo
        
        print(f"Tempo matching: {current_tempo:.1f} BPM -> {target_tempo:.1f} BPM (ratio: {stretch_ratio:.3f})")
        
        # Apply time stretching (preserving pitch)
        stretched_audio = librosa.effects.time_stretch(audio, rate=stretch_ratio)
        
        # Save stretched audio
        sf.write(output_path, stretched_audio, sr)
        
        return output_path
    
    def apply_audio_crossfade(self, audio_segments: List[str],
                            crossfade_duration: float = 0.1) -> AudioSegment:
        """
        Apply crossfade between audio segments for smooth transitions.
        
        Args:
            audio_segments: List of paths to audio segment files
            crossfade_duration: Crossfade duration in seconds
            
        Returns:
            Combined AudioSegment with crossfades
        """
        if not audio_segments:
            raise ValueError("No audio segments provided")
        
        # Load first segment
        combined = AudioSegment.from_file(audio_segments[0])
        
        # Apply crossfades between segments
        for audio_path in audio_segments[1:]:
            next_segment = AudioSegment.from_file(audio_path)
            
            # Apply crossfade
            crossfade_ms = int(crossfade_duration * 1000)
            combined = combined.append(next_segment, crossfade=crossfade_ms)
        
        return combined
    
    def beat_match_segments(self, segment_paths: List[str],
                          target_tempo: float,
                          output_dir: str) -> List[str]:
        """
        Apply beat matching to video segments.
        
        Args:
            segment_paths: List of paths to video segment files
            target_tempo: Target tempo for beat matching
            output_dir: Directory for processed segments
            
        Returns:
            List of paths to beat-matched video files
        """
        os.makedirs(output_dir, exist_ok=True)
        matched_paths = []
        
        for i, segment_path in enumerate(segment_paths):
            print(f"Beat matching segment {i+1}/{len(segment_paths)}")
            
            # Load video
            video = VideoFileClip(segment_path)
            
            # Extract audio for tempo analysis
            temp_audio_path = os.path.join(self.temp_dir, f"temp_audio_{i}.wav")
            video.audio.write_audiofile(temp_audio_path, verbose=False, logger=None)
            self.temp_files.append(temp_audio_path)
            
            # Apply tempo matching
            matched_audio_path = os.path.join(self.temp_dir, f"matched_audio_{i}.wav")
            self.match_audio_tempo(temp_audio_path, target_tempo, matched_audio_path)
            self.temp_files.append(matched_audio_path)
            
            # Create new video with matched audio
            matched_audio = AudioFileClip(matched_audio_path)
            
            # Adjust video speed to match audio
            audio_duration = matched_audio.duration
            video_duration = video.duration
            speed_factor = video_duration / audio_duration
            
            # Speed up/slow down video to match audio
            adjusted_video = video.fx(lambda clip: clip.set_duration(audio_duration))
            final_video = adjusted_video.set_audio(matched_audio)
            
            # Save matched segment
            base_name = os.path.splitext(os.path.basename(segment_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}_matched.mp4")
            
            final_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=os.path.join(self.temp_dir, f'temp_final_audio_{i}.m4a'),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            matched_paths.append(output_path)
            
            # Cleanup
            video.close()
            matched_audio.close()
            final_video.close()
        
        return matched_paths
    
    def join_video_segments(self, segment_paths: List[str],
                          output_path: str,
                          crossfade_duration: float = 0.1) -> str:
        """
        Join video segments into a single video file.
        
        Args:
            segment_paths: List of paths to video segment files
            output_path: Path for output joined video
            crossfade_duration: Duration of crossfade between segments
            
        Returns:
            Path to joined video file
        """
        if not segment_paths:
            raise ValueError("No video segments to join")
        
        print(f"Joining {len(segment_paths)} video segments...")
        
        # Load all video clips
        clips = []
        for path in segment_paths:
            clip = VideoFileClip(path)
            clips.append(clip)
        
        try:
            # Apply crossfade transitions if more than one clip
            if len(clips) > 1 and crossfade_duration > 0:
                # Apply crossfadein and crossfadeout to create smooth transitions
                processed_clips = [clips[0]]
                
                for i in range(1, len(clips)):
                    # Apply crossfadein to current clip
                    clip_with_fade = clips[i].crossfadein(crossfade_duration)
                    processed_clips.append(clip_with_fade)
                
                # Join with method that handles transitions
                final_video = concatenate_videoclips(processed_clips, method="compose")
            else:
                # Simple concatenation without crossfade
                final_video = concatenate_videoclips(clips, method="compose")
            
            # Write final video
            print(f"Writing final video to: {output_path}")
            final_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=os.path.join(self.temp_dir, 'temp_final_audio.m4a'),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
        finally:
            # Cleanup all clips
            for clip in clips:
                clip.close()
            if 'final_video' in locals():
                final_video.close()
        
        return output_path
    
    def process_video_smart_cut(self, input_path: str,
                               high_pitch_segments: List[Tuple[float, float]],
                               target_tempo: float,
                               output_path: str,
                               keep_high_pitch: bool = False) -> str:
        """
        Process video with smart cutting: remove or modify high-pitch segments.
        
        Args:
            input_path: Path to input video
            high_pitch_segments: List of (start, end) times for high-pitch segments
            target_tempo: Target tempo for beat matching
            output_path: Path for final output video
            keep_high_pitch: Whether to keep high-pitch segments (with processing) or remove them
            
        Returns:
            Path to processed video
        """
        print(f"Processing video with smart cut...")
        print(f"High-pitch segments: {len(high_pitch_segments)}")
        print(f"Keep high-pitch segments: {keep_high_pitch}")
        
        # Create temporary directories
        segments_dir = os.path.join(self.temp_dir, "segments")
        processed_dir = os.path.join(self.temp_dir, "processed")
        
        try:
            if keep_high_pitch:
                # Process all segments (both high-pitch and normal)
                all_segments = self._get_all_segments(input_path, high_pitch_segments)
                segment_paths = self.split_video_by_segments(input_path, all_segments, segments_dir)
                
                # Beat match all segments
                matched_paths = self.beat_match_segments(segment_paths, target_tempo, processed_dir)
                
            else:
                # Only keep normal segments (remove high-pitch)
                remaining_segments = self.extract_remaining_segments(
                    input_path, high_pitch_segments, segments_dir
                )
                
                # Beat match remaining segments
                matched_paths = self.beat_match_segments(remaining_segments, target_tempo, processed_dir)
            
            # Join all processed segments
            final_path = self.join_video_segments(matched_paths, output_path)
            
            print(f"Smart cut processing complete: {final_path}")
            return final_path
            
        except Exception as e:
            print(f"Error during smart cut processing: {e}")
            raise
    
    def _get_all_segments(self, input_path: str,
                         high_pitch_segments: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """
        Get all segments (both high-pitch and normal) in chronological order.
        
        Args:
            input_path: Path to input video
            high_pitch_segments: List of high-pitch segments
            
        Returns:
            List of all segments in chronological order
        """
        video = VideoFileClip(input_path)
        total_duration = video.duration
        video.close()
        
        all_segments = []
        current_time = 0
        
        # Sort high-pitch segments
        sorted_hp_segments = sorted(high_pitch_segments, key=lambda x: x[0])
        
        for hp_start, hp_end in sorted_hp_segments:
            # Add normal segment before high-pitch segment
            if current_time < hp_start:
                all_segments.append((current_time, hp_start))
            
            # Add high-pitch segment
            all_segments.append((hp_start, hp_end))
            current_time = max(current_time, hp_end)
        
        # Add final normal segment if needed
        if current_time < total_duration:
            all_segments.append((current_time, total_duration))
        
        return all_segments


def test_video_processor():
    """Test function for VideoProcessor (requires actual video file)."""
    try:
        print("VideoProcessor module loaded successfully!")
        print("Testing basic functionality...")
        
        # Create a test instance
        processor = VideoProcessor()
        
        # Test some basic methods without actual video files
        segments = [(10.0, 15.0), (30.0, 35.0)]
        print(f"Example high-pitch segments: {segments}")
        
        # Test segment calculation
        print("Basic initialization successful!")
        
        print("\nTo test with actual video files, use:")
        print("processor.process_video_smart_cut(input_path, segments, target_tempo, output_path)")
        
        return processor
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Some dependencies may not be available in this environment")
        return None


if __name__ == "__main__":
    test_video_processor()