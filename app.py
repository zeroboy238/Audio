import os
import tempfile
import json
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
import librosa
import numpy as np
import cv2
import ffmpeg
from pydub import AudioSegment
import soundfile as sf
from scipy.signal import find_peaks
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'wav', 'mp3', 'm4a'}

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def analyze_audio_pitch(audio_path, threshold_db=3.0):
    """
    Analyze audio file for pitch variations and detect segments with higher pitch
    """
    try:
        # Load audio file
        y, sr = librosa.load(audio_path, sr=None)
        
        # Extract pitch (fundamental frequency)
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr, threshold=0.1)
        
        # Get the pitch values for each frame
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_values.append(pitch)
        
        # Convert to numpy array
        pitch_values = np.array(pitch_values)
        
        # Calculate pitch in dB (relative to mean)
        pitch_db = 20 * np.log10(pitch_values / np.mean(pitch_values))
        
        # Find segments where pitch is higher than threshold
        high_pitch_indices = np.where(pitch_db > threshold_db)[0]
        
        # Group consecutive high pitch segments
        segments = []
        if len(high_pitch_indices) > 0:
            start_idx = high_pitch_indices[0]
            prev_idx = start_idx
            
            for idx in high_pitch_indices[1:]:
                if idx != prev_idx + 1:
                    # End of segment
                    end_idx = prev_idx
                    start_time = start_idx * librosa.frames_to_time(1, sr=sr)
                    end_time = end_idx * librosa.frames_to_time(1, sr=sr)
                    segments.append({
                        'start_time': start_time,
                        'end_time': end_time,
                        'duration': end_time - start_time,
                        'max_pitch_db': float(np.max(pitch_db[start_idx:end_idx+1]))
                    })
                    start_idx = idx
                prev_idx = idx
            
            # Add last segment
            end_time = prev_idx * librosa.frames_to_time(1, sr=sr)
            start_time = start_idx * librosa.frames_to_time(1, sr=sr)
            segments.append({
                'start_time': start_time,
                'end_time': end_time,
                'duration': end_time - start_time,
                'max_pitch_db': float(np.max(pitch_db[start_idx:prev_idx+1]))
            })
        
        return {
            'success': True,
            'segments': segments,
            'total_duration': len(y) / sr,
            'sample_rate': sr,
            'pitch_statistics': {
                'mean_pitch': float(np.mean(pitch_values)),
                'std_pitch': float(np.std(pitch_values)),
                'max_pitch_db': float(np.max(pitch_db))
            }
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def detect_beats(audio_path):
    """
    Detect beats in audio file for synchronization
    """
    try:
        # Load audio file
        y, sr = librosa.load(audio_path, sr=None)
        
        # Detect tempo and beats
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        
        # Convert beat frames to time
        beat_times = librosa.frames_to_time(beats, sr=sr)
        
        # Calculate beat intervals
        beat_intervals = np.diff(beat_times)
        
        return {
            'success': True,
            'tempo': float(tempo),
            'beat_times': beat_times.tolist(),
            'beat_intervals': beat_intervals.tolist(),
            'total_beats': len(beats)
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def split_video_by_pitch(video_path, segments, output_folder):
    """
    Split video based on detected pitch segments
    """
    try:
        output_files = []
        
        for i, segment in enumerate(segments):
            start_time = segment['start_time']
            duration = segment['duration']
            
            output_filename = f"segment_{i+1}_{start_time:.2f}s_{duration:.2f}s.mp4"
            output_path = os.path.join(output_folder, output_filename)
            
            # Use ffmpeg to extract segment
            stream = ffmpeg.input(video_path, ss=start_time, t=duration)
            stream = ffmpeg.output(stream, output_path, acodec='copy', vcodec='copy')
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            output_files.append({
                'filename': output_filename,
                'path': output_path,
                'start_time': start_time,
                'duration': duration
            })
        
        return {
            'success': True,
            'segments': output_files
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def join_video_segments(segment_paths, output_path):
    """
    Join video segments back together
    """
    try:
        # Create a file list for ffmpeg
        file_list_path = os.path.join(os.path.dirname(output_path), 'file_list.txt')
        
        with open(file_list_path, 'w') as f:
            for segment_path in segment_paths:
                f.write(f"file '{segment_path}'\n")
        
        # Use ffmpeg to concatenate
        stream = ffmpeg.input(file_list_path, f='concat', safe=0)
        stream = ffmpeg.output(stream, output_path, c='copy')
        ffmpeg.run(stream, overwrite_output=True, quiet=True)
        
        # Clean up
        os.remove(file_list_path)
        
        return {
            'success': True,
            'output_path': output_path
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

@app.route('/')
def index():
    """
    Serve the main application page
    """
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze_video():
    """
    Analyze video/audio file for pitch variations
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Get threshold from request
        threshold_db = float(request.form.get('threshold_db', 3.0))
        
        # Analyze audio pitch
        pitch_analysis = analyze_audio_pitch(filepath, threshold_db)
        
        # Detect beats
        beat_analysis = detect_beats(filepath)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify({
            'pitch_analysis': pitch_analysis,
            'beat_analysis': beat_analysis,
            'filename': filename
        })
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/split', methods=['POST'])
def split_video():
    """
    Split video based on pitch analysis
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Get segments from request
        segments_data = request.form.get('segments')
        if not segments_data:
            return jsonify({'error': 'No segments data provided'}), 400
        
        segments = json.loads(segments_data)
        threshold_db = float(request.form.get('threshold_db', 3.0))
        
        # Analyze and get segments
        pitch_analysis = analyze_audio_pitch(filepath, threshold_db)
        
        if not pitch_analysis['success']:
            os.remove(filepath)
            return jsonify({'error': pitch_analysis['error']}), 500
        
        # Split video
        output_folder = os.path.join(PROCESSED_FOLDER, filename.rsplit('.', 1)[0])
        os.makedirs(output_folder, exist_ok=True)
        
        split_result = split_video_by_pitch(filepath, pitch_analysis['segments'], output_folder)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        if split_result['success']:
            return jsonify({
                'success': True,
                'segments': split_result['segments'],
                'output_folder': output_folder
            })
        else:
            return jsonify({'error': split_result['error']}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/join', methods=['POST'])
def join_videos():
    """
    Join video segments back together
    """
    data = request.get_json()
    
    if not data or 'segment_paths' not in data:
        return jsonify({'error': 'No segment paths provided'}), 400
    
    segment_paths = data['segment_paths']
    output_filename = data.get('output_filename', 'joined_video.mp4')
    
    output_path = os.path.join(PROCESSED_FOLDER, output_filename)
    
    join_result = join_video_segments(segment_paths, output_path)
    
    if join_result['success']:
        return jsonify({
            'success': True,
            'output_path': output_path,
            'output_filename': output_filename
        })
    else:
        return jsonify({'error': join_result['error']}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    """
    Download processed file
    """
    file_path = os.path.join(PROCESSED_FOLDER, filename)
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return jsonify({'error': 'File not found'}), 404

@app.route('/api/health')
def health_check():
    """
    Health check endpoint
    """
    return jsonify({'status': 'healthy', 'message': 'Video processing API is running'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)