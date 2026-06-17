"""
Home models — moves and household items.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class HomeMove(Base):
    """Move in/out record — links to Entry for description/photos."""
    __tablename__ = "home_move"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    address = Column(String(500), nullable=False)
    move_type = Column(String(10), nullable=False, default="move_in", index=True)
    # move_in | move_out
    date = Column(Date, nullable=False, index=True)
    rent_mortgage = Column(Float, nullable=True)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="home_move", uselist=False)

    __table_args__ = (
        Index("idx_home_move_type", "move_type"),
    )

    def __repr__(self):
        return f"<HomeMove(address='{self.address}', type={self.move_type})>"


class HomeItem(Base):
    """Household item — furniture, electronics, etc."""
    __tablename__ = "home_item"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    name = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False, default="other", index=True)
    # furniture | electronic | clothing | book | kitchen | other
    purchase_date = Column(Date, nullable=True)
    price = Column(Float, nullable=True)
    warranty_end = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    photo_path = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="home_item", uselist=False)

    __table_args__ = (
        Index("idx_home_item_category", "category"),
    )

    def __repr__(self):
        return f"<HomeItem(name='{self.name}', category={self.category})>"
