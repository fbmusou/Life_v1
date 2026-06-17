"""
Health models — health records and medical checkups.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class HealthRecord(Base):
    """Daily/weekly health metrics — links to Entry for notes."""
    __tablename__ = "health_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    # Metrics
    weight_kg = Column(Float, nullable=True)
    bmi = Column(Float, nullable=True)
    blood_pressure_sys = Column(Integer, nullable=True)  # systolic
    blood_pressure_dia = Column(Integer, nullable=True)  # diastolic
    heart_rate = Column(Integer, nullable=True)
    sleep_hours = Column(Float, nullable=True)
    steps = Column(Integer, nullable=True)
    calories = Column(Integer, nullable=True)
    mood_score = Column(Integer, nullable=True)  # 1-10
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="health_record", uselist=False)

    __table_args__ = (
        Index("idx_health_weight", "weight_kg"),
        Index("idx_health_sleep", "sleep_hours"),
        Index("idx_health_steps", "steps"),
    )

    def __repr__(self):
        return f"<HealthRecord(weight={self.weight_kg}, sleep={self.sleep_hours})>"


class Checkup(Base):
    """Medical checkup record — links to Entry for report upload."""
    __tablename__ = "checkup"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    hospital = Column(String(200), nullable=True)
    doctor = Column(String(200), nullable=True)
    test_name = Column(String(200), nullable=False)
    result = Column(Text, nullable=True)
    date = Column(Date, nullable=False, index=True)
    report_path = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="checkup", uselist=False)

    __table_args__ = (
        Index("idx_checkup_test", "test_name"),
    )

    def __repr__(self):
        return f"<Checkup(test_name='{self.test_name}', date={self.date})>"
