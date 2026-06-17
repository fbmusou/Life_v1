"""
Job & Project models — career trajectory tracking.
"""
from datetime import datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Date, Float, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class Job(Base):
    """Employment record — links to Entry for description."""
    __tablename__ = "job"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    company = Column(String(200), nullable=False)
    title = Column(String(200), nullable=True)
    department = Column(String(200), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    salary_range = Column(String(50), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    projects = relationship("Project", back_populates="job", cascade="all, delete-orphan")
    entry = relationship("Entry", back_populates="job", uselist=False)

    __table_args__ = (
        Index("idx_job_company", "company"),
        Index("idx_job_start_date", "start_date"),
    )

    def __repr__(self):
        return f"<Job(company='{self.company}', title='{self.title}')>"


class Project(Base):
    """Project within a job."""
    __tablename__ = "project"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("job.id", ondelete="CASCADE"), nullable=False)

    name = Column(String(300), nullable=False)
    role = Column(String(200), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    tech_stack = Column(String(500), nullable=True)  # comma-separated
    outcome = Column(String(300), nullable=True)  # "delivered", "launched", etc.

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    job = relationship("Job", back_populates="projects")

    __table_args__ = (
        Index("idx_project_job", "job_id"),
        Index("idx_project_start_date", "start_date"),
    )

    def __repr__(self):
        return f"<Project(name='{self.name}')>"
