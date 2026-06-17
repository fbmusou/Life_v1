"""
Life Archive — Pydantic schemas for trip records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class TripCreate(BaseModel):
    entry_id: int
    name: str = Field(..., min_length=1, max_length=300)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    destination: Optional[str] = Field(None, max_length=300)
    budget: Optional[float] = Field(None, ge=0)
    actual_cost: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None


class TripUpdate(BaseModel):
    name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    destination: Optional[str] = None
    budget: Optional[float] = None
    actual_cost: Optional[float] = None
    description: Optional[str] = None


class TripOut(BaseModel):
    id: int
    entry_id: int
    name: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    destination: Optional[str] = None
    budget: Optional[float] = None
    actual_cost: Optional[float] = None
    description: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class TripLocationCreate(BaseModel):
    trip_id: int
    name: str = Field(..., min_length=1, max_length=200)
    arrival_time: Optional[str] = None
    departure_time: Optional[str] = None
    notes: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None


class TripLocationOut(BaseModel):
    id: int
    trip_id: int
    name: str
    arrival_time: Optional[str] = None
    departure_time: Optional[str] = None
    notes: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
