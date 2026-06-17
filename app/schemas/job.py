"""
Life Archive — Pydantic schemas for job/project records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    entry_id: int
    company: str = Field(..., min_length=1, max_length=200)
    title: Optional[str] = Field(None, max_length=200)
    department: Optional[str] = Field(None, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    salary_range: Optional[str] = Field(None, max_length=50)


class JobUpdate(BaseModel):
    company: Optional[str] = None
    title: Optional[str] = None
    department: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    salary_range: Optional[str] = None


class JobOut(BaseModel):
    id: int
    entry_id: int
    company: str
    title: Optional[str] = None
    department: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    salary_range: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class ProjectCreate(BaseModel):
    job_id: int
    name: str = Field(..., min_length=1, max_length=300)
    role: Optional[str] = Field(None, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    tech_stack: Optional[str] = Field(None, max_length=500)
    outcome: Optional[str] = Field(None, max_length=300)


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    outcome: Optional[str] = None


class ProjectOut(BaseModel):
    id: int
    job_id: int
    name: str
    role: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    outcome: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
