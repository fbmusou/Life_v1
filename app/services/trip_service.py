"""
Life Archive — Service functions for trip records.
"""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.trip import Trip, TripLocation
from app.schemas.trip import TripCreate, TripUpdate, TripLocationCreate


def create_trip(db: Session, schema: TripCreate) -> Trip:
    trip = Trip(**schema.model_dump())
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


def get_trip(db: Session, trip_id: int) -> Optional[Trip]:
    return db.query(Trip).filter(Trip.id == trip_id).first()


def update_trip(db: Session, trip: Trip, schema: TripUpdate) -> Trip:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(trip, field, value)
    db.commit()
    db.refresh(trip)
    return trip


def list_trips(db: Session, limit: int = 50, offset: int = 0):
    return db.query(Trip).order_by(
        Trip.updated_at.desc()
    ).limit(limit).offset(offset).all()


def create_trip_location(db: Session, trip_id: int, schema: TripLocationCreate) -> TripLocation:
    loc = TripLocation(**schema.model_dump(trip_id=trip_id))
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc
