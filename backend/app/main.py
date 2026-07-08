from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .database import engine
from .models import Base
from .config import settings
from .api import upload, projects, videos
from .utils.helpers import ensure_directory

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Video Editor Pro", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
ensure_directory(settings.UPLOAD_DIR)
ensure_directory(settings.OUTPUT_DIR)

# Include routers
app.include_router(upload.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(videos.router, prefix="/api")

@app.get("/")
async def root():
    return {
        "message": "Video Editor Pro API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/api/stats")
async def get_stats():
    from sqlalchemy.orm import Session
    from .database import SessionLocal
    from .models import VideoProject, ProjectStatus
    
    db = SessionLocal()
    try:
        total = db.query(VideoProject).count()
        completed = db.query(VideoProject).filter(VideoProject.status == ProjectStatus.COMPLETED).count()
        processing = db.query(VideoProject).filter(VideoProject.status == ProjectStatus.PROCESSING).count()
        failed = db.query(VideoProject).filter(VideoProject.status == ProjectStatus.FAILED).count()
        
        return {
            "total_projects": total,
            "completed": completed,
            "processing": processing,
            "failed": failed
        }
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)