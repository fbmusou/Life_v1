"""
Life Archive — Models package

All SQLAlchemy models are imported here so they register with Base.metadata
before database initialization.

Entry relationships are populated lazily to avoid circular import issues.
"""

from app.models.entry import Entry
from app.models.tag import Tag, entry_tags
from app.models.media import Media
from app.models.fts import create_fts5_tables

# New dimension models
from app.models.book import Book
from app.models.movie_show import MovieShow
from app.models.music import MusicAlbum, MusicTrack, MusicConcert
from app.models.job import Job, Project
from app.models.expense import Expense
from app.models.health import HealthRecord, Checkup
from app.models.trip import Trip, TripLocation
from app.models.person import Person, RelationshipMilestone
from app.models.goal import Goal, Habit, HabitLog
from app.models.capsule import TimeCapsule
from app.models.home import HomeMove, HomeItem
from app.models.skill import Skill

# Now populate Entry relationships (lazy to avoid circular imports)
Entry.book = None  # placeholder
Entry.movie_show = None
Entry.music_track = None
Entry.concert = None
Entry.job = None
Entry.expense = None
Entry.health_record = None
Entry.checkup = None
Entry.trip = None
Entry.person = None
Entry.goal = None
Entry.habit = None
Entry.capsule = None
Entry.home_move = None
Entry.home_item = None
Entry.skill = None


def _setup_entry_relationships():
    """Wire up Entry relationships after all models are loaded."""
    from sqlalchemy.orm import relationship

    Entry.book = relationship(
        "Book", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.movie_show = relationship(
        "MovieShow", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.music_track = relationship(
        "MusicTrack", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.concert = relationship(
        "MusicConcert", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.job = relationship(
        "Job", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.expense = relationship(
        "Expense", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.health_record = relationship(
        "HealthRecord", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.checkup = relationship(
        "Checkup", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.trip = relationship(
        "Trip", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.person = relationship(
        "Person", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.goal = relationship(
        "Goal", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.habit = relationship(
        "Habit", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.capsule = relationship(
        "TimeCapsule", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.home_move = relationship(
        "HomeMove", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.home_item = relationship(
        "HomeItem", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )
    Entry.skill = relationship(
        "Skill", back_populates="entry", uselist=False,
        cascade="all, delete-orphan", lazy="selectin",
    )


_setup_entry_relationships()


__all__ = [
    # Core
    "Entry", "Tag", "entry_tags", "Media",
    # Dimensions
    "Book", "MovieShow",
    "MusicAlbum", "MusicTrack", "MusicConcert",
    "Job", "Project",
    "Expense",
    "HealthRecord", "Checkup",
    "Trip", "TripLocation",
    "Person", "RelationshipMilestone",
    "Goal", "Habit", "HabitLog",
    "TimeCapsule",
    "HomeMove", "HomeItem",
    "Skill",
]
from app.models.entry_vector import EntryVector