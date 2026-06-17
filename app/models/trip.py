"""
Trip model — travel journey with locations.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class Trip(Base):
    """Travel journey — links to Entry for description/photos."""
    __tablename__ = "trip"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    name = Column(String(300), nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    destination = Column(String(300), nullable=True)
    budget = Column(Float, nullable=True)
    actual_cost = Column(Float, nullable=True)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    locations = relationship("TripLocation", back_populates="trip", cascade="all, delete-orphan")
    entry = relationship("Entry", back_populates="trip", uselist=False)

    __table_args__ = (
        Index("idx_trip_destination", "destination"),
        Index("idx_trip_start_date", "start_date"),
    )

    def __repr__(self):
        return f"<Trip(name='{self.name}', destination='{self.destination}')>"


class TripLocation(Base):
    """A stop within a trip."""
    __tablename__ = "trip_location"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(Integer, ForeignKey("trip.id", ondelete="CASCADE"), nullable=False)

    name = Column(String(200), nullable=False)
    arrival_time = Column(DateTime, nullable=True)
    departure_time = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    trip = relationship("Trip", back_populates="locations")

    __table_args__ = (
        Index("idx_trip_loc_trip", "trip_id"),
    )

    def __repr__(self):
        return f"<TripLocation(trip_id={self.trip_id}, name='{self.name}')>"
