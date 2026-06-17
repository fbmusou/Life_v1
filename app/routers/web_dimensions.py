from fastapi import APIRouter, Depends, Form, Query, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
import logging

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

# ── Book 精神食粮库接口 ───────────────────────────
@router.get("/book")
def book_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dimension_book.html", {"books": list_books(db, limit=100)})

@router.post("/book")
def create_book_form(
    request: Request, title: str = Form(...), content: str = Form(""), author: str = Form(""), 
    rating: str = Form(""), status: str = Form("want"), db: Session = Depends(get_db),
    hx_request: str | None = Header(None, alias="HX-Request")
):
    from app.schemas.entry import EntryCreate
    from app.schemas.book import BookCreate
    from app.services.entry_service import create_entry
    
    try:
        new_entry = create_entry(db, EntryCreate(title=title, content=content or f"收录书籍: {title}", entry_type="book"))
        book_data = BookCreate(entry_id=new_entry.id, title=title, author=author or None, rating=int(rating) if rating else None, status=status, quote=content or None)
        create_book(db, book_data)
    except Exception as e:
        logging.error(f"书籍录入失败: {e}")
        
    if hx_request == "true": return HTMLResponse(status_code=200, headers={"HX-Redirect": "/book"}, content="")
    return RedirectResponse(url="/book", status_code=303)

# ── 【新增】Book HTMX 无刷新状态切换接口 ──
@router.post("/book/{book_id}/status", response_class=HTMLResponse)
def update_book_status(request: Request, book_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    from app.models.book import Book
    try:
        book = db.query(Book).filter(Book.id == book_id).first()
        if book and status in ["want", "reading", "read"]:
            book.status = status
            db.commit()
    except Exception as e:
        logging.error(f"更新书籍状态失败: {e}")
    
    # 状态更新后，局部返回更新后的书架列表供 HTMX 原地替换
    updated_books = list_books(db, limit=100)
    return templates.TemplateResponse(request, "partials/book_list.html", {"books": updated_books})


# ── Finance 财富控制台接口 ────────────────────────
@router.get("/finance")
def finance_page(request: Request, year: int = Query(None), month: int = Query(None), db: Session = Depends(get_db)):
    summary = get_monthly_summary(db, year, month) if year and month else None
    return templates.TemplateResponse(request, "dimension_finance.html", {"expenses": list_expenses(db, limit=100), "summary": summary})

@router.post("/expense")
def create_expense_form(
    request: Request, amount: float = Form(...), category: str = Form("other"), 
    type: str = Form("expense"), description: str = Form(""), db: Session = Depends(get_db),
    hx_request: str | None = Header(None, alias="HX-Request")
):
    from app.schemas.entry import EntryCreate
    from app.schemas.expense import ExpenseCreate
    from app.services.entry_service import create_entry
    try:
        title_prefix = "支出" if type == "expense" else "收入"
        new_entry = create_entry(db, EntryCreate(title=f"{title_prefix}: {category}", content=description or f"记录了一笔{title_prefix}", entry_type="expense"))
        create_expense(db, ExpenseCreate(entry_id=new_entry.id, amount=amount, category=category, type=type, description=description or None))
    except Exception as e:
        logging.error(f"记账失败: {e}")
        
    if hx_request == "true": return HTMLResponse(status_code=200, headers={"HX-Redirect": "/finance"}, content="")
    return RedirectResponse(url="/finance", status_code=303)

# ── Growth 个人成长与习惯无刷新打卡接口 ────────────────
@router.post("/habit/{habit_id}/log", response_class=HTMLResponse)
def log_habit_endpoint(request: Request, habit_id: int, db: Session = Depends(get_db)):
    try:
        create_habit_log(db, habit_id)
    except Exception as e:
        logging.error(f"习惯打卡失败: {e}")
    
    updated_habits = list_habits(db, limit=50)
    return templates.TemplateResponse(request, "partials/habits_list.html", {"habits": updated_habits})

# ── 其他接口保留不变 ──
@router.get("/health-tracker")
def health_page(request: Request, db: Session = Depends(get_db)): return templates.TemplateResponse(request, "dimension_health.html", {"records": list_health_records(db, limit=90), "checkups": list_checkups(db, limit=20)})
@router.get("/travel")
def travel_page(request: Request, db: Session = Depends(get_db)): return templates.TemplateResponse(request, "dimension_travel.html", {"trips": list_trips(db, limit=50)})
@router.get("/growth")
def growth_page(request: Request, db: Session = Depends(get_db)): return templates.TemplateResponse(request, "dimension_growth.html", {"goals": list_goals(db, is_active=True, limit=50), "habits": list_habits(db, limit=50)})
@router.get("/media")
def media_page(request: Request, db: Session = Depends(get_db)): return templates.TemplateResponse(request, "dimension_media.html", {"movies": list_movies(db, limit=50)})
