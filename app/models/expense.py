"""
Finance models — expense and income tracking.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class Expense(Base):
    """Expense/Income record — links to Entry for description."""
    __tablename__ = "expense"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    category = Column(String(100), nullable=False, index=True)  # food, transport, housing, etc.
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="CNY")
    date = Column(Date, nullable=False, index=True)
    description = Column(String(500), nullable=True)
    type = Column(String(10), nullable=False, default="expense", index=True)
    # expense | income
    receipt_path = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="expense", uselist=False)

    __table_args__ = (
        Index("idx_expense_date_category", "date", "category"),
        Index("idx_expense_type", "type"),
    )

    def __repr__(self):
        return f"<Expense(type={self.type}, amount={self.amount}, category={self.category})>"
