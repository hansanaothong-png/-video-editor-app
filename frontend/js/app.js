// Navigation
document.querySelectorAll('.sidebar nav a').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        
        // Update active link
        document.querySelectorAll('.sidebar nav a').forEach(a => a.classList.remove('active'));
        link.classList.add('active');
        
        // Show page
        const page = link.dataset.page;
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById(`page-${page}`).classList.add('active');
        
        // Update title
        document.getElementById('page-title').textContent = link.textContent.trim();
        
        // Refresh page data
        if (page === 'dashboard') {
            Dashboard.refresh();
        } else if (page === 'projects') {
            loadAllProjects();
        }
    });
});

// Theme toggle
document.getElementById('theme-toggle').addEventListener('click', () => {
    document.body.classList.toggle('light-mode');
    const icon = document.querySelector('#theme-toggle i');
    if (document.body.classList.contains('light-mode')) {
        icon.className = 'fas fa-sun';
    } else {
        icon.className = 'fas fa-moon';
    }
});

// Load all projects
async function loadAllProjects() {
    try {
        const projects = await VideoAPI.getProjects();
        const container = document.getElementById('projects-list');
        const filter = document.getElementById('status-filter').value;
        
        const filtered = filter === 'all' 
            ? projects 
            : projects.filter(p => p.status === filter);
        
        if (filtered.length === 0) {
            container.innerHTML = `
                <div class="empty-state" style="text-align: center; padding: 3rem; color: var(--text-secondary);">
                    <i class="fas fa-folder-open" style="font-size: 3rem; margin-bottom: 1rem;"></i>
                    <p>No projects found</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = filtered.map(project => ProjectCard.render(project)).join('');
    } catch (error) {
        console.error('Failed to load projects:', error);
    }
}

// Filter projects
document.getElementById('status-filter').addEventListener('change', loadAllProjects);
document.getElementById('refresh-projects').addEventListener('click', loadAllProjects);

// Settings
document.getElementById('silence-threshold').addEventListener('input', (e) => {
    document.getElementById('threshold-value').textContent = `${e.target.value} dB`;
});

document.getElementById('min-silence').addEventListener('input', (e) => {
    document.getElementById('silence-duration-value').textContent = `${e.target.value}s`;
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    Dashboard.refresh();
    loadAllProjects();
});

// Auto-refresh dashboard every 30 seconds
setInterval(() => {
    if (document.getElementById('page-dashboard').classList.contains('active')) {
        Dashboard.refresh();
    }
}, 30000);