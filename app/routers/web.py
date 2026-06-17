"""
Life Archive — Web Router (HTMX partial-render endpoints).

Every endpoint in this file returns HTML fragments or full pages.
No JSON — that's the api.py router's job.
"""

from __future__ import annotations

from datetime import datetime, timezone as dt_timezone

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.entry import Entry
from app.models.tag import Tag
from app.services import (
    create_entry,
    delete_entry,
    get_entry,
    list_entries,
    search_entries,
    toggle_favorite,
    create_book, get_book, update_book, list_books,
    create_expense, update_expense, list_expenses, get_monthly_summary,
    create_health_record, update_health_record, list_health_records,
    create_checkup, list_checkups,
    create_trip, update_trip, list_trips, create_trip_location,
    create_person, update_person, list_people, create_milestone, get_milestones,
    create_goal, update_goal, list_goals,
    create_habit, update_habit, list_habits, create_habit_log, get_habit_logs,
    create_movie, list_movies,
    create_music_album, create_music_track, create_concert,
    create_job, create_project,
    create_capsule, list_capsules,
    create_home_move, create_home_item,
    create_skill, list_skills,
    get_yearly_report, get_all_years_available,
)

# ── Templates ──────────────────────────────────────────────────
templates = Jinja2Templates(
    directory=str(settings.PROJECT_ROOT / "app" / "templates"),
)

# ── Entry type display helpers (full) ──────────────────────────
from app.models.entry_type import (
    ENTRY_TYPE_LABELS, ENTRY_TYPE_ICONS, ENTRY_TYPE_COLORS,
    ENTRY_TYPES, get_type_label, get_type_icon, get_type_color,
)

# Backward compat aliases
ENTRY_TYPE_LABELS = ENTRY_TYPE_LABELS
ENTRY_TYPE_COLORS = ENTRY_TYPE_COLORS

router = APIRouter()


# ────────────────────────────────────────────────────────────────
#  Helpers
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


def _build_entry_context(entry: Entry) -> dict:
    """Build a template-friendly dict for a single Entry."""
    tags_list = entry.tags or []
    return {
        "id": entry.id,
        "title": entry.title,
        "content": entry.content,
        "content_preview": (entry.content or "")[:200],
        "local_timestamp": entry.local_timestamp,
        "timestamp_utc": entry.timestamp_utc,
        "timezone": entry.timezone,
        "location_name": entry.location_name,
        "mood": entry.mood,
        "weather": entry.weather,
        "entry_type": entry.entry_type,
        "entry_type_label": ENTRY_TYPE_LABELS.get(entry.entry_type, entry.entry_type),
        "entry_type_color": ENTRY_TYPE_COLORS.get(entry.entry_type, "bg-stone-100 text-stone-700"),
        "is_favorite": entry.is_favorite,
        "word_count": entry.word_count,
        "tags": [{"id": t.id, "name": t.name, "color": t.color} for t in tags_list],
        "tags_joined": ",".join(t.name for t in tags_list),
        "media_count": len(entry.media) if entry.media else 0,
        "first_thumbnail": entry.media[0].thumbnail_path if entry.media else None,
    }


# ────────────────────────────────────────────────────────────────
#  Page & partial endpoints
# ────────────────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    """Main page — full HTML with initial timeline."""
    entries, total, _ = list_entries(db, page=1, page_size=settings.TIMELINE_PAGE_SIZE)
    has_more = len(entries) >= settings.TIMELINE_PAGE_SIZE and total > settings.TIMELINE_PAGE_SIZE

    ctx_entries = [_build_entry_context(e) for e in entries]

    return templates.TemplateResponse(request, "index.html", {
        "entries": ctx_entries,
        "page": 1,
        "total": total,
        "has_more": has_more,
        "next_page": 2,
    })


@router.get("/timeline", response_class=HTMLResponse)
def timeline(
    request: Request,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Timeline fragment — returned as HTMX partial for infinite scroll."""
    entries, total, _ = list_entries(db, page=page, page_size=settings.TIMELINE_PAGE_SIZE)
    has_more = (page * settings.TIMELINE_PAGE_SIZE) < total

    ctx_entries = [_build_entry_context(e) for e in entries]

    return templates.TemplateResponse(request, "partials/timeline_feed.html", {
        "entries": ctx_entries,
        "page": page,
        "has_more": has_more,
        "next_page": page + 1,
    })


@router.get("/search", response_class=HTMLResponse)
def search(
    request: Request,
    q: str = Query("", alias="q"),
    entry_type: str = Query("", alias="entry_type"),
    tag: str = Query("", alias="tag"),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Search fragment — HTMX partial with results."""
    query = q.strip()
    et = entry_type if entry_type else None
    tg = tag if tag else None

    results, total, has_more = search_entries(
        db, query=query, entry_type=et, tag=tg, page=page, page_size=settings.SEARCH_PAGE_SIZE
    )

    return templates.TemplateResponse(request, "partials/search_results.html", {
        "results": results,
        "query": query,
        "total": total,
        "page": page,
        "has_more": has_more,
        "next_page": page + 1,
        "selected_entry_type": et,
        "selected_tag": tg,
    })


@router.get("/entry/{entry_id}", response_class=HTMLResponse)
def entry_detail(
    request: Request,
    entry_id: int,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Single entry detail view (full page)."""
    entry = get_entry(db, entry_id)
    if not entry:
        return templates.TemplateResponse(request, "partials/empty_state.html", {
            "icon": "📭",
            "message": "条目不存在",
            "hint": "它可能已被删除，或链接已失效",
        }, status_code=404)

    ctx = _build_entry_context(entry)
    return templates.TemplateResponse(request, "partials/entry_detail.html", {
        "entry": ctx,
    })


# ────────────────────────────────────────────────────────────────
#  Mutation endpoints (HTMX form submissions)
# ────────────────────────────────────────────────────────────────

@router.post("/entry", response_class=HTMLResponse)
def create_entry_form(
    request: Request,
    content: str = Form(..., min_length=1),
    title: str | None = Form(None),
    entry_type: str = Form("note"),
    mood: str | None = Form(None),
    location_name: str | None = Form(None),
    tags_str: str = Form("", alias="tags"),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Create a new entry from the web form. Redirects back to /."""
    # Split tags by comma (both Chinese ， and English ,), strip whitespace
    import re
    tag_names = [t.strip() for t in re.split(r'[，,]', tags_str) if t.strip()]

    data: dict = {
        "content": content,
        "title": title,
        "entry_type": entry_type,
        "mood": mood,
        "location_name": location_name,
        "tags": tag_names,
    }
    from app.schemas.entry import EntryCreate
    create_entry(db, EntryCreate(**data))

    # Redirect to home — HTMX will follow the redirect
    return HTMLResponse(
        status_code=200,
        headers={"HX-Redirect": "/"},
        content="",
    )


@router.post("/entry/{entry_id}/favorite", response_class=HTMLResponse)
def fav_toggle(
    request: Request,
    entry_id: int,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Toggle favorite status — returns updated star button."""
    entry = get_entry(db, entry_id)
    if not entry:
        return HTMLResponse(status_code=404)

    entry = toggle_favorite(db, entry)
    ctx = _build_entry_context(entry)

    return templates.TemplateResponse(request, "partials/entry_card.html", {
        "entry": ctx,
    })


@router.delete("/entry/{entry_id}", response_class=HTMLResponse)
def delete_entry_endpoint(
    request: Request,
    entry_id: int,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Delete an entry — HTMX removes the card from DOM."""
    entry = get_entry(db, entry_id)
    if not entry:
        return HTMLResponse(status_code=404)

    delete_entry(db, entry)
    # Return empty response — HTMX will remove the target element
    return HTMLResponse(status_code=200, content="")


# ────────────────────────────────────────────────────────────────
#  Edit entry endpoint
# ────────────────────────────────────────────────────────────────

@router.post("/entry/{entry_id}/edit", response_class=HTMLResponse)
def edit_entry_form(
    request: Request,
    entry_id: int,
    content: str = Form(..., min_length=1),
    title: str | None = Form(None),
    entry_type: str = Form("note"),
    mood: str | None = Form(None),
    location_name: str | None = Form(None),
    tags_str: str = Form("", alias="tags"),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Update an existing entry. Redirects back to / after saving."""
    entry = get_entry(db, entry_id)
    if not entry:
        return HTMLResponse(status_code=404)

    import re
    tag_names = [t.strip() for t in re.split(r'[，,]', tags_str) if t.strip()]

    data: dict = {
        "content": content,
        "title": title,
        "entry_type": entry_type,
        "mood": mood,
        "location_name": location_name,
        "tags": tag_names,
    }
    from app.schemas.entry import EntryUpdate
    from app.services.entry_service import update_entry
    update_entry(db, entry, EntryUpdate(**{k: v for k, v in data.items() if v is not None}))

    return HTMLResponse(
        status_code=200,
        headers={"HX-Redirect": "/"},
        content="",
    )


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Book/Reading
# ────────────────────────────────────────────────────────────────

@router.get("/book")
def book_page(request: Request, db: Session = Depends(get_db)):
    books = list_books(db, limit=50)
    return templates.TemplateResponse(request, "dimension_book.html", {
        "books": books,
    })

@router.post("/book")
def create_book_form(
    request: Request,
    entry_id: int = Form(...),
    title: str = Form(...),
    author: str = Form(""),
    rating: str = Form(""),
    status: str = Form("want"),
    quote: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.models.entry import Entry
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if entry:
        entry.entry_type = "book"
        entry.title = title
    from app.schemas.book import BookCreate
    create_book(db, BookCreate(entry_id=entry_id, title=title, author=author or None,
                                rating=int(rating) if rating else None,
                                status=status, quote=quote or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/book"})

@router.get("/book/list")
def book_list(request: Request, status: str = Query("all"), db: Session = Depends(get_db)):
    books = list_books(db) if status == "all" else list_books(db, status=status)
    return templates.TemplateResponse(request, "partials/book_list.html", {"books": books})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Expense/Finance
# ────────────────────────────────────────────────────────────────

@router.get("/finance")
def finance_page(request: Request, year: int = Query(None), month: int = Query(None), db: Session = Depends(get_db)):
    if year and month:
        summary = get_monthly_summary(db, year, month)
    else:
        summary = None
    expenses = list_expenses(db, limit=100)
    return templates.TemplateResponse(request, "dimension_finance.html", {
        "expenses": expenses,
        "summary": summary,
    })

@router.post("/expense")
def create_expense_form(
    request: Request,
    entry_id: int = Form(...),
    amount: float = Form(...),
    category: str = Form(""),
    type: str = Form("expense"),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.schemas.expense import ExpenseCreate
    create_expense(db, ExpenseCreate(
        entry_id=entry_id, amount=amount, category=category or "other",
        type=type, description=description or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/finance"})

@router.get("/finance/monthly")
def finance_monthly(
    request: Request, year: int = Query(None), month: int = Query(None),
    db: Session = Depends(get_db),
):
    if year and month:
        summary = get_monthly_summary(db, year, month)
        return templates.TemplateResponse(request, "partials/finance_summary.html", {"summary": summary})
    return HTMLResponse(status_code=200, content="")


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Health
# ────────────────────────────────────────────────────────────────

@router.get("/health-tracker")
def health_page(request: Request, db: Session = Depends(get_db)):
    records = list_health_records(db, limit=90)
    checkups = list_checkups(db, limit=20)
    return templates.TemplateResponse(request, "dimension_health.html", {
        "records": records, "checkups": checkups,
    })

@router.post("/health/record")
def create_health_form(
    request: Request,
    entry_id: int = Form(...),
    weight: str = Form(""),
    sleep: str = Form(""),
    steps: str = Form(""),
    mood: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.schemas.health import HealthRecordCreate
    create_health_record(db, HealthRecordCreate(
        entry_id=entry_id,
        weight_kg=float(weight) if weight else None,
        sleep_hours=float(sleep) if sleep else None,
        steps=int(steps) if steps else None,
        mood_score=int(mood) if mood else None,
    ))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/health-tracker"})

@router.get("/health/records")
def health_records(request: Request, db: Session = Depends(get_db)):
    records = list_health_records(db, limit=30)
    return templates.TemplateResponse(request, "partials/health_records.html", {"records": records})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Trip
# ────────────────────────────────────────────────────────────────

@router.get("/travel")
def travel_page(request: Request, db: Session = Depends(get_db)):
    trips = list_trips(db, limit=50)
    return templates.TemplateResponse(request, "dimension_travel.html", {"trips": trips})

@router.post("/trip")
def create_trip_form(
    request: Request,
    entry_id: int = Form(...),
    name: str = Form(...),
    destination: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.schemas.trip import TripCreate
    create_trip(db, TripCreate(entry_id=entry_id, name=name, destination=destination or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/travel"})

@router.get("/travel/list")
def travel_list(request: Request, db: Session = Depends(get_db)):
    trips = list_trips(db, limit=50)
    return templates.TemplateResponse(request, "partials/travel_list.html", {"trips": trips})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — People
# ────────────────────────────────────────────────────────────────

@router.get("/people")
def people_page(request: Request, db: Session = Depends(get_db)):
    people = list_people(db, limit=100)
    return templates.TemplateResponse(request, "dimension_people.html", {"people": people})

@router.post("/person")
def create_person_form(
    request: Request,
    entry_id: int = Form(...),
    name: str = Form(...),
    relation: str = Form("friend"),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.schemas.person import PersonCreate
    create_person(db, PersonCreate(entry_id=entry_id, name=name, relation=relation,
                                    description=description or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/people"})

@router.get("/people/list")
def people_list(request: Request, relation: str = Query("all"), db: Session = Depends(get_db)):
    people = list_people(db) if relation == "all" else list_people(db, relation=relation)
    return templates.TemplateResponse(request, "partials/people_list.html", {"people": people})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Goals & Habits
# ────────────────────────────────────────────────────────────────

@router.get("/growth")
def growth_page(request: Request, db: Session = Depends(get_db)):
    goals = list_goals(db, is_active=True, limit=50)
    habits = list_habits(db, limit=50)
    return templates.TemplateResponse(request, "dimension_growth.html", {
        "goals": goals, "habits": habits,
    })

@router.post("/goal")
def create_goal_form(
    request: Request,
    entry_id: int = Form(...),
    title: str = Form(...),
    category: str = Form("life"),
    target_date: str = Form(""),
    progress: str = Form("0"),
    db: Session = Depends(get_db),
):
    from app.schemas.goal import GoalCreate
    create_goal(db, GoalCreate(entry_id=entry_id, title=title, category=category,
                                target_date=target_date or None,
                                progress=int(progress) if progress else 0))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/growth"})

@router.get("/goals/list")
def goals_list(request: Request, category: str = Query("all"), db: Session = Depends(get_db)):
    goals = list_goals(db) if category == "all" else list_goals(db, category=category)
    return templates.TemplateResponse(request, "partials/goals_list.html", {"goals": goals})

@router.post("/habit")
def create_habit_form(
    request: Request,
    entry_id: int = Form(...),
    name: str = Form(...),
    frequency: str = Form("daily"),
    db: Session = Depends(get_db),
):
    from app.schemas.goal import HabitCreate
    create_habit(db, HabitCreate(entry_id=entry_id, name=name, frequency=frequency))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/growth"})

@router.post("/habit/{habit_id}/log")
def log_habit(
    request: Request,
    habit_id: int,
    db: Session = Depends(get_db),
):
    from app.schemas.goal import HabitLogCreate
    from datetime import date
    create_habit_log(db, HabitLogCreate(habit_id=habit_id, date=date.today(), completed=True))
    return HTMLResponse(status_code=200, content="")

@router.get("/habits/list")
def habits_list(request: Request, db: Session = Depends(get_db)):
    habits = list_habits(db, limit=50)
    return templates.TemplateResponse(request, "partials/habits_list.html", {"habits": habits})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Movie/Show
# ────────────────────────────────────────────────────────────────

@router.get("/media")
def media_page(request: Request, db: Session = Depends(get_db)):
    movies = list_movies(db, limit=50)
    return templates.TemplateResponse(request, "dimension_media.html", {"movies": movies})

@router.post("/movie")
def create_movie_form(
    request: Request,
    entry_id: int = Form(...),
    title: str = Form(...),
    director: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.schemas.movie_show import MovieShowCreate
    create_movie(db, entry_id, title, director=director or None)
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/media"})

@router.get("/movie/list")
def movie_list(request: Request, status: str = Query("all"), db: Session = Depends(get_db)):
    movies = list_movies(db) if status == "all" else list_movies(db, status=status)
    return templates.TemplateResponse(request, "partials/movie_list.html", {"movies": movies})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Music
# ────────────────────────────────────────────────────────────────

@router.get("/music")
def music_page(request: Request, db: Session = Depends(get_db)):
    from app.models.music import MusicAlbum, MusicTrack, MusicConcert
    albums = db.query(MusicAlbum).order_by(MusicAlbum.updated_at.desc()).limit(50).all()
    tracks = db.query(MusicTrack).order_by(MusicTrack.updated_at.desc()).limit(50).all()
    concerts = db.query(MusicConcert).order_by(MusicConcert.updated_at.desc()).limit(50).all()
    return templates.TemplateResponse(request, "dimension_music.html", {
        "albums": albums, "tracks": tracks, "concerts": concerts,
    })


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Capsule
# ────────────────────────────────────────────────────────────────

@router.post("/capsule")
def create_capsule_form(
    request: Request,
    entry_id: int = Form(...),
    title: str = Form(...),
    content: str = Form(...),
    open_date: str = Form(""),
    label: str = Form(""),
    db: Session = Depends(get_db),
):
    from datetime import date
    try:
        open_d = date.fromisoformat(open_date) if open_date else date.today()
    except ValueError:
        open_d = date.today()
    create_capsule(db, TimeCapsuleCreate(
        entry_id=entry_id, title=title, content=content,
        open_date=open_d, label=label or None,
    ))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/capsule"})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Home (moves & items)
# ────────────────────────────────────────────────────────────────

@router.post("/home/move")
def create_home_move_form(
    request: Request,
    entry_id: int = Form(...),
    address: str = Form(...),
    move_type: str = Form("move_in"),
    date: str = Form(""),
    db: Session = Depends(get_db),
):
    from datetime import date
    from app.schemas.extra import HomeMoveCreate
    try:
        move_date = date.fromisoformat(date) if date else date.today()
    except ValueError:
        move_date = date.today()
    create_home_move(db, HomeMoveCreate(
        entry_id=entry_id, address=address, move_type=move_type, date=move_date,
    ))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/home"})


@router.post("/home/item")
def create_home_item_form(
    request: Request,
    entry_id: int = Form(...),
    name: str = Form(...),
    category: str = Form("other"),
    price: str = Form(""),
    db: Session = Depends(get_db),
):
    from app.schemas.extra import HomeItemCreate
    create_home_item(db, HomeItemCreate(
        entry_id=entry_id, name=name, category=category,
        price=float(price) if price else None,
    ))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/home"})


# ────────────────────────────────────────────────────────────────
#  Dimension endpoints — Capsule, Home, Skill
# ────────────────────────────────────────────────────────────────

@router.get("/capsule")
def capsule_page(request: Request, db: Session = Depends(get_db)):
    capsules = list_capsules(db, limit=50)
    return templates.TemplateResponse(request, "dimension_capsule.html", {"capsules": capsules})

@router.get("/home")
def home_page(request: Request, db: Session = Depends(get_db)):
    skills = list_skills(db, limit=50)
    return templates.TemplateResponse(request, "dimension_home.html", {"skills": skills})

@router.get("/stats")
def stats_page(request: Request, year: int = Query(None), db: Session = Depends(get_db)):
    from app.models.entry import Entry
    from app.models.media import Media
    from app.models.tag import Tag
    from datetime import datetime, timezone as dt_timezone, timedelta
    now = datetime.now(dt_timezone.utc)
    week_ago = now - timedelta(days=7)
    total_entries = db.query(Entry).count()
    total_media = db.query(Media).count()
    total_tags = db.query(Tag).count()
    from sqlalchemy import func, text
    top_rows = db.execute(text("""
        SELECT t.name, COUNT(et.entry_id) AS cnt
        FROM entry_tags et JOIN tag t ON t.id = et.tag_id
        GROUP BY et.tag_id ORDER BY cnt DESC LIMIT 5
    """)).fetchall()
    
    # Yearly report
    report = None
    years = []
    if year:
        report = get_yearly_report(db, year)
    years = get_all_years_available(db)
    
    return templates.TemplateResponse(request, "dimension_stats.html", {
        "total_entries": total_entries,
        "total_media": total_media,
        "total_tags": total_tags,
        "entries_this_week": db.query(Entry).filter(Entry.created_at >= week_ago).count(),
        "top_tags": [{"name": r[0], "count": r[1]} for r in top_rows],
        "report": report,
        "years": years,
        "current_year": year or now.year,
    })