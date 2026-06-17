from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.web_utils import templates
from app.services import (
    create_book, list_books, create_expense, list_expenses, get_monthly_summary,
    create_health_record, list_health_records, list_checkups,
    create_trip, list_trips, create_person, list_people,
    create_goal, list_goals, create_habit, create_habit_log, list_habits,
    create_movie, list_movies, create_capsule, list_capsules,
    create_home_move, create_home_item, list_skills
)

router = APIRouter()

# ── Book ───────────────────────────
@router.get("/book")
def book_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_book.html", {"books": list_books(db, limit=50)})

@router.post("/book")
def create_book_form(request: Request, entry_id: int = Form(...), title: str = Form(...), author: str = Form(""), rating: str = Form(""), status: str = Form("want"), quote: str = Form(""), db: Session = Depends(get_db)):
    from app.models.entry import Entry
    from app.schemas.book import BookCreate
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if entry:
        entry.entry_type = "book"
        entry.title = title
    create_book(db, BookCreate(entry_id=entry_id, title=title, author=author or None, rating=int(rating) if rating else None, status=status, quote=quote or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/book"})

@router.get("/book/list")
def book_list(request: Request, status: str = Query("all"), db: Session = Depends(get_db)):
    books = list_books(db) if status == "all" else list_books(db, status=status)
    return templates.TemplateResponse(request, "partials/book_list.html", {"books": books})

# ── Finance ────────────────────────
@router.get("/finance")
def finance_page(request: Request, year: int = Query(None), month: int = Query(None), db: Session = Depends(get_db)):
    summary = get_monthly_summary(db, year, month) if year and month else None
    return templates.TemplateResponse(request, "dimension_finance.html", {"expenses": list_expenses(db, limit=100), "summary": summary})

@router.post("/expense")
def create_expense_form(request: Request, entry_id: int = Form(...), amount: float = Form(...), category: str = Form(""), type: str = Form("expense"), description: str = Form(""), db: Session = Depends(get_db)):
    from app.schemas.expense import ExpenseCreate
    create_expense(db, ExpenseCreate(entry_id=entry_id, amount=amount, category=category or "other", type=type, description=description or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/finance"})

@router.get("/finance/monthly")
def finance_monthly(request: Request, year: int = Query(None), month: int = Query(None), db: Session = Depends(get_db)):
    if year and month:
        return templates.TemplateResponse(request, "partials/finance_summary.html", {"summary": get_monthly_summary(db, year, month)})
    return HTMLResponse(status_code=200, content="")

# ── Health ─────────────────────────
@router.get("/health-tracker")
def health_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_health.html", {"records": list_health_records(db, limit=90), "checkups": list_checkups(db, limit=20)})

@router.post("/health/record")
def create_health_form(request: Request, entry_id: int = Form(...), weight: str = Form(""), sleep: str = Form(""), steps: str = Form(""), mood: str = Form(""), db: Session = Depends(get_db)):
    from app.schemas.health import HealthRecordCreate
    create_health_record(db, HealthRecordCreate(entry_id=entry_id, weight_kg=float(weight) if weight else None, sleep_hours=float(sleep) if sleep else None, steps=int(steps) if steps else None, mood_score=int(mood) if mood else None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/health-tracker"})

@router.get("/health/records")
def health_records(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "partials/health_records.html", {"records": list_health_records(db, limit=30)})

# ── Travel ─────────────────────────
@router.get("/travel")
def travel_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_travel.html", {"trips": list_trips(db, limit=50)})

@router.post("/trip")
def create_trip_form(request: Request, entry_id: int = Form(...), name: str = Form(...), destination: str = Form(""), db: Session = Depends(get_db)):
    from app.schemas.trip import TripCreate
    create_trip(db, TripCreate(entry_id=entry_id, name=name, destination=destination or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/travel"})

@router.get("/travel/list")
def travel_list(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "partials/travel_list.html", {"trips": list_trips(db, limit=50)})

# ── People ─────────────────────────
@router.get("/people")
def people_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_people.html", {"people": list_people(db, limit=100)})

@router.post("/person")
def create_person_form(request: Request, entry_id: int = Form(...), name: str = Form(...), relation: str = Form("friend"), description: str = Form(""), db: Session = Depends(get_db)):
    from app.schemas.person import PersonCreate
    create_person(db, PersonCreate(entry_id=entry_id, name=name, relation=relation, description=description or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/people"})

@router.get("/people/list")
def people_list(request: Request, relation: str = Query("all"), db: Session = Depends(get_db)):
    people = list_people(db) if relation == "all" else list_people(db, relation=relation)
    return templates.TemplateResponse(request, "partials/people_list.html", {"people": people})

# ── Growth ─────────────────────────
@router.get("/growth")
def growth_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_growth.html", {"goals": list_goals(db, is_active=True, limit=50), "habits": list_habits(db, limit=50)})

@router.post("/goal")
def create_goal_form(request: Request, entry_id: int = Form(...), title: str = Form(...), category: str = Form("life"), target_date: str = Form(""), progress: str = Form("0"), db: Session = Depends(get_db)):
    from app.schemas.goal import GoalCreate
    create_goal(db, GoalCreate(entry_id=entry_id, title=title, category=category, target_date=target_date or None, progress=int(progress) if progress else 0))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/growth"})

@router.get("/goals/list")
def goals_list(request: Request, category: str = Query("all"), db: Session = Depends(get_db)):
    goals = list_goals(db) if category == "all" else list_goals(db, category=category)
    return templates.TemplateResponse(request, "partials/goals_list.html", {"goals": goals})

@router.post("/habit")
def create_habit_form(request: Request, entry_id: int = Form(...), name: str = Form(...), frequency: str = Form("daily"), db: Session = Depends(get_db)):
    from app.schemas.goal import HabitCreate
    create_habit(db, HabitCreate(entry_id=entry_id, name=name, frequency=frequency))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/growth"})

@router.post("/habit/{habit_id}/log")
def log_habit(request: Request, habit_id: int, db: Session = Depends(get_db)):
    from app.schemas.goal import HabitLogCreate
    from datetime import date
    create_habit_log(db, HabitLogCreate(habit_id=habit_id, date=date.today(), completed=True))
    return HTMLResponse(status_code=200, content="")

@router.get("/habits/list")
def habits_list(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "partials/habits_list.html", {"habits": list_habits(db, limit=50)})

# ── Media & Music ──────────────────
@router.get("/media")
def media_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_media.html", {"movies": list_movies(db, limit=50)})

@router.post("/movie")
def create_movie_form(request: Request, entry_id: int = Form(...), title: str = Form(...), director: str = Form(""), db: Session = Depends(get_db)):
    create_movie(db, entry_id, title, director=director or None)
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/media"})

@router.get("/movie/list")
def movie_list(request: Request, status: str = Query("all"), db: Session = Depends(get_db)):
    movies = list_movies(db) if status == "all" else list_movies(db, status=status)
    return templates.TemplateResponse(request, "partials/movie_list.html", {"movies": movies})

@router.get("/music")
def music_page(request: Request, db: Session = Depends(get_db)):
    from app.models.music import MusicAlbum, MusicTrack, MusicConcert
    return templates.TemplateResponse(request, "dimension_music.html", {
        "albums": db.query(MusicAlbum).order_by(MusicAlbum.updated_at.desc()).limit(50).all(),
        "tracks": db.query(MusicTrack).order_by(MusicTrack.updated_at.desc()).limit(50).all(),
        "concerts": db.query(MusicConcert).order_by(MusicConcert.updated_at.desc()).limit(50).all(),
    })

# ── Capsule & Home ─────────────────
@router.get("/capsule")
def capsule_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_capsule.html", {"capsules": list_capsules(db, limit=50)})

@router.post("/capsule")
def create_capsule_form(request: Request, entry_id: int = Form(...), title: str = Form(...), content: str = Form(...), open_date: str = Form(""), label: str = Form(""), db: Session = Depends(get_db)):
    from datetime import date
    from app.schemas.extra import TimeCapsuleCreate
    try: open_d = date.fromisoformat(open_date) if open_date else date.today()
    except ValueError: open_d = date.today()
    create_capsule(db, TimeCapsuleCreate(entry_id=entry_id, title=title, content=content, open_date=open_d, label=label or None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/capsule"})

@router.get("/home")
def home_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_home.html", {"skills": list_skills(db, limit=50)})

@router.post("/home/move")
def create_home_move_form(request: Request, entry_id: int = Form(...), address: str = Form(...), move_type: str = Form("move_in"), date: str = Form(""), db: Session = Depends(get_db)):
    from datetime import date
    from app.schemas.extra import HomeMoveCreate
    try: move_date = date.fromisoformat(date) if date else date.today()
    except ValueError: move_date = date.today()
    create_home_move(db, HomeMoveCreate(entry_id=entry_id, address=address, move_type=move_type, date=move_date))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/home"})

@router.post("/home/item")
def create_home_item_form(request: Request, entry_id: int = Form(...), name: str = Form(...), category: str = Form("other"), price: str = Form(""), db: Session = Depends(get_db)):
    from app.schemas.extra import HomeItemCreate
    create_home_item(db, HomeItemCreate(entry_id=entry_id, name=name, category=category, price=float(price) if price else None))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/home"})