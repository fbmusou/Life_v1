"""
Life Archive — Pydantic V2 schemas for Entry
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator
from app.schemas.tag import TagOut
from app.schemas.media import MediaOut


class EntryCreate(BaseModel):
    """Schema for creating a new entry."""
    title: Optional[str] = Field(None, max_length=200)
    content: str = Field(..., min_length=1, max_length=500_000)
    local_timestamp: Optional[datetime] = None
    timezone: str = Field("Asia/Shanghai", max_length=40)
    location_name: Optional[str] = Field(None, max_length=200)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)
    mood: Optional[str] = Field(None, max_length=10)
    weather: Optional[str] = Field(None, max_length=50)
    entry_type: str = Field("note", max_length=20)
    tags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _require_lat_lon_together(self):
        """Both lat & lon must be present together, or both absent."""
        lat = self.latitude
        lon = self.longitude
        if (lat is None) != (lon is None):
            raise ValueError("latitude and longitude must both be set or both be None")
        return self

    @field_validator("entry_type")
    @classmethod
    def _validate_entry_type(cls, v):
        allowed = {
            "note", "journal", "milestone", "dream", "idea", "travel",
            "book", "movie", "music", "concert",
            "job", "project",
            "expense", "income",
            "health", "checkup",
            "trip",
            "person",
            "goal", "habit",
            "capsule",
            "home_move", "home_item", "skill",
        }
        if v not in allowed:
            raise ValueError(f"entry_type must be one of {allowed}")
        return v


class EntryUpdate(BaseModel):
    """Partial update for an entry."""
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = Field(None, max_length=500_000)
    local_timestamp: Optional[datetime] = None
    timezone: Optional[str] = Field(None, max_length=40)
    location_name: Optional[str] = Field(None, max_length=200)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)
    mood: Optional[str] = Field(None, max_length=10)
    weather: Optional[str] = Field(None, max_length=50)
    entry_type: Optional[str] = Field(None, max_length=20)
    is_favorite: Optional[bool] = None
    tags: Optional[list[str]] = None

    @field_validator("entry_type")
    @classmethod
    def _validate_entry_type(cls, v):
        if v is None:
            return v
        allowed = {
            "note", "journal", "milestone", "dream", "idea", "travel",
            "book", "movie", "music", "concert",
            "job", "project",
            "expense", "income",
            "health", "checkup",
            "trip",
            "person",
            "goal", "habit",
            "capsule",
            "home_move", "home_item", "skill",
        }
        if v not in allowed:
            raise ValueError(f"entry_type must be one of {allowed}")
        return v


class EntryOut(BaseModel):
    """Full entry response."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: Optional[str]
    content: str
    timestamp_utc: datetime
    local_timestamp: datetime
    timezone: str
    location_name: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    mood: Optional[str]
    weather: Optional[str]
    entry_type: str
    is_favorite: bool
    word_count: int
    created_at: datetime
    updated_at: datetime
    tags: list[TagOut] = Field(default_factory=list)
    media: list[MediaOut] = Field(default_factory=list)
    snippet: Optional[str] = None


class EntryBrief(BaseModel):
    """Lightweight entry for timeline."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: Optional[str]
    content: str
    timestamp_utc: datetime
    local_timestamp: datetime
    timezone: str
    location_name: Optional[str]
    mood: Optional[str]
    entry_type: str
    is_favorite: bool
    word_count: int
    tags: list[TagOut] = Field(default_factory=list)
    media_count: int = 0
    first_thumbnail: Optional[str] = None


class TimelineResponse(BaseModel):
    """Paginated timeline."""
    entries: list[EntryBrief]
    page: int
    per_page: int
    total: int
    has_more: bool