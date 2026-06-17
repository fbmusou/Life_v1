"""
Goal and Habit models — personal growth tracking.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, ForeignKey, Boolean, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


GOAL_CATEGORIES = ["work", "health", "learning", "life", "finance", "creative"]


class Goal(Base):
    """A goal with progress tracking — links to Entry for description."""
    __tablename__ = "goal"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    title = Column(String(300), nullable=False)
    category = Column(String(20), nullable=False, default="life", index=True)
    # work | health | learning | life | finance | creative
    target_date = Column(Date, nullable=True)
    deadline = Column(Date, nullable=True)
    progress = Column(Integer, nullable=False, default=0)  # 0-100
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True, server_default="1")

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="goal", uselist=False)

    __table_args__ = (
        Index("idx_goal_category", "category"),
        Index("idx_goal_active", "is_active"),
    )

    def __repr__(self):
        return f"<Goal(title='{self.title}', progress={self.progress})>"


class Habit(Base):
    """A habit with streak tracking."""
    __tablename__ = "habit"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    name = Column(String(200), nullable=False)
    frequency = Column(String(20), nullable=False, default="daily", index=True)
    # daily | weekly | monthly
    streak_days = Column(Integer, nullable=False, default=0)
    longest_streak = Column(Integer, nullable=False, default=0)
    goal_date = Column(Date, nullable=True)
    color = Column(String(20), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    logs = relationship("HabitLog", back_populates="habit", cascade="all, delete-orphan")
    entry = relationship("Entry", back_populates="habit", uselist=False)

    __table_args__ = (
        Index("idx_habit_frequency", "frequency"),
    )

    def __repr__(self):
        return f"<Habit(name='{self.name}', streak={self.streak_days})>"


class HabitLog(Base):
    """Daily/weekly log entry for a habit."""
    __tablename__ = "habit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    habit_id = Column(Integer, ForeignKey("habit.id", ondelete="CASCADE"), nullable=False)

    date = Column(Date, nullable=False, index=True)
    completed = Column(Boolean, nullable=False, default=False)
    note = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    habit = relationship("Habit", back_populates="logs")

    __table_args__ = (
        Index("idx_habit_log_habit_date", "habit_id", "date"),
    )

    def __repr__(self):
        return f"<HabitLog(habit_id={self.habit_id}, date={self.date}, completed={self.completed})>"
