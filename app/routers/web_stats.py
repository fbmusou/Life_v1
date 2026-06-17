from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timezone as dt_timezone, timedelta

from app.database import get_db
from app.routers.web_utils import templates
from app.models.entry import Entry
from app.models.media import Media
from app.models.tag import Tag
from app.services import get_yearly_report, get_all_years_available

router = APIRouter()

@router.get("/stats")
def stats_page(request: Request, year: int = Query(None), db: Session = Depends(get_db)):
    now = datetime.now(dt_timezone.utc)
    week_ago = now - timedelta(days=7)
    
    top_rows = db.execute(text("""
        SELECT t.name, COUNT(et.entry_id) AS cnt
        FROM entry_tags et JOIN tag t ON t.id = et.tag_id
        GROUP BY et.tag_id ORDER BY cnt DESC LIMIT 5
    """)).fetchall()
    
    return templates.TemplateResponse(request, "dimension_stats.html", {
        "total_entries": db.query(Entry).count(),
        "total_media": db.query(Media).count(),
        "total_tags": db.query(Tag).count(),
        "entries_this_week": db.query(Entry).filter(Entry.created_at >= week_ago).count(),
        "top_tags": [{"name": r[0], "count": r[1]} for r in top_rows],
        "report": get_yearly_report(db, year) if year else None,
        "years": get_all_years_available(db),
        "current_year": year or now.year,
    })