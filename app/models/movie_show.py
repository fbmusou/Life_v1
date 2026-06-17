"""
Movie & TV show model — links to Entry for review/content/media.

Usage: entry_type='movie', with a MovieShow record providing structured data.
"""
from datetime import datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class MovieShow(Base):
    __tablename__ = "movie_show"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    # Metadata
    title = Column(String(300), nullable=False)
    original_title = Column(String(300), nullable=True)
    director = Column(String(200), nullable=True)
    country = Column(String(100), nullable=True)
    year = Column(Integer, nullable=True)
    genre = Column(String(200), nullable=True)  # comma-separated
    duration_min = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5 stars
    quote = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="want", index=True)
    # want | watching | finished | abandoned

    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    # Relationships
    entry = relationship("Entry", back_populates="movie_show", uselist=False)

    __table_args__ = (
        Index("idx_movie_show_status", "status"),
        Index("idx_movie_show_rating", "rating"),
    )

    def __repr__(self):
        return f"<MovieShow(id={self.id}, title='{self.title}')>"
