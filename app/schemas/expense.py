"""
Life Archive — Pydantic schemas for expense records.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class ExpenseCreate(BaseModel):
    entry_id: int
    category: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    currency: str = Field("CNY", max_length=10)
    date: date
    description: Optional[str] = Field(None, max_length=500)
    type: str = Field("expense", pattern="^(expense|income)$")
    receipt_path: Optional[str] = Field(None, max_length=500)


class ExpenseUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[float] = Field(None, gt=0)
    currency: Optional[str] = None
    date: Optional[date] = None
    description: Optional[str] = None
    type: Optional[str] = None
    receipt_path: Optional[str] = None


class ExpenseOut(BaseModel):
    id: int
    entry_id: int
    category: str
    amount: float
    currency: str
    date: date
    description: Optional[str] = None
    type: str
    receipt_path: Optional[str] = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
