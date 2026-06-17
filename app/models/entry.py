"""
Life Archive — Entry model

The core entity. One Entry = one moment / journal / milestone.
Designed for:
  - jieba-preprocessed FTS5 full-text search  (content_fts column)
  - UTC-based absolute ordering               (timestamp_utc)
  - local calendar semantics preserved        (local_timestamp + timezone)
  - future vector / semantic search           (embedding BLOB)
"""

from datetime import datetime, timezone as dt_timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    LargeBinary,
    Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    """Return current UTC datetime (timezone-aware)."""
    return datetime.now(dt_timezone.utc)


class Entry(Base):
    __tablename__ = "entry"

    # ──────────────────────────────────────────────
    #  Primary key
    # ──────────────────────────────────────────────
    id = Column(Integer, primary_key=True, autoincrement=True)

    # ──────────────────────────────────────────────
    #  Text content
    # ──────────────────────────────────────────────
    title = Column(String(200), nullable=True, default=None)
    content = Column(Text, nullable=False, default="")
    # jieba-segmented copy for FTS5 indexing (set by service layer)
    content_fts = Column(Text, nullable=True)

    # ──────────────────────────────────────────────
    #  Time (absolute ordering + local semantics)
    # ──────────────────────────────────────────────
    timestamp_utc = Column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow,
        index=True,
        comment="Absolute UTC time — primary sorting key, never ambiguous",
    )
    local_timestamp = Column(
        DateTime(timezone=False),
        nullable=False,
        default=datetime.now,
        comment="Local wall-clock time as experienced (e.g. 2026-06-14 15:30)",
    )
    timezone = Column(
        String(40),
        nullable=False,
        default="Asia/Shanghai",
        comment="IANA timezone or UTC offset (e.g. 'America/New_York', '+08:00')",
    )

    # ──────────────────────────────────────────────
    #  Location
    # ──────────────────────────────────────────────
    location_name = Column(String(200), nullable=True, comment="Human-readable place name")
    latitude = Column(Float, nullable=True, comment="WGS84 latitude")
    longitude = Column(Float, nullable=True, comment="WGS84 longitude")

    # ──────────────────────────────────────────────
    #  Metadata / mood
    # ──────────────────────────────────────────────
    mood = Column(String(10), nullable=True, comment="Emoji or short mood label")
    weather = Column(String(50), nullable=True)
    entry_type = Column(
        String(20),
        nullable=False,
        default="note",
        comment=(
            "note|journal|milestone|dream|idea|travel|"
            "book|movie|music|concert|"
            "job|project|"
            "expense|income|"
            "health|checkup|"
            "trip|"
            "person|"
            "goal|habit|"
            "capsule|"
            "home_move|home_item|skill"
        ),
    )
    is_favorite = Column(Boolean, nullable=False, default=False, server_default="0")

    # ──────────────────────────────────────────────
    #  Computed / derived
    # ──────────────────────────────────────────────
    word_count = Column(
        Integer, nullable=False, default=0, comment="Word count (set by service layer)"
    )

    # ──────────────────────────────────────────────
    #  AI / vector embedding (future Ollama)
    # ──────────────────────────────────────────────
    embedding = Column(
        LargeBinary,
        nullable=True,
        comment="numpy float32 array serialised via .tobytes() — 768*4=3072 bytes for nomic-embed-text",
    )
    embedding_model = Column(
        String(100),
        nullable=True,
        comment="Model that produced this embedding (e.g. 'nomic-embed-text:v1.5')",
    )

    # ──────────────────────────────────────────────
    #  Audit
    # ──────────────────────────────────────────────
    created_at = Column(
        DateTime(timezone=True), nullable=False, default=utcnow, comment="Record creation time (UTC)"
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow,
        onupdate=utcnow,
        comment="Last modification time (UTC)",
    )
    checksum = Column(
        String(64),
        nullable=True,
        comment="SHA-256 of (title + content) for deduplication detection",
    )

    # ──────────────────────────────────────────────
    #  Relationships
    # ──────────────────────────────────────────────
    media = relationship(
        "Media",
        back_populates="entry",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    tags = relationship(
        "Tag",
        secondary="entry_tags",
        back_populates="entries",
        lazy="selectin",
    )

    # ──────────────────────────────────────────────
    #  Table-level indexes
    # ──────────────────────────────────────────────
    __table_args__ = (
        Index("idx_entry_timestamp_utc", timestamp_utc.desc()),
        Index("idx_entry_local_timestamp", local_timestamp.desc()),
        Index("idx_entry_type", entry_type),
        Index("idx_entry_favorite", is_favorite),
        Index("idx_entry_location", latitude, longitude),
        Index("idx_entry_checksum", checksum),
        Index("idx_entry_created_at", created_at.desc()),
    )

    def __repr__(self) -> str:
        return f"<Entry(id={self.id}, type={self.entry_type}, utc={self.timestamp_utc})>"