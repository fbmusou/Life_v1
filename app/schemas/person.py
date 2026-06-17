"""
Life Archive — Pydantic schemas for person/relationship records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class PersonCreate(BaseModel):
    entry_id: int
    name: str = Field(..., min_length=1, max_length=200)
    relation: str = Field("friend", pattern="^(family|friend|lover|colleague|acquaintance|mentor|teacher)$")
    first_meeting_date: Optional[date] = None
    last_contact: Optional[date] = None
    description: Optional[str] = None
    photo_path: Optional[str] = Field(None, max_length=500)
    color: Optional[str] = Field(None, max_length=20)


class PersonUpdate(BaseModel):
    name: Optional[str] = None
    relation: Optional[str] = None
    first_meeting_date: Optional[date] = None
    last_contact: Optional[date] = None
    description: Optional[str] = None
    photo_path: Optional[str] = None
    color: Optional[str] = None


class PersonOut(BaseModel):
    id: int
    entry_id: int
    name: str
    relation: str
    first_meeting_date: Optional[date] = None
    last_contact: Optional[date] = None
    description: Optional[str] = None
    photo_path: Optional[str] = None
    color: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class RelationshipMilestoneCreate(BaseModel):
    person_id: int
    type: str = Field(..., min_length=1, max_length=30)
    date: date
    description: Optional[str] = None


class RelationshipMilestoneOut(BaseModel):
    id: int
    person_id: int
    type: str
    date: date
    description: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
