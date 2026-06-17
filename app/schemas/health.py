"""
Life Archive — Pydantic schemas for health records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class HealthRecordCreate(BaseModel):
    entry_id: int
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    bmi: Optional[float] = Field(None, gt=0, le=100)
    blood_pressure_sys: Optional[int] = Field(None, ge=50, le=300)
    blood_pressure_dia: Optional[int] = Field(None, ge=30, le=200)
    heart_rate: Optional[int] = Field(None, ge=20, le=300)
    sleep_hours: Optional[float] = Field(None, ge=0, le=48)
    steps: Optional[int] = Field(None, ge=0, le=200000)
    calories: Optional[int] = Field(None, ge=0, le=20000)
    mood_score: Optional[int] = Field(None, ge=1, le=10)
    notes: Optional[str] = None


class HealthRecordUpdate(BaseModel):
    weight_kg: Optional[float] = None
    bmi: Optional[float] = None
    blood_pressure_sys: Optional[int] = None
    blood_pressure_dia: Optional[int] = None
    heart_rate: Optional[int] = None
    sleep_hours: Optional[float] = None
    steps: Optional[int] = None
    calories: Optional[int] = None
    mood_score: Optional[int] = None
    notes: Optional[str] = None


class HealthRecordOut(BaseModel):
    id: int
    entry_id: int
    weight_kg: Optional[float] = None
    bmi: Optional[float] = None
    blood_pressure_sys: Optional[int] = None
    blood_pressure_dia: Optional[int] = None
    heart_rate: Optional[int] = None
    sleep_hours: Optional[float] = None
    steps: Optional[int] = None
    calories: Optional[int] = None
    mood_score: Optional[int] = None
    notes: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class CheckupCreate(BaseModel):
    entry_id: int
    hospital: Optional[str] = Field(None, max_length=200)
    doctor: Optional[str] = Field(None, max_length=200)
    test_name: str = Field(..., min_length=1, max_length=200)
    result: Optional[str] = None
    date: date
    report_path: Optional[str] = Field(None, max_length=500)


class CheckupUpdate(BaseModel):
    hospital: Optional[str] = None
    doctor: Optional[str] = None
    test_name: Optional[str] = None
    result: Optional[str] = None
    date: Optional[date] = None
    report_path: Optional[str] = None


class CheckupOut(BaseModel):
    id: int
    entry_id: int
    hospital: Optional[str] = None
    doctor: Optional[str] = None
    test_name: str
    result: Optional[str] = None
    date: date
    report_path: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
