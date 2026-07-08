from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime

from ..database import get_db
from ..models import VideoProject, ProjectStatus
from ..config import settings
from ..services.video_processor import VideoProcessor

# Create router
router = APIRouter()
video_processor = VideoProcessor()

def process_video_background(project_id: int, db: Session):
    """Background task to process video"""
    try:
        # Get project
        project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
        if not project:
            return
        
        # Update status
        project.status = ProjectStatus.PROCESSING
        project.progress = 0
        db.commit()
        
        # Step 1: Get video info
        info = video_processor.get_video_info(project.file_path)
        project.duration = info.get('duration', 0)
        project.width = info.get('width', 0)
        project.height = info.get('height', 0)
        project.fps = info.get('fps', 0)
        project.progress = 50
        db.commit()
        
        # Step 2: Create output path
        output_filename = f"processed_{project.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Copy the file as processed (for now)
        shutil.copy2(project.file_path, output_path)
        project.output_path = output_path
        project.progress = 100
        db.commit()
        
        # Complete
        project.status = ProjectStatus.COMPLETED
        project.progress = 100
        db.commit()
        
    except Exception as e:
        # Handle error
        project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
        if project:
            project.status = ProjectStatus.FAILED
            project.progress = 0
            db.commit()
        print(f"Processing error: {str(e)}")

@router.post("/projects/{project_id}/process")
async def process_video(
    project_id: int, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start processing a video"""
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    
    if project.status == ProjectStatus.PROCESSING:
        raise HTTPException(400, "Project is already being processed")
    
    if project.status == ProjectStatus.COMPLETED:
        raise HTTPException(400, "Project is already completed")
    
    # Start background processing
    background_tasks.add_task(process_video_background, project_id, db)
    
    return {
        "message": "Processing started",
        "project_id": project_id,
        "status": "processing"
    }

@router.get("/projects/{project_id}/status")
async def get_processing_status(project_id: int, db: Session = Depends(get_db)):
    """Get processing status"""
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    
    return {
        "project_id": project.id,
        "status": project.status,
        "progress": project.progress,
        "duration": project.duration
    }