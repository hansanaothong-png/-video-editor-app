const API_BASE = 'https://video-editor-app.onrender.com/api';

class VideoAPI {
    static async getProjects() {
        const response = await fetch(`${API_BASE}/projects`);
        if (!response.ok) throw new Error('Failed to fetch projects');
        return response.json();
    }
    
    static async uploadVideo(file, options = {}) {
        const formData = new FormData();
        formData.append('file', file);
        if (options.title) formData.append('title', options.title);
        if (options.removeSilence) formData.append('remove_silence', 'true');
        if (options.removeUmUh) formData.append('remove_um_uh', 'true');
        if (options.autoSubtitles) formData.append('auto_subtitles', 'true');
        if (options.autoZoom) formData.append('auto_zoom', 'true');
        
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        return response.json();
    }
    
    static async deleteProject(projectId) {
        const response = await fetch(`${API_BASE}/projects/${projectId}`, {
            method: 'DELETE'
        });
        if (!response.ok) throw new Error('Failed to delete project');
        return response.json();
    }
    
    static async processVideo(projectId) {
        const response = await fetch(`${API_BASE}/projects/${projectId}/process`, {
            method: 'POST'
        });
        if (!response.ok) throw new Error('Failed to start processing');
        return response.json();
    }
    
    static async getStats() {
        const response = await fetch(`${API_BASE}/stats`);
        if (!response.ok) throw new Error('Failed to fetch stats');
        return response.json();
    }
    
    static async downloadVideo(projectId) {
        window.open(`${API_BASE}/projects/${projectId}/download`, '_blank');
    }
}