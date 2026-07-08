from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
import os
import shutil

from ..database import get_db
from ..models import VideoProject, ProjectStatus
from ..utils.helpers import generate_unique_filename, ensure_directory
from ..config import settings

# Create router
router = APIRouter()

@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a video file"""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(400, "No file selected")
        
        # Create uploads directory if it doesn't exist
        ensure_directory(settings.UPLOAD_DIR)
        
        # Generate unique filename
        unique_filename = generate_unique_filename(file.filename)
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = os.path.getsize(file_path)
        
        # Create project in database
        project = VideoProject(
            title=os.path.splitext(file.filename)[0],
            filename=file.filename,
            file_path=file_path,
            file_size=file_size,
            status=ProjectStatus.QUEUED
        )
        db.add(project)
        db.commit()
        db.refresh(project)
        
        return {
            "message": "File uploaded successfully",
            "project_id": project.id,
            "filename": file.filename,
            "size": file_size
        }
        
    except Exception as e:
        # Clean up file if upload failed
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(500, f"Upload failed: {str(e)}")