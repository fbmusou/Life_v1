"""
Time Capsule model — letters to your future self.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Date, ForeignKey, Boolean, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class TimeCapsule(Base):
    """A message to your future self — opens on a specific date."""
    __tablename__ = "time_capsule"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    title = Column(String(300), nullable=False)
    content = Column(Text, nullable=False)
    open_date = Column(Date, nullable=False, index=True)  # when it can be opened
    label = Column(String(100), nullable=True)  # e.g. "2030 New Year", "Birthday"
    is_opened = Column(Boolean, nullable=False, default=False, server_default="0")

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="capsule", uselist=False)

    __table_args__ = (
        Index("idx_capsule_opened", "is_opened"),
    )

    def __repr__(self):
        return f"<TimeCapsule(title='{self.title}', open_date={self.open_date}, opened={self.is_opened})>"
