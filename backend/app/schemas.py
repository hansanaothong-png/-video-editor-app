from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class ProjectStatus(str, Enum):
    UPLOADING = "uploading"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ProjectCreate(BaseModel):
    title: str
    remove_silence: bool = True
    silence_threshold: float = -40.0
    min_silence_duration: float = 0.3
    remove_um_uh: bool = False
    auto_subtitles: bool = False
    auto_zoom: bool = False
    output_format: str = "mp4"

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[ProjectStatus] = None
    progress: Optional[float] = None
    remove_silence: Optional[bool] = None
    silence_threshold: Optional[float] = None
    min_silence_duration: Optional[float] = None

class ProjectResponse(BaseModel):
    id: int
    title: str
    filename: str
    duration: float
    file_size: int
    status: ProjectStatus
    progress: float
    created_at: datetime
    updated_at: Optional[datetime]
    output_path: Optional[str] = None
    remove_silence: bool
    auto_subtitles: bool
    auto_zoom: bool
    
    class Config:
        from_attributes = True

class UploadResponse(BaseModel):
    project_id: int
    filename: str
    upload_url: str
    message: str

class JobStatus(BaseModel):
    job_id: int
    project_id: int
    status: str
    progress: float
    error: Optional[str] = None