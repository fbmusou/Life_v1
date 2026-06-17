"""
Life Archive — Pydantic V2 schemas for external API
"""
from typing import Optional
from pydantic import BaseModel, Field

class QuickCapture(BaseModel):
    text: str = Field(..., min_length=1, max_length=10_000)
    location_name: Optional[str] = Field(None, max_length=200)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)
    mood: Optional[str] = Field(None, max_length=10)
    tags: list[str] = Field(default_factory=list, max_length=10)

class QuickCaptureResponse(BaseModel):
    id: int
    message: str = "已记录"

class APIStatsResponse(BaseModel):
    total_entries: int
    total_media: int
    total_tags: int
    entries_this_week: int
    top_tags: list[dict]