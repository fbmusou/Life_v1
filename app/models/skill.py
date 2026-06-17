"""
Skill model — skills acquired over time.
"""
from datetime import datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


SKILL_CATEGORIES = ["technical", "creative", "physical", "social", "language", "other"]


class Skill(Base):
    """A skill — links to Entry for description/proof."""
    __tablename__ = "skill"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    name = Column(String(200), nullable=False, index=True)
    level = Column(Integer, nullable=False, default=1)  # 1-10
    category = Column(String(20), nullable=False, default="other", index=True)
    learned_date = Column(DateTime, nullable=True)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="skill", uselist=False)

    __table_args__ = (
        Index("idx_skill_category", "category"),
    )

    def __repr__(self):
        return f"<Skill(name='{self.name}', level={self.level})>"
