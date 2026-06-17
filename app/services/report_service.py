"""
Life Archive — Annual report service.
Generates comprehensive yearly statistics and insights.
"""
from typing import Dict, List, Any, Optional
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy.orm import Session
from sqlalchemy import func, text


def get_yearly_report(db: Session, year: int) -> Dict[str, Any]:
    """Generate a comprehensive annual report for the given year."""
    from app.models.entry import Entry
    from app.models.media import Media
    from app.models.tag import Tag
    
    year_start = date(year, 1, 1)
    year_end = date(year + 1, 1, 1) if year < 9999 else date(9999, 12, 31)
    
    # Basic stats
    total_entries = db.query(Entry).filter(
        Entry.created_at >= year_start,
        Entry.created_at < year_end
    ).count()
    
    # Entries by type
    type_counts = db.query(Entry.entry_type, func.count(Entry.id)).filter(
        Entry.created_at >= year_start,
        Entry.created_at < year_end
    ).group_by(Entry.entry_type).all()
    
    # Top tags
    top_tags = db.execute(text("""
        SELECT t.name, COUNT(et.entry_id) as cnt
        FROM entry_tags et
        JOIN entry e ON e.id = et.entry_id
        JOIN tag t ON t.id = et.tag_id
        WHERE e.created_at >= :start AND e.created_at < :end
        GROUP BY t.name
        ORDER BY cnt DESC
        LIMIT 10
    """), {"start": year_start, "end": year_end}).fetchall()
    
    # Monthly breakdown
    from datetime import datetime
    year_start_dt = datetime.combine(year_start, datetime.min.time())
    year_end_dt = datetime.combine(year_end, datetime.min.time())
    monthly = db.execute(text("""
        SELECT strftime('%m', datetime(created_at, 'unixepoch')) as month,
               COUNT(*) as count
        FROM entry
        WHERE created_at >= :start AND created_at < :end
        GROUP BY month
        ORDER BY month
    """), {"start": int(year_start_dt.timestamp()), "end": int(year_end_dt.timestamp())}).fetchall()
    
    return {
        "year": year,
        "total_entries": total_entries,
        "entries_by_type": dict(type_counts),
        "top_tags": [{"name": r[0], "count": r[1]} for r in top_tags],
        "monthly_breakdown": dict(monthly),
    }


def get_all_years_available(db: Session) -> List[int]:
    """Get list of years that have entries."""
    from app.models.entry import Entry
    years = db.query(func.strftime('%Y', Entry.created_at)).distinct().all()
    return [int(y[0]) for y in years if y[0]]
