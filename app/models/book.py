"""
Book reading model — links to Entry for title/content/media.

Usage: entry_type='book', with a Book record providing structured data.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, Date, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class Book(Base):
    __tablename__ = "book"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    # Book metadata
    title = Column(String(300), nullable=False)
    author = Column(String(200), nullable=True)
    translator = Column(String(200), nullable=True)
    isbn = Column(String(20), nullable=True)
    publisher = Column(String(200), nullable=True)
    publish_date = Column(Date, nullable=True)
    pages_total = Column(Integer, nullable=True)
    pages_read = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5 stars
    quote = Column(Text, nullable=True)  # favorite quote
    status = Column(String(20), nullable=False, default="want", index=True)
    # want | reading | finished | abandoned

    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    # Relationships
    entry = relationship("Entry", back_populates="book", uselist=False)

    __table_args__ = (
        Index("idx_book_status", "status"),
        Index("idx_book_rating", "rating"),
    )

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', status={self.status})>"
