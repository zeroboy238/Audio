import librosa
import numpy as np
import cv2
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips
import os
import tempfile
import json
from typing import List, Tuple, Dict
import matplotlib.pyplot as plt
import seaborn as sns

class VideoProcessor:
    def __init__(self):
        self.sample_rate = 22050
        self.hop_length = 512
        self.frame_length = 2048
        
    def process_video(self, input_path: str, pitch_threshold: float = 3.0, 
                     beat_sync: bool = True, output_folder: str = "processed") -> Dict:
        """
        Main method to process video with audio pitch detection and beat synchronization
        
        Args:
            input_path: Path to input video file
            pitch_threshold: Pitch change threshold in dB
            beat_sync: Whether to synchronize with beat
            output_folder: Output directory for processed files
            
        Returns:
            Dictionary with processing results
        """
        print(f"Processing video: {input_path}")
        
        # Load video and extract audio
        video_clip = VideoFileClip(input_path)
        audio = video_clip.audio
        
        # Extract audio features
        audio_array = audio.to_soundarray(fps=self.sample_rate)
        if len(audio_array.shape) > 1:
            audio_array = audio_array.mean(axis=1)  # Convert to mono
        
        # Detect pitch changes
        pitch_segments = self._detect_pitch_changes(audio_array, pitch_threshold)
        print(f"Detected {len(pitch_segments)} pitch change segments")
        
        # Detect beats if requested
        beat_times = None
        if beat_sync:
            beat_times = self._detect_beats(audio_array)
            print(f"Detected {len(beat_times)} beats")
        
        # Split video based on pitch changes
        video_segments = self._split_video_by_pitch(video_clip, pitch_segments, beat_times)
        
        # Join segments with beat synchronization
        final_video = self._join_segments_with_beat_sync(video_segments, beat_times)
        
        # Save processed video
        output_filename = f"processed_{os.path.basename(input_path)}"
        output_path = os.path.join(output_folder, output_filename)
        final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
        
        # Clean up
        video_clip.close()
        final_video.close()
        for segment in video_segments:
            segment.close()
        
        # Generate analysis report
        analysis_report = self._generate_analysis_report(pitch_segments, beat_times, output_path)
        
        return {
            'output_file': output_filename,
            'segments_created': len(video_segments),
            'pitch_changes_detected': len(pitch_segments),
            'beats_detected': len(beat_times) if beat_times else 0,
            'analysis_report': analysis_report
        }
    
    def _detect_pitch_changes(self, audio_array: np.ndarray, threshold: float) -> List[Dict]:
        """
        Detect segments where audio pitch changes significantly
        
        Args:
            audio_array: Audio data as numpy array
            threshold: Pitch change threshold in dB
            
        Returns:
            List of dictionaries with segment information
        """
        # Extract pitch using librosa
        pitches, magnitudes = librosa.piptrack(y=audio_array, sr=self.sample_rate, 
                                            hop_length=self.hop_length, fmin=librosa.note_to_hz('C2'),
                                            fmax=librosa.note_to_hz('C7'))
        
        # Get the pitch values with highest magnitude at each time step
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch_values.append(pitches[index, t])
        
        pitch_values = np.array(pitch_values)
        
        # Convert to dB scale
        pitch_db = 20 * np.log10(pitch_values + 1e-10)
        
        # Detect significant pitch changes
        pitch_diff = np.diff(pitch_db)
        change_indices = np.where(np.abs(pitch_diff) > threshold)[0]
        
        # Group consecutive changes into segments
        segments = []
        if len(change_indices) > 0:
            start_idx = change_indices[0]
            current_segment = [start_idx]
            
            for i in range(1, len(change_indices)):
                if change_indices[i] - change_indices[i-1] <= 10:  # Within 10 frames
                    current_segment.append(change_indices[i])
                else:
                    # End of current segment
                    segments.append({
                        'start_time': start_idx * self.hop_length / self.sample_rate,
                        'end_time': current_segment[-1] * self.hop_length / self.sample_rate,
                        'start_frame': start_idx,
                        'end_frame': current_segment[-1],
                        'pitch_change': np.mean(pitch_diff[current_segment])
                    })
                    start_idx = change_indices[i]
                    current_segment = [start_idx]
            
            # Add final segment
            segments.append({
                'start_time': start_idx * self.hop_length / self.sample_rate,
                'end_time': current_segment[-1] * self.hop_length / self.sample_rate,
                'start_frame': start_idx,
                'end_frame': current_segment[-1],
                'pitch_change': np.mean(pitch_diff[current_segment])
            })
        
        return segments
    
    def _detect_beats(self, audio_array: np.ndarray) -> List[float]:
        """
        Detect beat times in the audio
        
        Args:
            audio_array: Audio data as numpy array
            
        Returns:
            List of beat times in seconds
        """
        # Detect onset strength
        onset_env = librosa.onset.onset_strength(y=audio_array, sr=self.sample_rate)
        
        # Detect beats
        tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env, sr=self.sample_rate)
        
        # Convert frame indices to time
        beat_times = librosa.frames_to_time(beats, sr=self.sample_rate)
        
        return beat_times.tolist()
    
    def _split_video_by_pitch(self, video_clip: VideoFileClip, pitch_segments: List[Dict], 
                             beat_times: List[float]) -> List[VideoFileClip]:
        """
        Split video into segments based on pitch changes
        
        Args:
            video_clip: Original video clip
            pitch_segments: List of pitch change segments
            beat_times: List of beat times
            
        Returns:
            List of video segments
        """
        segments = []
        
        if not pitch_segments:
            # If no pitch changes detected, return original video
            return [video_clip]
        
        # Add start and end times
        all_times = [0.0] + [seg['start_time'] for seg in pitch_segments] + [video_clip.duration]
        all_times = sorted(list(set(all_times)))  # Remove duplicates and sort
        
        # Create segments
        for i in range(len(all_times) - 1):
            start_time = all_times[i]
            end_time = all_times[i + 1]
            
            if end_time > start_time:
                segment = video_clip.subclip(start_time, end_time)
                segments.append(segment)
        
        return segments
    
    def _join_segments_with_beat_sync(self, segments: List[VideoFileClip], 
                                    beat_times: List[float]) -> VideoFileClip:
        """
        Join video segments with beat synchronization
        
        Args:
            segments: List of video segments
            beat_times: List of beat times
            
        Returns:
            Final joined video clip
        """
        if len(segments) == 1:
            return segments[0]
        
        # If no beats detected, just concatenate normally
        if not beat_times:
            return concatenate_videoclips(segments)
        
        # Adjust segment boundaries to align with beats
        adjusted_segments = []
        
        for i, segment in enumerate(segments):
            segment_duration = segment.duration
            
            # Find the closest beat to the segment start
            if i == 0:
                # First segment starts at 0
                adjusted_segments.append(segment)
            else:
                # Find optimal start time near a beat
                optimal_start = self._find_optimal_beat_alignment(segment, beat_times)
                if optimal_start is not None:
                    # Adjust segment to start at optimal beat
                    adjusted_segment = segment.subclip(optimal_start)
                    adjusted_segments.append(adjusted_segment)
                else:
                    adjusted_segments.append(segment)
        
        return concatenate_videoclips(adjusted_segments)
    
    def _find_optimal_beat_alignment(self, segment: VideoFileClip, beat_times: List[float]) -> float:
        """
        Find optimal start time for a segment to align with beats
        
        Args:
            segment: Video segment
            beat_times: List of beat times
            
        Returns:
            Optimal start time offset, or None if no good alignment found
        """
        segment_duration = segment.duration
        
        # Look for beats within the first few seconds of the segment
        search_window = min(2.0, segment_duration / 2)
        
        # Find beats that fall within the search window
        relevant_beats = [bt for bt in beat_times if 0 <= bt <= search_window]
        
        if not relevant_beats:
            return None
        
        # Choose the beat closest to the start
        optimal_beat = min(relevant_beats, key=lambda x: abs(x - 0))
        
        # Only use this beat if it's reasonably close to the start
        if optimal_beat <= search_window:
            return optimal_beat
        
        return None
    
    def _generate_analysis_report(self, pitch_segments: List[Dict], 
                                beat_times: List[float], output_path: str) -> Dict:
        """
        Generate a comprehensive analysis report
        
        Args:
            pitch_segments: List of pitch change segments
            beat_times: List of beat times
            output_path: Path to output video
            
        Returns:
            Analysis report dictionary
        """
        report = {
            'pitch_analysis': {
                'total_segments': len(pitch_segments),
                'average_pitch_change': np.mean([abs(seg['pitch_change']) for seg in pitch_segments]) if pitch_segments else 0,
                'max_pitch_change': max([abs(seg['pitch_change']) for seg in pitch_segments]) if pitch_segments else 0,
                'segments': pitch_segments
            },
            'beat_analysis': {
                'total_beats': len(beat_times),
                'estimated_tempo': len(beat_times) / (max(beat_times) if beat_times else 1) * 60 if beat_times else 0,
                'beat_times': beat_times
            },
            'output_info': {
                'file_path': output_path,
                'file_size_mb': os.path.getsize(output_path) / (1024 * 1024) if os.path.exists(output_path) else 0
            }
        }
        
        return report
    
    def create_visualization(self, audio_array: np.ndarray, pitch_segments: List[Dict], 
                           beat_times: List[float], output_path: str):
        """
        Create a visualization of the audio analysis
        
        Args:
            audio_array: Audio data
            pitch_segments: Pitch change segments
            beat_times: Beat times
            output_path: Path to save visualization
        """
        plt.figure(figsize=(15, 10))
        
        # Plot waveform
        plt.subplot(3, 1, 1)
        time = np.linspace(0, len(audio_array) / self.sample_rate, len(audio_array))
        plt.plot(time, audio_array)
        plt.title('Audio Waveform')
        plt.xlabel('Time (s)')
        plt.ylabel('Amplitude')
        
        # Plot pitch changes
        plt.subplot(3, 1, 2)
        pitches, magnitudes = librosa.piptrack(y=audio_array, sr=self.sample_rate, 
                                            hop_length=self.hop_length)
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch_values.append(pitches[index, t])
        
        pitch_time = np.linspace(0, len(pitch_values) * self.hop_length / self.sample_rate, len(pitch_values))
        plt.plot(pitch_time, pitch_values)
        plt.title('Pitch Over Time')
        plt.xlabel('Time (s)')
        plt.ylabel('Pitch (Hz)')
        
        # Mark pitch change segments
        for segment in pitch_segments:
            plt.axvspan(segment['start_time'], segment['end_time'], alpha=0.3, color='red')
        
        # Plot beats
        plt.subplot(3, 1, 3)
        plt.plot(time, audio_array)
        plt.title('Audio with Beat Markers')
        plt.xlabel('Time (s)')
        plt.ylabel('Amplitude')
        
        # Mark beats
        for beat_time in beat_times:
            plt.axvline(x=beat_time, color='green', linestyle='--', alpha=0.7)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()