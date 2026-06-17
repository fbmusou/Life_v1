"""
Life Archive — Entry service layer

Core business logic for Entry CRUD.
Handles:
  - jieba segmentation → content_fts
  - word count
  - SHA-256 checksum
  - Tag auto-creation & association
"""

import hashlib
from datetime import datetime, timezone as dt_timezone
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.entry import Entry
from app.models.tag import Tag, entry_tags
from app.models.media import Media
from app.schemas.entry import EntryCreate, EntryUpdate
from app.utils import segment_for_fts, count_words


# ────────────────────────────────────────────────────────────
#  Helpers
# ────────────────────────────────────────────────────────────

def _compute_checksum(title: Optional[str], content: str) -> str:
    """SHA-256 of (title + content) for deduplication."""
    raw = (title or "") + content
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _ensure_tags(db: Session, tag_names: list[str]) -> list[Tag]:
    """Find or create tags by name.  Returns list of Tag ORM objects."""
    tags: list[Tag] = []
    for name in tag_names:
        name = name.strip()
        if not name:
            continue
        tag = db.query(Tag).filter(Tag.name == name).first()
        if not tag:
            import re
            slug = re.sub(r"[^\w\u4e00-\u9fff]+", "-", name, flags=re.UNICODE).strip("-").lower() or "untagged"
            tag = Tag(name=name, slug=slug)
            db.add(tag)
            db.flush()  # get ID
        tags.append(tag)
    return tags


# ────────────────────────────────────────────────────────────
#  CRUD
# ────────────────────────────────────────────────────────────

def create_entry(db: Session, data: EntryCreate) -> Entry:
    """Create a new entry with jieba-processed content_fts."""
    now_utc = datetime.now(dt_timezone.utc)
    local_ts = data.local_timestamp or datetime.now()

    # jieba segmentation
    content_fts = segment_for_fts(data.content)

    entry = Entry(
        title=data.title,
        content=data.content,
        content_fts=content_fts,
        timestamp_utc=now_utc,
        local_timestamp=local_ts,
        timezone=data.timezone,
        location_name=data.location_name,
        latitude=data.latitude,
        longitude=data.longitude,
        mood=data.mood,
        weather=data.weather,
        entry_type=data.entry_type,
        word_count=count_words(data.content),
        checksum=_compute_checksum(data.title, data.content),
        created_at=now_utc,
        updated_at=now_utc,
    )

    # Handle tags
    if data.tags:
        entry.tags = _ensure_tags(db, data.tags)

    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def update_entry(db: Session, entry: Entry, data: EntryUpdate) -> Entry:
    """Update an existing entry.  Only sets fields that are explicitly provided."""
    changed = False

    if data.title is not None:
        entry.title = data.title
        changed = True
    if data.content is not None:
        entry.content = data.content
        entry.content_fts = segment_for_fts(data.content)
        entry.word_count = count_words(data.content)
        changed = True
    if data.local_timestamp is not None:
        entry.local_timestamp = data.local_timestamp
    if data.timezone is not None:
        entry.timezone = data.timezone
    if data.location_name is not None:
        entry.location_name = data.location_name
    if data.latitude is not None:
        entry.latitude = data.latitude
    if data.longitude is not None:
        entry.longitude = data.longitude
    if data.mood is not None:
        entry.mood = data.mood
    if data.weather is not None:
        entry.weather = data.weather
    if data.entry_type is not None:
        entry.entry_type = data.entry_type
    if data.is_favorite is not None:
        entry.is_favorite = data.is_favorite

    if data.tags is not None:
        entry.tags = _ensure_tags(db, data.tags)
        changed = True

    if changed:
        entry.checksum = _compute_checksum(entry.title, entry.content)
        entry.updated_at = datetime.now(dt_timezone.utc)

    db.commit()
    db.refresh(entry)
    return entry


def delete_entry(db: Session, entry: Entry) -> None:
    """Delete an entry.  Cascade handles media + FTS5."""
    db.delete(entry)
    db.commit()


def get_entry(db: Session, entry_id: int) -> Optional[Entry]:
    """Get a single entry by ID."""
    return db.query(Entry).filter(Entry.id == entry_id).first()


def list_entries(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    entry_type: Optional[str] = None,
    year: Optional[int] = None,
) -> tuple[list[Entry], int, bool]:
    """
    Paginated entries, ordered by timestamp_utc DESC.

    Optional filters: entry_type, year.
    Returns (entries, total_count, has_more).
    """
    from sqlalchemy import extract
    q = db.query(Entry)
    if entry_type:
        q = q.filter(Entry.entry_type == entry_type)
    if year:
        q = q.filter(extract("year", Entry.local_timestamp) == year)

    total = q.count()
    entries = (
        q.order_by(desc(Entry.timestamp_utc))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    has_more = (page * page_size) < total
    return entries, total, has_more


# Backward-compatible alias
get_timeline = list_entries


def toggle_favorite(db: Session, entry: Entry) -> Entry:
    """Toggle the is_favorite flag."""
    entry.is_favorite = not entry.is_favorite
    entry.updated_at = datetime.now(dt_timezone.utc)
    db.commit()
    db.refresh(entry)
    return entry


def quick_capture(db: Session, text: str, **kwargs) -> Entry:
    """Create a minimal note entry (used by QuickCapture API)."""
    data = EntryCreate(
        content=text,
        entry_type="note",
        location_name=kwargs.get("location_name"),
        latitude=kwargs.get("latitude"),
        longitude=kwargs.get("longitude"),
        mood=kwargs.get("mood"),
        tags=kwargs.get("tags", []),
    )
    return create_entry(db, data)