from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, Enum
from sqlalchemy.sql import func
from .database import Base
import enum

class ProjectStatus(str, enum.Enum):
    UPLOADING = "uploading"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class VideoProject(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    output_path = Column(String(500), nullable=True)
    duration = Column(Float, default=0.0)
    file_size = Column(Integer, default=0)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.UPLOADING)
    progress = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Processing settings
    remove_silence = Column(Boolean, default=True)
    silence_threshold = Column(Float, default=-40.0)
    min_silence_duration = Column(Float, default=0.3)
    remove_um_uh = Column(Boolean, default=False)
    auto_subtitles = Column(Boolean, default=False)
    auto_zoom = Column(Boolean, default=False)
    output_format = Column(String(10), default="mp4")
    
    # Metadata
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    fps = Column(Float, nullable=True)
    bitrate = Column(String(20), nullable=True)

class ProcessingJob(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, index=True)
    job_type = Column(String(50))  # silence_removal, subtitle, zoom, etc.
    status = Column(String(20), default="pending")
    progress = Column(Float, default=0.0)
    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)