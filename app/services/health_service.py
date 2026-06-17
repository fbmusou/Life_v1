"""
Life Archive — Service functions for health records.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.health import HealthRecord, Checkup
from app.schemas.health import HealthRecordCreate, HealthRecordUpdate, CheckupCreate, CheckupUpdate


def create_health_record(db: Session, schema: HealthRecordCreate) -> HealthRecord:
    record = HealthRecord(**schema.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_health_record(db: Session, record_id: int) -> Optional[HealthRecord]:
    return db.query(HealthRecord).filter(HealthRecord.id == record_id).first()


def update_health_record(db: Session, record: HealthRecord, schema: HealthRecordUpdate) -> HealthRecord:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


def list_health_records(db: Session, limit: int = 90, offset: int = 0):
    return db.query(HealthRecord).order_by(
        HealthRecord.updated_at.desc()
    ).limit(limit).offset(offset).all()


def create_checkup(db: Session, schema: CheckupCreate) -> Checkup:
    checkup = Checkup(**schema.model_dump())
    db.add(checkup)
    db.commit()
    db.refresh(checkup)
    return checkup


def get_checkup(db: Session, checkup_id: int) -> Optional[Checkup]:
    return db.query(Checkup).filter(Checkup.id == checkup_id).first()


def update_checkup(db: Session, checkup: Checkup, schema: CheckupUpdate) -> Checkup:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(checkup, field, value)
    db.commit()
    db.refresh(checkup)
    return checkup


def list_checkups(db: Session, test_name: Optional[str] = None, limit: int = 50):
    q = db.query(Checkup)
    if test_name:
        q = q.filter(Checkup.test_name == test_name)
    return q.order_by(Checkup.date.desc()).limit(limit).all()
