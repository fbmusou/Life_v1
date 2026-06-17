"""
Life Archive — Pydantic V2 schemas for Media
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

class MediaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    original_filename: str
    storage_path: str
    thumbnail_path: Optional[str]
    media_type: str
    mime_type: Optional[str]
    file_size: int
    width: Optional[int]
    height: Optional[int]
    duration: Optional[float]
    is_processed: bool
    taken_at: Optional[datetime]
    gps_latitude: Optional[float]
    gps_longitude: Optional[float]
    camera_model: Optional[str]
    created_at: datetime