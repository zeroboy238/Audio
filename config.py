"""
Configuration file for Video Pitch Split & Beat Sync App
Modify these settings to customize the application behavior
"""

import os

# Flask Configuration
FLASK_CONFIG = {
    'DEBUG': True,
    'HOST': '0.0.0.0',
    'PORT': 5000,
    'MAX_CONTENT_LENGTH': 500 * 1024 * 1024,  # 500MB max file size
}

# File Upload Configuration
UPLOAD_CONFIG = {
    'UPLOAD_FOLDER': 'uploads',
    'PROCESSED_FOLDER': 'processed',
    'ALLOWED_EXTENSIONS': {'mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv'},
    'MAX_FILE_SIZE': 500 * 1024 * 1024,  # 500MB
}

# Audio Processing Configuration
AUDIO_CONFIG = {
    'SAMPLE_RATE': 22050,        # Hz - Lower for faster processing
    'HOP_LENGTH': 512,           # Samples - Temporal resolution
    'FRAME_LENGTH': 2048,        # Samples - Frequency resolution
    'FMIN': 65.41,               # Hz - C2 note (lowest pitch to detect)
    'FMAX': 2093.0,              # Hz - C7 note (highest pitch to detect)
}

# Pitch Detection Configuration
PITCH_CONFIG = {
    'DEFAULT_THRESHOLD': 3.0,    # dB - Default pitch change sensitivity
    'MIN_THRESHOLD': 1.0,        # dB - Minimum threshold
    'MAX_THRESHOLD': 10.0,       # dB - Maximum threshold
    'SEGMENT_MERGE_FRAMES': 10,  # Frames - Merge consecutive changes within this range
}

# Beat Detection Configuration
BEAT_CONFIG = {
    'ENABLED_BY_DEFAULT': True,  # Enable beat sync by default
    'SEARCH_WINDOW': 2.0,        # Seconds - Look for beats within this window
    'MIN_BEAT_STRENGTH': 0.1,    # Minimum onset strength for beat detection
}

# Video Processing Configuration
VIDEO_CONFIG = {
    'OUTPUT_CODEC': 'libx264',           # Video codec for output
    'AUDIO_CODEC': 'aac',               # Audio codec for output
    'VIDEO_BITRATE': '2000k',           # Video bitrate
    'AUDIO_BITRATE': '128k',            # Audio bitrate
    'FRAME_RATE': None,                  # None = keep original, or specify fps
    'RESOLUTION': None,                  # None = keep original, or specify (width, height)
}

# Processing Configuration
PROCESSING_CONFIG = {
    'ENABLE_PROGRESS_TRACKING': True,    # Show progress during processing
    'ENABLE_ANALYSIS_REPORT': True,      # Generate detailed analysis report
    'ENABLE_VISUALIZATION': False,       # Create audio analysis plots (can be slow)
    'CLEANUP_TEMP_FILES': True,         # Remove temporary files after processing
    'MAX_PROCESSING_TIME': 3600,        # Maximum processing time in seconds (1 hour)
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    'ENABLE_MULTITHREADING': True,       # Use multiple CPU cores if available
    'CHUNK_SIZE': 1024 * 1024,          # Bytes - Process files in chunks
    'MEMORY_LIMIT': 2 * 1024 * 1024 * 1024,  # 2GB memory limit
}

# Logging Configuration
LOGGING_CONFIG = {
    'LEVEL': 'INFO',                     # DEBUG, INFO, WARNING, ERROR
    'FORMAT': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'FILE': 'app.log',                   # Log file path
    'MAX_SIZE': 10 * 1024 * 1024,       # 10MB max log file size
    'BACKUP_COUNT': 5,                   # Number of backup log files
}

# Security Configuration
SECURITY_CONFIG = {
    'ENABLE_CSRF_PROTECTION': True,      # Enable CSRF protection
    'SECRET_KEY': os.environ.get('SECRET_KEY', 'your-secret-key-change-this'),
    'SESSION_TIMEOUT': 3600,            # Session timeout in seconds
    'MAX_LOGIN_ATTEMPTS': 5,            # Maximum failed login attempts
}

# Development Configuration
DEV_CONFIG = {
    'ENABLE_DEBUG_MODE': True,           # Enable debug mode for development
    'ENABLE_TEST_ROUTES': True,          # Enable test routes for development
    'ENABLE_MOCK_PROCESSING': False,     # Use mock processing for testing
    'LOG_PROCESSING_STEPS': True,        # Log detailed processing steps
}

# Get configuration based on environment
def get_config(environment='development'):
    """Get configuration based on environment"""
    if environment == 'production':
        FLASK_CONFIG['DEBUG'] = False
        DEV_CONFIG['ENABLE_DEBUG_MODE'] = False
        DEV_CONFIG['ENABLE_TEST_ROUTES'] = False
        DEV_CONFIG['LOG_PROCESSING_STEPS'] = False
        LOGGING_CONFIG['LEVEL'] = 'WARNING'
    
    return {
        'flask': FLASK_CONFIG,
        'upload': UPLOAD_CONFIG,
        'audio': AUDIO_CONFIG,
        'pitch': PITCH_CONFIG,
        'beat': BEAT_CONFIG,
        'video': VIDEO_CONFIG,
        'processing': PROCESSING_CONFIG,
        'performance': PERFORMANCE_CONFIG,
        'logging': LOGGING_CONFIG,
        'security': SECURITY_CONFIG,
        'dev': DEV_CONFIG
    }

# Default configuration
DEFAULT_CONFIG = get_config()

# Export all configurations
__all__ = [
    'FLASK_CONFIG', 'UPLOAD_CONFIG', 'AUDIO_CONFIG', 'PITCH_CONFIG',
    'BEAT_CONFIG', 'VIDEO_CONFIG', 'PROCESSING_CONFIG', 'PERFORMANCE_CONFIG',
    'LOGGING_CONFIG', 'SECURITY_CONFIG', 'DEV_CONFIG', 'DEFAULT_CONFIG',
    'get_config'
]