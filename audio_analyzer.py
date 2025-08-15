"""
Audio Analysis Module for Video Auto-Splitter
Handles pitch detection, beat analysis, and audio feature extraction.
"""

import librosa
import numpy as np
import scipy.signal
from typing import List, Tuple, Dict, Optional
import matplotlib.pyplot as plt


class AudioAnalyzer:
    """
    Analyzes audio for pitch detection, beat tracking, and temporal features.
    """
    
    def __init__(self, sample_rate: int = 22050, hop_length: int = 512):
        """
        Initialize the AudioAnalyzer.
        
        Args:
            sample_rate: Target sample rate for audio processing
            hop_length: Number of samples between successive frames
        """
        self.sample_rate = sample_rate
        self.hop_length = hop_length
        self.frame_length = hop_length * 4  # Window length for analysis
        
    def extract_audio_from_video(self, video_path: str) -> Tuple[np.ndarray, int]:
        """
        Extract audio from video file using librosa.
        
        Args:
            video_path: Path to input video file
            
        Returns:
            Tuple of (audio_data, sample_rate)
        """
        try:
            # Load audio from video file
            audio, sr = librosa.load(video_path, sr=self.sample_rate)
            print(f"Extracted audio: {len(audio)} samples at {sr} Hz")
            return audio, sr
        except Exception as e:
            raise ValueError(f"Failed to extract audio from {video_path}: {str(e)}")
    
    def detect_pitch(self, audio: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect pitch (fundamental frequency) over time using librosa's piptrack.
        
        Args:
            audio: Audio time series
            
        Returns:
            Tuple of (times, pitches) where pitches are in Hz
        """
        # Compute pitch using piptrack (more accurate for single sources)
        pitches, magnitudes = librosa.piptrack(
            y=audio, 
            sr=self.sample_rate,
            hop_length=self.hop_length,
            threshold=0.1
        )
        
        # Extract most confident pitch at each time frame
        pitch_track = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t] if magnitudes[index, t] > 0 else 0
            pitch_track.append(pitch)
        
        # Convert frame indices to time
        times = librosa.frames_to_time(
            range(len(pitch_track)), 
            sr=self.sample_rate,
            hop_length=self.hop_length
        )
        
        return times, np.array(pitch_track)
    
    def detect_spectral_centroid(self, audio: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect spectral centroid (brightness/pitch center) over time.
        
        Args:
            audio: Audio time series
            
        Returns:
            Tuple of (times, spectral_centroid)
        """
        centroid = librosa.feature.spectral_centroid(
            y=audio,
            sr=self.sample_rate,
            hop_length=self.hop_length
        )[0]
        
        times = librosa.frames_to_time(
            range(len(centroid)),
            sr=self.sample_rate,
            hop_length=self.hop_length
        )
        
        return times, centroid
    
    def analyze_pitch_levels(self, audio: np.ndarray, 
                           threshold_db: float = 6.0) -> Dict:
        """
        Analyze pitch levels and identify segments above threshold.
        
        Args:
            audio: Audio time series
            threshold_db: Threshold in dB above median for segment detection
            
        Returns:
            Dictionary containing analysis results
        """
        # Get pitch and spectral centroid
        times, pitches = self.detect_pitch(audio)
        _, centroid = self.detect_spectral_centroid(audio)
        
        # Convert to dB scale for better analysis
        # Use spectral centroid as it's more robust than pitch for level detection
        centroid_db = librosa.amplitude_to_db(centroid, ref=np.max)
        
        # Calculate baseline (median level)
        baseline_db = np.median(centroid_db[centroid_db > -60])  # Ignore very quiet parts
        
        # Find segments above threshold
        threshold_level = baseline_db + threshold_db
        above_threshold = centroid_db > threshold_level
        
        # Find contiguous segments
        segments = self._find_segments(times, above_threshold)
        
        return {
            'times': times,
            'pitches': pitches,
            'spectral_centroid': centroid,
            'centroid_db': centroid_db,
            'baseline_db': baseline_db,
            'threshold_level': threshold_level,
            'above_threshold': above_threshold,
            'segments': segments,
            'audio_duration': len(audio) / self.sample_rate
        }
    
    def detect_beats(self, audio: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Detect beats and estimate tempo.
        
        Args:
            audio: Audio time series
            
        Returns:
            Tuple of (beat_times, tempo_bpm)
        """
        # Detect beats
        tempo, beat_frames = librosa.beat.beat_track(
            y=audio,
            sr=self.sample_rate,
            hop_length=self.hop_length,
            units='frames'
        )
        
        # Convert beat frames to time
        beat_times = librosa.frames_to_time(
            beat_frames,
            sr=self.sample_rate,
            hop_length=self.hop_length
        )
        
        return beat_times, tempo
    
    def detect_onset(self, audio: np.ndarray) -> np.ndarray:
        """
        Detect onset times (note/sound starts).
        
        Args:
            audio: Audio time series
            
        Returns:
            Array of onset times in seconds
        """
        onset_frames = librosa.onset.onset_detect(
            y=audio,
            sr=self.sample_rate,
            hop_length=self.hop_length,
            units='frames'
        )
        
        onset_times = librosa.frames_to_time(
            onset_frames,
            sr=self.sample_rate,
            hop_length=self.hop_length
        )
        
        return onset_times
    
    def _find_segments(self, times: np.ndarray, 
                      condition: np.ndarray,
                      min_duration: float = 0.5) -> List[Tuple[float, float]]:
        """
        Find contiguous segments where condition is True.
        
        Args:
            times: Time array
            condition: Boolean array indicating condition
            min_duration: Minimum segment duration in seconds
            
        Returns:
            List of (start_time, end_time) tuples
        """
        segments = []
        in_segment = False
        start_time = 0
        
        for i, (time, cond) in enumerate(zip(times, condition)):
            if cond and not in_segment:
                # Start of segment
                in_segment = True
                start_time = time
            elif not cond and in_segment:
                # End of segment
                in_segment = False
                duration = time - start_time
                if duration >= min_duration:
                    segments.append((start_time, time))
        
        # Handle case where segment continues to end
        if in_segment:
            duration = times[-1] - start_time
            if duration >= min_duration:
                segments.append((start_time, times[-1]))
        
        return segments
    
    def find_optimal_cut_points(self, audio: np.ndarray, 
                              segments: List[Tuple[float, float]],
                              beat_times: np.ndarray) -> List[Tuple[float, float]]:
        """
        Find optimal cut points near segment boundaries, aligned to beats.
        
        Args:
            audio: Audio time series
            segments: List of (start_time, end_time) tuples for high-pitch segments
            beat_times: Array of beat times
            
        Returns:
            List of (cut_start, cut_end) tuples aligned to beats
        """
        optimal_cuts = []
        
        for start, end in segments:
            # Find nearest beats to segment boundaries
            start_beat_idx = np.argmin(np.abs(beat_times - start))
            end_beat_idx = np.argmin(np.abs(beat_times - end))
            
            # Get beat-aligned cut points
            cut_start = beat_times[start_beat_idx]
            cut_end = beat_times[end_beat_idx]
            
            # Ensure we have a valid segment
            if cut_end > cut_start:
                optimal_cuts.append((cut_start, cut_end))
        
        return optimal_cuts
    
    def visualize_analysis(self, analysis: Dict, output_path: Optional[str] = None):
        """
        Create visualization of the audio analysis.
        
        Args:
            analysis: Analysis results from analyze_pitch_levels
            output_path: Optional path to save the plot
        """
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        
        times = analysis['times']
        
        # Plot spectral centroid
        axes[0].plot(times, analysis['centroid_db'], label='Spectral Centroid (dB)')
        axes[0].axhline(y=analysis['baseline_db'], color='green', 
                       linestyle='--', label='Baseline')
        axes[0].axhline(y=analysis['threshold_level'], color='red', 
                       linestyle='--', label='Threshold')
        axes[0].set_ylabel('Level (dB)')
        axes[0].set_title('Audio Level Analysis')
        axes[0].legend()
        axes[0].grid(True)
        
        # Plot pitch
        pitch_plot = analysis['pitches'].copy()
        pitch_plot[pitch_plot == 0] = np.nan  # Don't plot zero pitches
        axes[1].plot(times, pitch_plot, 'b-', alpha=0.7)
        axes[1].set_ylabel('Pitch (Hz)')
        axes[1].set_title('Pitch Detection')
        axes[1].grid(True)
        
        # Highlight segments above threshold
        axes[2].fill_between(times, 0, 1, where=analysis['above_threshold'], 
                           alpha=0.3, color='red', label='Above Threshold')
        
        # Mark detected segments
        for i, (start, end) in enumerate(analysis['segments']):
            axes[2].axvspan(start, end, alpha=0.5, color='orange', 
                          label='Detected Segment' if i == 0 else "")
        
        axes[2].set_ylabel('Detection')
        axes[2].set_xlabel('Time (s)')
        axes[2].set_title('Segment Detection')
        axes[2].legend()
        axes[2].grid(True)
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            print(f"Analysis plot saved to: {output_path}")
        else:
            plt.show()
        
        plt.close()


def test_audio_analyzer():
    """Test function for AudioAnalyzer with a synthetic signal."""
    # Create synthetic test signal
    duration = 10  # seconds
    sample_rate = 22050
    t = np.linspace(0, duration, int(duration * sample_rate))
    
    # Create a signal with varying pitch levels
    signal = (np.sin(2 * np.pi * 440 * t) +  # Base tone
             0.5 * np.sin(2 * np.pi * 880 * t * (1 + 0.1 * np.sin(t))) +  # Varying higher pitch
             0.2 * np.random.normal(0, 1, len(t)))  # Noise
    
    # Add segments with higher spectral content
    high_freq_segments = [(2, 4), (6, 8)]
    for start, end in high_freq_segments:
        start_idx = int(start * sample_rate)
        end_idx = int(end * sample_rate)
        signal[start_idx:end_idx] += 0.3 * np.sin(2 * np.pi * 1760 * t[start_idx:end_idx])
    
    # Test the analyzer
    analyzer = AudioAnalyzer()
    analysis = analyzer.analyze_pitch_levels(signal, threshold_db=3.0)
    
    print("Audio Analysis Test Results:")
    print(f"Duration: {analysis['audio_duration']:.2f} seconds")
    print(f"Baseline level: {analysis['baseline_db']:.2f} dB")
    print(f"Threshold level: {analysis['threshold_level']:.2f} dB")
    print(f"Detected segments: {len(analysis['segments'])}")
    
    for i, (start, end) in enumerate(analysis['segments']):
        print(f"  Segment {i+1}: {start:.2f}s - {end:.2f}s ({end-start:.2f}s duration)")
    
    # Test beat detection
    beat_times, tempo = analyzer.detect_beats(signal)
    print(f"\nBeat Detection:")
    print(f"Estimated tempo: {tempo.item():.1f} BPM")
    print(f"Detected {len(beat_times)} beats")
    
    return analyzer, analysis


if __name__ == "__main__":
    test_audio_analyzer()