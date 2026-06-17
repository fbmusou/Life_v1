"""
Life Archive — Pydantic schemas for music records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class MusicAlbumCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    artist: str = Field(..., min_length=1, max_length=200)
    release_date: Optional[date] = None
    cover_path: Optional[str] = Field(None, max_length=500)
    track_count: Optional[int] = Field(None, ge=1)


class MusicAlbumOut(BaseModel):
    id: int
    title: str
    artist: str
    release_date: Optional[date] = None
    cover_path: Optional[str] = None
    track_count: Optional[int] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class MusicTrackCreate(BaseModel):
    entry_id: int
    album_id: Optional[int] = None
    song_title: str = Field(..., min_length=1, max_length=300)
    artist: Optional[str] = Field(None, max_length=200)
    duration_sec: Optional[int] = Field(None, gt=0)
    rating: Optional[int] = Field(None, ge=1, le=5)
    lyric_excerpt: Optional[str] = None


class MusicTrackUpdate(BaseModel):
    album_id: Optional[int] = None
    song_title: Optional[str] = None
    artist: Optional[str] = None
    duration_sec: Optional[int] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    lyric_excerpt: Optional[str] = None


class MusicTrackOut(BaseModel):
    id: int
    entry_id: int
    album_id: Optional[int] = None
    song_title: str
    artist: Optional[str] = None
    duration_sec: Optional[int] = None
    rating: Optional[int] = None
    lyric_excerpt: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class MusicConcertCreate(BaseModel):
    entry_id: int
    artist: str = Field(..., min_length=1, max_length=200)
    tour_name: Optional[str] = Field(None, max_length=300)
    venue: Optional[str] = Field(None, max_length=300)
    city: Optional[str] = Field(None, max_length=100)
    date: Optional[date] = None
    ticket_price: Optional[float] = Field(None, ge=0)
    setlist: Optional[str] = None


class MusicConcertOut(BaseModel):
    id: int
    entry_id: int
    artist: str
    tour_name: Optional[str] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    date: Optional[date] = None
    ticket_price: Optional[float] = None
    setlist: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
