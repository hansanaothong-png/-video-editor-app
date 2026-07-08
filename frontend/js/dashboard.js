class Dashboard {
    static async loadStats() {
        try {
            const stats = await VideoAPI.getStats();
            document.getElementById('total-projects').textContent = stats.total_projects;
            document.getElementById('completed-projects').textContent = stats.completed;
            document.getElementById('processing-projects').textContent = stats.processing;
            document.getElementById('failed-projects').textContent = stats.failed;
        } catch (error) {
            console.error('Failed to load stats:', error);
        }
    }
    
    static async loadRecentProjects() {
        try {
            const projects = await VideoAPI.getProjects();
            const container = document.getElementById('recent-projects-list');
            const recent = projects.slice(0, 5);
            
            if (recent.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-video" style="font-size: 3rem; color: var(--text-secondary);"></i>
                        <p style="color: var(--text-secondary); margin-top: 1rem;">No projects yet. Upload your first video!</p>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = recent.map(project => ProjectCard.render(project)).join('');
        } catch (error) {
            console.error('Failed to load projects:', error);
        }
    }
    
    static async refresh() {
        await Promise.all([
            this.loadStats(),
            this.loadRecentProjects()
        ]);
    }
}

const ProjectCard = {
    render(project) {
        const statusColors = {
            queued: '#666',
            processing: '#FF9800',
            completed: '#4CAF50',
            failed: '#f44336'
        };
        
        const statusIcon = {
            queued: 'fa-clock',
            processing: 'fa-spinner fa-spin',
            completed: 'fa-check-circle',
            failed: 'fa-times-circle'
        };
        
        return `
            <div class="project-item" data-id="${project.id}">
                <div class="project-info">
                    <div class="project-thumbnail">
                        <i class="fas fa-film"></i>
                    </div>
                    <div class="project-details">
                        <h4>${this.escapeHtml(project.title)}</h4>
                        <div class="meta">
                            ${project.filename} • 
                            ${project.duration ? Math.round(project.duration) + 's' : 'Unknown duration'} • 
                            ${this.formatFileSize(project.file_size)}
                        </div>
                    </div>
                </div>
                <div class="project-status">
                    <span class="status-badge ${project.status}" style="background: ${statusColors[project.status]}">
                        <i class="fas ${statusIcon[project.status]}"></i>
                        ${project.status.charAt(0).toUpperCase() + project.status.slice(1)}
                    </span>
                    ${project.status === 'processing' ? `
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: ${project.progress || 0}%"></div>
                        </div>
                    ` : ''}
                    <div class="project-actions">
                        ${project.status === 'completed' ? `
                            <button class="btn-icon" onclick="Dashboard.downloadProject(${project.id})" title="Download">
                                <i class="fas fa-download"></i>
                            </button>
                        ` : ''}
                        ${project.status === 'queued' ? `
                            <button class="btn-icon" onclick="Dashboard.processProject(${project.id})" title="Process">
                                <i class="fas fa-play"></i>
                            </button>
                        ` : ''}
                        <button class="btn-icon" onclick="Dashboard.deleteProject(${project.id})" title="Delete">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
    },
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    }
};

// Dashboard methods
Dashboard.downloadProject = async function(projectId) {
    try {
        await VideoAPI.downloadVideo(projectId);
    } catch (error) {
        console.error('Download failed:', error);
        alert('Failed to download video');
    }
};

Dashboard.processProject = async function(projectId) {
    try {
        const result = await VideoAPI.processVideo(projectId);
        alert('Processing started!');
        this.refresh();
    } catch (error) {
        console.error('Processing failed:', error);
        alert('Failed to start processing');
    }
};

Dashboard.deleteProject = async function(projectId) {
    if (!confirm('Are you sure you want to delete this project?')) return;
    
    try {
        await VideoAPI.deleteProject(projectId);
        this.refresh();
    } catch (error) {
        console.error('Deletion failed:', error);
        alert('Failed to delete project');
    }
};