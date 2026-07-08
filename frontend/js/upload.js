class UploadManager {
    constructor() {
        this.uploadZone = document.getElementById('upload-zone');
        this.fileInput = document.getElementById('file-input');
        this.queue = document.getElementById('upload-queue');
        this.uploads = [];
        
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        // Click to upload
        this.uploadZone.addEventListener('click', () => {
            this.fileInput.click();
        });
        
        // File selection
        this.fileInput.addEventListener('change', (e) => {
            this.handleFiles(e.target.files);
            this.fileInput.value = '';
        });
        
        // Drag and drop
        this.uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.uploadZone.classList.add('dragover');
        });
        
        this.uploadZone.addEventListener('dragleave', () => {
            this.uploadZone.classList.remove('dragover');
        });
        
        this.uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            this.uploadZone.classList.remove('dragover');
            this.handleFiles(e.dataTransfer.files);
        });
    }
    
    handleFiles(files) {
        Array.from(files).forEach(file => {
            if (file.type.startsWith('video/')) {
                this.addToQueue(file);
                this.uploadFile(file);
            } else {
                alert(`${file.name} is not a video file`);
            }
        });
    }
    
    addToQueue(file) {
        const id = Date.now() + Math.random();
        const item = document.createElement('div');
        item.className = 'upload-item';
        item.id = `upload-${id}`;
        item.innerHTML = `
            <div class="file-info">
                <div class="name">${file.name}</div>
                <div class="size">${this.formatFileSize(file.size)}</div>
            </div>
            <div class="upload-progress" style="flex: 1;">
                <div class="progress-bar" style="width: 100%;">
                    <div class="progress-fill" id="progress-${id}" style="width: 0%;"></div>
                </div>
            </div>
            <div class="upload-status" id="status-${id}">
                <i class="fas fa-spinner fa-spin"></i>
                <span>Uploading...</span>
            </div>
        `;
        this.queue.prepend(item);
        
        this.uploads.push({ id, file, item });
    }
    
    async uploadFile(file) {
        const options = {
            title: file.name.replace(/\.[^/.]+$/, ''),
            removeSilence: document.getElementById('remove-silence').checked,
            removeUmUh: document.getElementById('remove-um-uh').checked,
            autoSubtitles: document.getElementById('auto-subtitles').checked,
            autoZoom: document.getElementById('auto-zoom').checked
        };
        
        try {
            const result = await VideoAPI.uploadVideo(file, options);
            this.updateStatus(result.project_id, 'success', 'Completed!');
            
            // Refresh dashboard
            setTimeout(() => Dashboard.refresh(), 1000);
        } catch (error) {
            console.error('Upload failed:', error);
            this.updateStatus(null, 'error', 'Failed');
        }
    }
    
    updateStatus(id, type, message) {
        const statusEl = document.getElementById(`status-${id}`);
        if (!statusEl) return;
        
        if (type === 'success') {
            statusEl.innerHTML = `<i class="fas fa-check-circle" style="color: var(--success-color);"></i> ${message}`;
        } else if (type === 'error') {
            statusEl.innerHTML = `<i class="fas fa-times-circle" style="color: var(--danger-color);"></i> ${message}`;
        }
    }
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    }
}

// Initialize upload manager when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.uploadManager = new UploadManager();
});