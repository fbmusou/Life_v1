"""
Life Archive — Pydantic schemas for goal/habit records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class GoalCreate(BaseModel):
    entry_id: int
    title: str = Field(..., min_length=1, max_length=300)
    category: str = Field("life", pattern="^(work|health|learning|life|finance|creative)$")
    target_date: Optional[date] = None
    deadline: Optional[date] = None
    progress: int = Field(0, ge=0, le=100)
    description: Optional[str] = None
    is_active: bool = True


class GoalUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    target_date: Optional[date] = None
    deadline: Optional[date] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    description: Optional[str] = None
    is_active: Optional[bool] = None


class GoalOut(BaseModel):
    id: int
    entry_id: int
    title: str
    category: str
    target_date: Optional[date] = None
    deadline: Optional[date] = None
    progress: int
    description: Optional[str] = None
    is_active: bool
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class HabitCreate(BaseModel):
    entry_id: int
    name: str = Field(..., min_length=1, max_length=200)
    frequency: str = Field("daily", pattern="^(daily|weekly|monthly)$")
    streak_days: int = Field(0, ge=0)
    longest_streak: int = Field(0, ge=0)
    goal_date: Optional[date] = None
    color: Optional[str] = Field(None, max_length=20)


class HabitUpdate(BaseModel):
    name: Optional[str] = None
    frequency: Optional[str] = None
    streak_days: Optional[int] = None
    longest_streak: Optional[int] = None
    goal_date: Optional[date] = None
    color: Optional[str] = None


class HabitOut(BaseModel):
    id: int
    entry_id: int
    name: str
    frequency: str
    streak_days: int
    longest_streak: int
    goal_date: Optional[date] = None
    color: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class HabitLogCreate(BaseModel):
    habit_id: int
    date: date
    completed: bool = False
    note: Optional[str] = Field(None, max_length=500)


class HabitLogOut(BaseModel):
    id: int
    habit_id: int
    date: date
    completed: bool
    note: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
