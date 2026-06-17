"""
Life Archive — Pydantic schemas for capsule/home/skill records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class TimeCapsuleCreate(BaseModel):
    entry_id: int
    title: str = Field(..., min_length=1, max_length=300)
    content: str = Field(..., min_length=1)
    open_date: date
    label: Optional[str] = Field(None, max_length=100)


class TimeCapsuleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    open_date: Optional[date] = None
    label: Optional[str] = None
    is_opened: Optional[bool] = None


class TimeCapsuleOut(BaseModel):
    id: int
    entry_id: int
    title: str
    content: str
    open_date: date
    label: Optional[str] = None
    is_opened: bool
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class HomeMoveCreate(BaseModel):
    entry_id: int
    address: str = Field(..., min_length=1, max_length=500)
    move_type: str = Field("move_in", pattern="^(move_in|move_out)$")
    date: date
    rent_mortgage: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None


class HomeMoveUpdate(BaseModel):
    address: Optional[str] = None
    move_type: Optional[str] = None
    date: Optional[date] = None
    rent_mortgage: Optional[float] = None
    description: Optional[str] = None


class HomeMoveOut(BaseModel):
    id: int
    entry_id: int
    address: str
    move_type: str
    date: date
    rent_mortgage: Optional[float] = None
    description: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class HomeItemCreate(BaseModel):
    entry_id: int
    name: str = Field(..., min_length=1, max_length=200)
    category: str = Field("other", pattern="^(furniture|electronic|clothing|book|kitchen|other)$")
    purchase_date: Optional[date] = None
    price: Optional[float] = Field(None, ge=0)
    warranty_end: Optional[date] = None
    description: Optional[str] = None
    photo_path: Optional[str] = Field(None, max_length=500)


class HomeItemUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    purchase_date: Optional[date] = None
    price: Optional[float] = None
    warranty_end: Optional[date] = None
    description: Optional[str] = None
    photo_path: Optional[str] = None


class HomeItemOut(BaseModel):
    id: int
    entry_id: int
    name: str
    category: str
    purchase_date: Optional[date] = None
    price: Optional[float] = None
    warranty_end: Optional[date] = None
    description: Optional[str] = None
    photo_path: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class SkillCreate(BaseModel):
    entry_id: int
    name: str = Field(..., min_length=1, max_length=200)
    level: int = Field(1, ge=1, le=10)
    category: str = Field("other", pattern="^(technical|creative|physical|social|language|other)$")
    learned_date: Optional[str] = None
    description: Optional[str] = None


class SkillUpdate(BaseModel):
    name: Optional[str] = None
    level: Optional[int] = Field(None, ge=1, le=10)
    category: Optional[str] = None
    learned_date: Optional[str] = None
    description: Optional[str] = None


class SkillOut(BaseModel):
    id: int
    entry_id: int
    name: str
    level: int
    category: str
    learned_date: Optional[str] = None
    description: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
