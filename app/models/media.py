"""
Life Archive — Media model

One Media = one file attached to an Entry (image, video, audio, document).

Key design decisions:
  - storage_filename: UUID v4 — physical filename on disk, immune to collisions
  - original_filename: user's original filename — stored in DB only
  - storage_path: YYYY/MM/DD/original/{uuid} — human-browsable without DB
  - is_processed: False on insert → BackgroundTask processes thumbnail + EXIF
  - checksum: SHA-256 for deduplication
"""

from datetime import datetime, timezone as dt_timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Media(Base):
    __tablename__ = "media"

    # ──────────────────────────────────────────────
    #  Primary key & foreign key
    # ──────────────────────────────────────────────
    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(
        Integer,
        ForeignKey("entry.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ──────────────────────────────────────────────
    #  Filename & storage
    # ──────────────────────────────────────────────
    original_filename = Column(
        String(255),
        nullable=False,
        comment="User's original filename (e.g. 'IMG_4201.jpg')",
    )
    storage_filename = Column(
        String(255),
        nullable=False,
        comment="UUID v4 filename on disk (e.g. 'a1b2c3d4-e5f6.jpg')",
    )
    storage_path = Column(
        String(512),
        nullable=False,
        comment="Relative path: YYYY/MM/DD/original/{uuid}",
    )
    thumbnail_path = Column(
        String(512),
        nullable=True,
        comment="Relative path to thumbnail (null until processed)",
    )

    # ──────────────────────────────────────────────
    #  Media type & metadata
    # ──────────────────────────────────────────────
    media_type = Column(
        String(20),
        nullable=False,
        comment="image | video | audio | document",
    )
    mime_type = Column(
        String(100),
        nullable=True,
        comment="e.g. 'image/jpeg', 'video/mp4'",
    )
    file_size = Column(
        Integer,
        nullable=False,
        default=0,
        comment="File size in bytes",
    )

    # Image / video dimensions
    width = Column(Integer, nullable=True, comment="Pixel width")
    height = Column(Integer, nullable=True, comment="Pixel height")
    duration = Column(
        Float,
        nullable=True,
        comment="Duration in seconds (video/audio only)",
    )

    # ──────────────────────────────────────────────
    #  EXIF / embedded metadata
    # ──────────────────────────────────────────────
    exif_data = Column(
        JSON,
        nullable=True,
        comment="Raw EXIF dump (JSON-serialised dict)",
    )
    taken_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Original capture time from EXIF DateTimeOriginal (UTC)",
    )
    gps_latitude = Column(
        Float,
        nullable=True,
        comment="GPS latitude from EXIF (WGS84)",
    )
    gps_longitude = Column(
        Float,
        nullable=True,
        comment="GPS longitude from EXIF (WGS84)",
    )
    camera_model = Column(
        String(100),
        nullable=True,
        comment="Camera model string from EXIF",
    )

    # ──────────────────────────────────────────────
    #  Processing state (background task)
    # ──────────────────────────────────────────────
    is_processed = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
        index=True,
        comment="False = needs thumbnail + EXIF extraction",
    )
    processing_error = Column(
        String(500),
        nullable=True,
        comment="Error message if processing failed (null = success or pending)",
    )

    # ──────────────────────────────────────────────
    #  Audit
    # ──────────────────────────────────────────────
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(dt_timezone.utc),
    )
    checksum = Column(
        String(64),
        nullable=True,
        comment="SHA-256 of file content for deduplication",
    )

    # ──────────────────────────────────────────────
    #  Relationship
    # ──────────────────────────────────────────────
    entry = relationship("Entry", back_populates="media")

    # ──────────────────────────────────────────────
    #  Table-level indexes
    # ──────────────────────────────────────────────
    __table_args__ = (
        Index("idx_media_checksum", checksum),
        Index("idx_media_is_processed", is_processed),
        Index("idx_media_media_type", media_type),
        Index("idx_media_gps", gps_latitude, gps_longitude),
    )

    def __repr__(self) -> str:
        return f"<Media(id={self.id}, type={self.media_type}, file='{self.original_filename}')>"