"""
Life Archive — Pydantic V2 schemas for Tag
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class TagCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    color: Optional[str] = Field(None, max_length=7, pattern=r"^#[0-9a-fA-F]{6}$")
    description: Optional[str] = Field(None, max_length=200)

class TagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    color: Optional[str]
    description: Optional[str]
    entry_count: Optional[int] = None