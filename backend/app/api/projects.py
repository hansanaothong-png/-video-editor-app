from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import os

from ..database import get_db
from ..models import VideoProject, ProjectStatus
from ..schemas import ProjectResponse

# Create router
router = APIRouter()

@router.get("/projects", response_model=List[ProjectResponse])
async def get_projects(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all projects"""
    projects = db.query(VideoProject).order_by(
        VideoProject.created_at.desc()
    ).offset(skip).limit(limit).all()
    return projects

@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a specific project"""
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    return project

@router.delete("/projects/{project_id}")
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete a project and its files"""
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    
    # Delete files
    if os.path.exists(project.file_path):
        os.remove(project.file_path)
    if project.output_path and os.path.exists(project.output_path):
        os.remove(project.output_path)
    
    db.delete(project)
    db.commit()
    return {"message": "Project deleted successfully"}

@router.get("/projects/{project_id}/download")
async def download_video(project_id: int, db: Session = Depends(get_db)):
    """Get download URL for processed video"""
    from fastapi.responses import FileResponse
    
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    
    if project.status != ProjectStatus.COMPLETED:
        raise HTTPException(400, "Video not ready for download")
    
    if not project.output_path or not os.path.exists(project.output_path):
        raise HTTPException(404, "Output file not found")
    
    return FileResponse(
        project.output_path,
        filename=f"edited_{project.filename}",
        media_type="video/mp4"
    )