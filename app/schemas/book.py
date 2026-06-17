"""
Life Archive — Pydantic schemas for book reading records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    entry_id: int
    title: str = Field(..., min_length=1, max_length=300)
    author: Optional[str] = Field(None, max_length=200)
    translator: Optional[str] = Field(None, max_length=200)
    isbn: Optional[str] = Field(None, max_length=20)
    publisher: Optional[str] = Field(None, max_length=200)
    publish_date: Optional[date] = None
    pages_total: Optional[int] = Field(None, ge=1)
    pages_read: Optional[int] = Field(None, ge=0)
    rating: Optional[int] = Field(None, ge=1, le=5)
    quote: Optional[str] = None
    status: str = Field("want", pattern="^(want|reading|finished|abandoned)$")


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=300)
    author: Optional[str] = None
    translator: Optional[str] = None
    isbn: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[date] = None
    pages_total: Optional[int] = Field(None, ge=1)
    pages_read: Optional[int] = Field(None, ge=0)
    rating: Optional[int] = Field(None, ge=1, le=5)
    quote: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(want|reading|finished|abandoned)$")


class BookOut(BaseModel):
    id: int
    entry_id: int
    title: str
    author: Optional[str] = None
    translator: Optional[str] = None
    isbn: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[date] = None
    pages_total: Optional[int] = None
    pages_read: Optional[int] = None
    rating: Optional[int] = None
    quote: Optional[str] = None
    status: str
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
