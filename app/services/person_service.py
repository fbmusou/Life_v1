"""
Life Archive — Service functions for person/relationship records.
"""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.person import Person, RelationshipMilestone
from app.schemas.person import PersonCreate, PersonUpdate, RelationshipMilestoneCreate


def create_person(db: Session, schema: PersonCreate) -> Person:
    person = Person(**schema.model_dump())
    db.add(person)
    db.commit()
    db.refresh(person)
    return person


def get_person(db: Session, person_id: int) -> Optional[Person]:
    return db.query(Person).filter(Person.id == person_id).first()


def update_person(db: Session, person: Person, schema: PersonUpdate) -> Person:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(person, field, value)
    db.commit()
    db.refresh(person)
    return person


def list_people(db: Session, relation: Optional[str] = None, limit: int = 100):
    q = db.query(Person)
    if relation:
        q = q.filter(Person.relation == relation)
    return q.order_by(Person.name).limit(limit).all()


def create_milestone(db: Session, schema: RelationshipMilestoneCreate) -> RelationshipMilestone:
    ms = RelationshipMilestone(**schema.model_dump())
    db.add(ms)
    db.commit()
    db.refresh(ms)
    return ms


def get_milestones(db: Session, person_id: int, limit: int = 50):
    return db.query(RelationshipMilestone).filter(
        RelationshipMilestone.person_id == person_id
    ).order_by(
        RelationshipMilestone.date.desc()
    ).limit(limit).all()
