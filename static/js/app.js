class VideoPitchProcessor {
    constructor() {
        this.currentFile = null;
        this.analysisResults = null;
        this.processingSegments = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupDragAndDrop();
        this.updateThresholdDisplay();
    }

    setupEventListeners() {
        // File input
        document.getElementById('fileInput').addEventListener('change', (e) => {
            this.handleFileSelect(e.target.files[0]);
        });

        // Upload area click
        document.getElementById('uploadArea').addEventListener('click', () => {
            document.getElementById('fileInput').click();
        });

        // Threshold slider
        document.getElementById('pitchThreshold').addEventListener('input', (e) => {
            this.updateThresholdDisplay();
        });

        // Action buttons
        document.getElementById('splitBtn').addEventListener('click', () => {
            this.splitVideo();
        });

        document.getElementById('joinBtn').addEventListener('click', () => {
            this.joinSegments();
        });

        document.getElementById('downloadBtn').addEventListener('click', () => {
            this.downloadAll();
        });
    }

    setupDragAndDrop() {
        const uploadArea = document.getElementById('uploadArea');

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleFileSelect(files[0]);
            }
        });
    }

    updateThresholdDisplay() {
        const threshold = document.getElementById('pitchThreshold').value;
        document.getElementById('thresholdValue').textContent = `${threshold} dB`;
    }

    handleFileSelect(file) {
        if (!file) return;

        // Validate file type
        const allowedTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv', 'audio/wav', 'audio/mp3', 'audio/m4a'];
        if (!allowedTypes.includes(file.type)) {
            this.showNotification('Please select a valid video or audio file.', 'error');
            return;
        }

        this.currentFile = file;
        this.showNotification(`File selected: ${file.name}`, 'success');
        this.analyzeFile();
    }

    async analyzeFile() {
        if (!this.currentFile) return;

        this.showProcessingStatus('Analyzing audio and detecting pitch variations...', 0);
        
        const formData = new FormData();
        formData.append('file', this.currentFile);
        formData.append('threshold_db', document.getElementById('pitchThreshold').value);

        try {
            this.updateProgress(25);
            this.updateStatusText('Loading audio file...');

            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            this.updateProgress(50);
            this.updateStatusText('Processing pitch analysis...');

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            this.updateProgress(75);
            this.updateStatusText('Detecting beats and segments...');

            const data = await response.json();
            
            this.updateProgress(100);
            this.updateStatusText('Analysis complete!');

            setTimeout(() => {
                this.hideProcessingStatus();
                this.displayAnalysisResults(data);
            }, 500);

        } catch (error) {
            console.error('Analysis error:', error);
            this.hideProcessingStatus();
            this.showNotification('Error analyzing file: ' + error.message, 'error');
        }
    }

    displayAnalysisResults(data) {
        this.analysisResults = data;
        
        // Update summary stats
        const pitchAnalysis = data.pitch_analysis;
        const beatAnalysis = data.beat_analysis;
        
        if (pitchAnalysis.success) {
            document.getElementById('totalDuration').textContent = this.formatTime(pitchAnalysis.total_duration);
            document.getElementById('segmentCount').textContent = pitchAnalysis.segments.length;
        }
        
        if (beatAnalysis.success) {
            document.getElementById('tempo').textContent = Math.round(beatAnalysis.tempo);
        }

        // Populate segments table
        this.populateSegmentsTable(pitchAnalysis.segments);

        // Show results section
        document.getElementById('analysisResults').style.display = 'block';
    }

    populateSegmentsTable(segments) {
        const tbody = document.getElementById('segmentsTableBody');
        tbody.innerHTML = '';

        segments.forEach((segment, index) => {
            const row = document.createElement('tr');
            row.className = 'hover:bg-gray-50';
            
            row.innerHTML = `
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    Segment ${index + 1}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    ${this.formatTime(segment.start_time)}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    ${this.formatTime(segment.duration)}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    ${segment.max_pitch_db.toFixed(2)} dB
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    <button class="text-blue-600 hover:text-blue-900" onclick="app.previewSegment(${index})">
                        <i class="fas fa-play mr-1"></i>Preview
                    </button>
                </td>
            `;
            
            tbody.appendChild(row);
        });
    }

    async splitVideo() {
        if (!this.analysisResults || !this.currentFile) return;

        this.showProcessingStatus('Splitting video into segments...', 0);
        
        const formData = new FormData();
        formData.append('file', this.currentFile);
        formData.append('segments', JSON.stringify(this.analysisResults.pitch_analysis.segments));
        formData.append('threshold_db', document.getElementById('pitchThreshold').value);

        try {
            this.updateProgress(25);
            this.updateStatusText('Preparing video for splitting...');

            const response = await fetch('/api/split', {
                method: 'POST',
                body: formData
            });

            this.updateProgress(50);
            this.updateStatusText('Extracting video segments...');

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            this.updateProgress(75);
            this.updateStatusText('Finalizing segments...');

            const data = await response.json();
            
            this.updateProgress(100);
            this.updateStatusText('Video splitting complete!');

            setTimeout(() => {
                this.hideProcessingStatus();
                this.showDownloadSection(data.segments);
                this.showNotification('Video successfully split into segments!', 'success');
            }, 500);

        } catch (error) {
            console.error('Splitting error:', error);
            this.hideProcessingStatus();
            this.showNotification('Error splitting video: ' + error.message, 'error');
        }
    }

    async joinSegments() {
        if (!this.processingSegments || this.processingSegments.length === 0) {
            this.showNotification('No segments available to join. Please split a video first.', 'warning');
            return;
        }

        this.showProcessingStatus('Joining video segments...', 0);
        
        const segmentPaths = this.processingSegments.map(seg => seg.path);
        const outputFilename = `joined_${Date.now()}.mp4`;

        try {
            this.updateProgress(25);
            this.updateStatusText('Preparing segments for joining...');

            const response = await fetch('/api/join', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    segment_paths: segmentPaths,
                    output_filename: outputFilename
                })
            });

            this.updateProgress(50);
            this.updateStatusText('Concatenating video segments...');

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            this.updateProgress(75);
            this.updateStatusText('Finalizing joined video...');

            const data = await response.json();
            
            this.updateProgress(100);
            this.updateStatusText('Video joining complete!');

            setTimeout(() => {
                this.hideProcessingStatus();
                this.showNotification('Video segments successfully joined!', 'success');
                this.addDownloadFile(outputFilename, 'Joined Video');
            }, 500);

        } catch (error) {
            console.error('Joining error:', error);
            this.hideProcessingStatus();
            this.showNotification('Error joining segments: ' + error.message, 'error');
        }
    }

    showDownloadSection(segments) {
        this.processingSegments = segments;
        
        const downloadSection = document.getElementById('downloadSection');
        const downloadFiles = document.getElementById('downloadFiles');
        
        downloadFiles.innerHTML = '';
        
        // Add individual segments
        segments.forEach((segment, index) => {
            this.addDownloadFile(segment.filename, `Segment ${index + 1}`, segment.path);
        });
        
        downloadSection.style.display = 'block';
    }

    addDownloadFile(filename, label, filepath = null) {
        const downloadFiles = document.getElementById('downloadFiles');
        
        const fileDiv = document.createElement('div');
        fileDiv.className = 'flex items-center justify-between p-3 bg-gray-50 rounded-lg';
        
        fileDiv.innerHTML = `
            <div class="flex items-center">
                <i class="fas fa-file-video text-blue-600 mr-3"></i>
                <div>
                    <div class="font-medium text-gray-900">${label}</div>
                    <div class="text-sm text-gray-500">${filename}</div>
                </div>
            </div>
            <button class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors" 
                    onclick="app.downloadFile('${filename}')">
                <i class="fas fa-download mr-2"></i>Download
            </button>
        `;
        
        downloadFiles.appendChild(fileDiv);
    }

    async downloadFile(filename) {
        try {
            const response = await fetch(`/api/download/${filename}`);
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = filename;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            } else {
                throw new Error('Download failed');
            }
        } catch (error) {
            console.error('Download error:', error);
            this.showNotification('Error downloading file: ' + error.message, 'error');
        }
    }

    downloadAll() {
        const downloadButtons = document.querySelectorAll('#downloadFiles button');
        downloadButtons.forEach(button => {
            button.click();
        });
    }

    previewSegment(index) {
        if (!this.analysisResults || !this.analysisResults.pitch_analysis.segments[index]) return;
        
        const segment = this.analysisResults.pitch_analysis.segments[index];
        this.showNotification(`Segment ${index + 1}: ${this.formatTime(segment.start_time)} - ${this.formatTime(segment.end_time)}`, 'info');
    }

    showProcessingStatus(statusText, progress) {
        document.getElementById('processingStatus').style.display = 'block';
        document.getElementById('analysisResults').style.display = 'none';
        this.updateStatusText(statusText);
        this.updateProgress(progress);
    }

    hideProcessingStatus() {
        document.getElementById('processingStatus').style.display = 'none';
    }

    updateStatusText(text) {
        document.getElementById('statusText').textContent = text;
    }

    updateProgress(percent) {
        document.getElementById('progressBar').style.width = `${percent}%`;
        document.getElementById('progressPercent').textContent = `${percent}%`;
    }

    formatTime(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 max-w-sm ${
            type === 'error' ? 'bg-red-500 text-white' :
            type === 'success' ? 'bg-green-500 text-white' :
            type === 'warning' ? 'bg-yellow-500 text-white' :
            'bg-blue-500 text-white'
        }`;
        
        notification.innerHTML = `
            <div class="flex items-center">
                <i class="fas fa-${type === 'error' ? 'exclamation-circle' : type === 'success' ? 'check-circle' : type === 'warning' ? 'exclamation-triangle' : 'info-circle'} mr-2"></i>
                <span>${message}</span>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new VideoPitchProcessor();
});

// Add some utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Add keyboard shortcuts
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey) {
        switch (e.key) {
            case 'u':
                e.preventDefault();
                document.getElementById('fileInput').click();
                break;
            case 's':
                e.preventDefault();
                if (window.app && window.app.analysisResults) {
                    window.app.splitVideo();
                }
                break;
            case 'j':
                e.preventDefault();
                if (window.app && window.app.processingSegments.length > 0) {
                    window.app.joinSegments();
                }
                break;
        }
    }
});