"""
Life Archive — Pydantic schemas for movie/show records.
"""
from typing import Optional
from pydantic import BaseModel, Field


class MovieShowCreate(BaseModel):
    entry_id: int
    title: str = Field(..., min_length=1, max_length=300)
    original_title: Optional[str] = Field(None, max_length=300)
    director: Optional[str] = Field(None, max_length=200)
    country: Optional[str] = Field(None, max_length=100)
    year: Optional[int] = Field(None, ge=1888, le=2100)
    genre: Optional[str] = Field(None, max_length=200)
    duration_min: Optional[int] = Field(None, gt=0)
    rating: Optional[int] = Field(None, ge=1, le=5)
    quote: Optional[str] = None
    status: str = Field("want", pattern="^(want|watching|finished|abandoned)$")


class MovieShowUpdate(BaseModel):
    title: Optional[str] = None
    original_title: Optional[str] = None
    director: Optional[str] = None
    country: Optional[str] = None
    year: Optional[int] = None
    genre: Optional[str] = None
    duration_min: Optional[int] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    quote: Optional[str] = None
    status: Optional[str] = None


class MovieShowOut(BaseModel):
    id: int
    entry_id: int
    title: str
    original_title: Optional[str] = None
    director: Optional[str] = None
    country: Optional[str] = None
    year: Optional[int] = None
    genre: Optional[str] = None
    duration_min: Optional[int] = None
    rating: Optional[int] = None
    quote: Optional[str] = None
    status: str
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
