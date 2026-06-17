"""
Life Archive — Media service layer

Handles:
  - Physical file storage with UUID v4 renaming
  - YYYY/MM/DD directory structure
  - DB record creation
  - Background task dispatch (thumbnail + EXIF extraction)
"""

import os
import uuid
import shutil
from datetime import datetime, timezone as dt_timezone
from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session
from fastapi import UploadFile, BackgroundTasks

from app.config import settings
from app.models.entry import Entry
from app.models.media import Media


# ────────────────────────────────────────────────────────────
#  Helpers
# ────────────────────────────────────────────────────────────

def _build_storage_dir(entry: Entry) -> Path:
    """
    Build YYYY/MM/DD directory under storage root.

    Uses entry.local_timestamp for the date (calendar day as experienced).
    Falls back to entry.timestamp_utc.
    """
    dt = entry.local_timestamp or entry.timestamp_utc
    if dt.tzinfo:
        dt = dt.replace(tzinfo=None)  # strip tz for path construction
    return settings.STORAGE_ROOT / f"{dt.year:04d}" / f"{dt.month:02d}" / f"{dt.day:02d}"


def _media_type_from_mime(mime_type: str) -> str:
    """Map MIME type to broad media category."""
    if mime_type.startswith("image/"):
        return "image"
    elif mime_type.startswith("video/"):
        return "video"
    elif mime_type.startswith("audio/"):
        return "audio"
    return "document"


# ────────────────────────────────────────────────────────────
#  Core
# ────────────────────────────────────────────────────────────

def save_media(
    db: Session,
    entry: Entry,
    file: UploadFile,
    background_tasks: BackgroundTasks,
) -> Media:
    """
    Save an uploaded file to disk and create a Media DB record.

    Steps:
      1. Build YYYY/MM/DD/original/ directory
      2. Generate UUID v4 storage filename (preserving original extension)
      3. Write file to disk
      4. Create Media record (is_processed=False)
      5. Dispatch background task for thumbnail + EXIF
    """
    # Determine extension
    original_ext = Path(file.filename or "untitled").suffix.lower()
    if not original_ext:
        original_ext = ".bin"

    # Build storage path
    storage_dir = _build_storage_dir(entry) / "original"
    storage_dir.mkdir(parents=True, exist_ok=True)

    storage_filename = f"{uuid.uuid4()}{original_ext}"
    file_path = storage_dir / storage_filename

    # Write file to disk
    with open(file_path, "wb") as f:
        file.file.seek(0)
        shutil.copyfileobj(file.file, f)

    file_size = file_path.stat().st_size

    # Relative path from storage root
    relative_path = file_path.relative_to(settings.STORAGE_ROOT).as_posix()
    # e.g. "2026/06/14/original/a1b2c3d4-e5f6.jpg"

    # Optional: check MIME type
    mime_type = file.content_type or "application/octet-stream"

    # Create DB record
    media = Media(
        entry_id=entry.id,
        original_filename=file.filename or "untitled",
        storage_filename=storage_filename,
        storage_path=relative_path,
        media_type=_media_type_from_mime(mime_type),
        mime_type=mime_type,
        file_size=file_size,
        is_processed=False,
        created_at=datetime.now(dt_timezone.utc),
    )
    db.add(media)
    db.commit()
    db.refresh(media)

    # Dispatch background processing
    background_tasks.add_task(
        _process_media_placeholder,
        media_id=media.id,
        file_path=str(file_path),
    )

    return media


def get_media(db: Session, media_id: int) -> Optional[Media]:
    """Get a single media record."""
    return db.query(Media).filter(Media.id == media_id).first()


def delete_media(db: Session, media: Media) -> None:
    """Delete media record and its files from disk."""
    # Remove physical files
    full_path = settings.STORAGE_ROOT / media.storage_path
    if full_path.exists():
        full_path.unlink()
    if media.thumbnail_path:
        thumb_path = settings.STORAGE_ROOT / media.thumbnail_path
        if thumb_path.exists():
            thumb_path.unlink()

    db.delete(media)
    db.commit()


# ────────────────────────────────────────────────────────────
#  Background task placeholder
# ────────────────────────────────────────────────────────────

def _process_media_placeholder(media_id: int, file_path: str) -> None:
    """
    TODO: Implement actual media processing.

    This function runs in the background (via FastAPI BackgroundTasks).
    It should:
      1. Generate a thumbnail (Pillow for images, FFmpeg for video)
      2. Extract EXIF metadata (DateTimeOriginal, GPS, camera model)
      3. Update the Media record: is_processed=True, thumbnail_path, etc.

    Placeholder implementation: logs the task and sets is_processed=True.
    """
    import logging
    logger = logging.getLogger("life-archive.media")

    logger.info(f"[TODO] Processing media {media_id} at {file_path}")

    # In production, call actual processing functions here.
    # For now, mark as processed so the startup recovery loop doesn't
    # repeatedly re-queue it.
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        media = db.query(Media).filter(Media.id == media_id).first()
        if media:
            media.is_processed = True
            db.commit()
            logger.info(f"Media {media_id} marked as processed (placeholder)")
    except Exception as e:
        logger.error(f"Failed to mark media {media_id} as processed: {e}")
    finally:
        db.close()