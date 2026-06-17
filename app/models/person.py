"""
Person model — people in your life, with relationships and milestones.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Date, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


RELATION_TYPES = ["family", "friend", "lover", "colleague", "acquaintance", "mentor", "teacher"]


class Person(Base):
    """A person in your life — cross-referenced across entries."""
    __tablename__ = "person"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    name = Column(String(200), nullable=False, index=True)
    relation = Column(String(20), nullable=False, default="friend", index=True)
    # family | friend | lover | colleague | acquaintance | mentor | teacher
    first_meeting_date = Column(Date, nullable=True)
    last_contact = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    photo_path = Column(String(500), nullable=True)
    color = Column(String(20), nullable=True)  # for UI coloring

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    milestones = relationship("RelationshipMilestone", back_populates="person", cascade="all, delete-orphan")
    entry = relationship("Entry", back_populates="person", uselist=False)

    __table_args__ = (
        Index("idx_person_relation", "relation"),
    )

    def __repr__(self):
        return f"<Person(name='{self.name}', relation={self.relation})>"


class RelationshipMilestone(Base):
    """Key moments in a relationship."""
    __tablename__ = "relationship_milestone"

    id = Column(Integer, primary_key=True, autoincrement=True)
    person_id = Column(Integer, ForeignKey("person.id", ondelete="CASCADE"), nullable=False)

    type = Column(String(30), nullable=False)  # meet, conflict, breakup, make_up, anniversary, etc.
    date = Column(Date, nullable=False, index=True)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    person = relationship("Person", back_populates="milestones")

    __table_args__ = (
        Index("idx_rel_milestone_person", "person_id"),
    )

    def __repr__(self):
        return f"<RelationshipMilestone(person_id={self.person_id}, type={self.type})>"
