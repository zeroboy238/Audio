from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import os
import tempfile
import uuid
from werkzeug.utils import secure_filename
import json
from video_processor import VideoProcessor

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv'}

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    
    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())
        file_extension = filename.rsplit('.', 1)[1].lower()
        new_filename = f"{unique_id}.{file_extension}"
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'file_id': unique_id,
            'filename': filename,
            'message': 'Video uploaded successfully'
        })
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/process', methods=['POST'])
def process_video():
    data = request.get_json()
    file_id = data.get('file_id')
    pitch_threshold = data.get('pitch_threshold', 3.0)  # dB threshold
    beat_sync = data.get('beat_sync', True)
    
    if not file_id:
        return jsonify({'error': 'File ID required'}), 400
    
    # Find the uploaded file
    uploaded_files = os.listdir(app.config['UPLOAD_FOLDER'])
    target_file = None
    for f in uploaded_files:
        if f.startswith(file_id):
            target_file = f
            break
    
    if not target_file:
        return jsonify({'error': 'File not found'}), 400
    
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], target_file)
    
    try:
        # Process the video
        processor = VideoProcessor()
        result = processor.process_video(
            input_path=input_path,
            pitch_threshold=pitch_threshold,
            beat_sync=beat_sync,
            output_folder=app.config['PROCESSED_FOLDER']
        )
        
        return jsonify({
            'success': True,
            'result': result,
            'message': 'Video processed successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(app.config['PROCESSED_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/status/<file_id>')
def get_status(file_id):
    # Check processing status
    processed_files = os.listdir(app.config['PROCESSED_FOLDER'])
    matching_files = [f for f in processed_files if file_id in f]
    
    if matching_files:
        return jsonify({
            'status': 'completed',
            'files': matching_files
        })
    else:
        return jsonify({
            'status': 'processing'
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)