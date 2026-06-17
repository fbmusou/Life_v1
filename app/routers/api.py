"""
Life Archive — RESTful API Router (mobile / external-device endpoints).

All endpoints require ``X-API-Key`` header authentication.
Returns JSON — never HTML.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.tag import Tag
from app.schemas.api import (
    APIStatsResponse,
    QuickCapture,
    QuickCaptureResponse,
)
from app.schemas.entry import EntryOut
from app.services import (
    create_entry,
    get_entry,
    list_entries,
    search_entries,
)

router = APIRouter(prefix="/api/v1")


# ────────────────────────────────────────────────────────────────
#  Auth dependency
# ────────────────────────────────────────────────────────────────

def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> str:
    """Validate the X-API-Key header against the configured API key."""
    if not settings.API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Server not configured — no API_KEY set. Check .env or auto-generated key at startup.",
        )
    # Constant-time comparison to prevent timing attacks
    import hmac
    if not hmac.compare_digest(x_api_key, settings.API_KEY):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


# ────────────────────────────────────────────────────────────────
#  Tag resolution helper
# ────────────────────────────────────────────────────────────────

def _resolve_tag_ids(db: Session, tag_names: list[str]) -> list[int]:
    """Resolve tag names to IDs, creating new tags as needed."""
    if not tag_names:
        return []
    ids: list[int] = []
    for name in tag_names:
        name = name.strip()
        if not name:
            continue
        tag = db.query(Tag).filter(Tag.name == name).first()
        if not tag:
            tag = Tag(name=name, slug=name.lower().replace(" ", "-"))
            db.add(tag)
            db.flush()
        ids.append(tag.id)
    return ids


# ────────────────────────────────────────────────────────────────
#  Endpoints
# ────────────────────────────────────────────────────────────────

@router.post("/quick-capture", response_model=QuickCaptureResponse, status_code=201)
def quick_capture(
    payload: QuickCapture,
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db),
) -> QuickCaptureResponse:
    """
    Ultra-minimal entry creation — designed for iOS Shortcuts.

    Only ``text`` is required. Everything else is auto-filled:
    - ``entry_type`` → ``"note"``
    - ``local_timestamp`` → now
    - ``timezone`` → ``"Asia/Shanghai"``
    - ``word_count`` → auto-computed
    - ``content_fts`` → jieba-segmented for FTS5

    Example iOS Shortcut workflow:
      1. "Ask for Input" → capture text
      2. "Get Current Location" → latitude, longitude
      3. "Get Contents of URL" → POST to this endpoint
    """
    data: dict = {
        "content": payload.text,
        "location_name": payload.location_name,
        "latitude": payload.latitude,
        "longitude": payload.longitude,
        "mood": payload.mood,
        "entry_type": "note",
        "tags": payload.tags,
    }
    from app.schemas.entry import EntryCreate
    entry = create_entry(db, EntryCreate(**data))
    return QuickCaptureResponse(id=entry.id, message="已记录 ✓")


@router.get("/entries", response_model=list[EntryOut])
def api_list_entries(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    entry_type: str | None = Query(None),
    year: int | None = Query(None),
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db),
) -> list[EntryOut]:
    """List entries with optional filters. Returns JSON."""
    entries, _ = list_entries(
        db, page=page, page_size=page_size,
        entry_type=entry_type, year=year,
    )
    return [EntryOut.model_validate(e) for e in entries]


@router.get("/entries/{entry_id}", response_model=EntryOut)
def api_get_entry(
    entry_id: int,
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db),
) -> EntryOut:
    """Get a single entry by ID."""
    entry = get_entry(db, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return EntryOut.model_validate(entry)


@router.get("/search")
def api_search(
    q: str = Query(..., min_length=1, alias="q"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db),
) -> dict:
    """
    Full-text search via FTS5. Returns JSON with highlighted snippets.

    Response shape:
        {
            "query": "国贸",
            "total": 3,
            "page": 1,
            "results": [
                {
                    "entry": { ... EntryOut ... },
                    "rank": -2.5,
                    "title_highlighted": "国贸<mark>咖啡馆</mark>",
                    "content_snippet": "今天在<mark>国贸</mark>发现了一家..."
                }
            ]
        }
    """
    results, total, _ = search_entries(db, query=q, page=page, page_size=page_size)
    return {
        "query": q,
        "total": total,
        "page": page,
        "results": [
            {
                "entry": EntryOut.model_validate(e),
                "rank": getattr(e, "bm25_rank", None),
                "title_highlighted": getattr(e, "title_highlighted", None),
                "content_snippet": getattr(e, "snippet", None),
            }
            for e in results
        ],
    }


@router.get("/stats", response_model=APIStatsResponse)
def api_stats(
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db),
) -> APIStatsResponse:
    """Quick statistics: total entries, media, tags, this week's count."""
    from datetime import datetime, timezone as dt_timezone, timedelta

    from app.models.entry import Entry
    from app.models.media import Media

    now = datetime.now(dt_timezone.utc)
    week_ago = now - timedelta(days=7)

    total_entries = db.query(Entry).count()
    total_media = db.query(Media).count()
    total_tags = db.query(Tag).count()
    entries_this_week = db.query(Entry).filter(
        Entry.created_at >= week_ago
    ).count()

    # Top 5 tags
    from sqlalchemy import func, text
    top_rows = db.execute(text("""
        SELECT t.name, COUNT(et.entry_id) AS cnt
        FROM entry_tags et
        JOIN tag t ON t.id = et.tag_id
        GROUP BY et.tag_id
        ORDER BY cnt DESC
        LIMIT 5
    """)).fetchall()

    return APIStatsResponse(
        total_entries=total_entries,
        total_media=total_media,
        total_tags=total_tags,
        entries_this_week=entries_this_week,
        top_tags=[{"name": row[0], "count": row[1]} for row in top_rows],
    )