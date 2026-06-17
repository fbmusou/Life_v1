import re
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, Form, Query, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.config import settings
from app.database import get_db
from app.models.entry import Entry
from app.services import (
    create_entry, delete_entry, get_entry, list_entries, search_entries, toggle_favorite
)
from app.routers.web_utils import templates, _build_entry_context

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    entries, total, _ = list_entries(db, page=1, page_size=settings.TIMELINE_PAGE_SIZE)
    has_more = len(entries) >= settings.TIMELINE_PAGE_SIZE and total > settings.TIMELINE_PAGE_SIZE
    ctx_entries = [_build_entry_context(e) for e in entries]

    birth_date = date(1996, 7, 3)
    today = date.today()
    days_lived = (today - birth_date).days
    life_expectancy_days = 80 * 365.25
    life_percent = min(100.0, round((days_lived / life_expectancy_days) * 100, 1))

    start_date = today - timedelta(days=47)
    counts_query = db.query(
        func.strftime('%Y-%m-%d', Entry.local_timestamp), func.count(Entry.id)
    ).filter(Entry.local_timestamp >= datetime.combine(start_date, datetime.min.time())).group_by(func.strftime('%Y-%m-%d', Entry.local_timestamp)).all()
    
    counts_dict = {r[0]: r[1] for r in counts_query if r[0]}
    heatmap_blocks = []
    this_week_count = 0
    week_ago = today - timedelta(days=7)
    
    for i in range(47, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.strftime('%Y-%m-%d')
        count = counts_dict.get(d_str, 0)
        if d >= week_ago: this_week_count += count
        if count >= 3: cls = "bg-emerald-500"
        elif count == 2: cls = "bg-emerald-400"
        elif count == 1: cls = "bg-emerald-200"
        else: cls = "bg-slate-100"
        heatmap_blocks.append(cls)

    return templates.TemplateResponse(request, "index.html", {
        "entries": ctx_entries, "page": 1, "total": total, "has_more": has_more, "next_page": 2,
        "days_lived": f"{days_lived:,}", "life_percent": life_percent, "heatmap_blocks": heatmap_blocks, "this_week_count": this_week_count
    })

@router.get("/timeline", response_class=HTMLResponse)
def timeline(request: Request, page: int = Query(1, ge=1), entry_type: str = Query("all"), db: Session = Depends(get_db)) -> HTMLResponse:
    if entry_type and entry_type != "all":
        # 如果带有过滤条件，直接使用 ORM 查询以保证极速过滤
        query = db.query(Entry).filter(Entry.entry_type == entry_type)
        total = query.count()
        entries = query.order_by(Entry.timestamp_utc.desc()).offset((page - 1) * settings.TIMELINE_PAGE_SIZE).limit(settings.TIMELINE_PAGE_SIZE).all()
        has_more = (page * settings.TIMELINE_PAGE_SIZE) < total
    else:
        # 全部视图使用默认逻辑
        entries, total, _ = list_entries(db, page=page, page_size=settings.TIMELINE_PAGE_SIZE)
        has_more = (page * settings.TIMELINE_PAGE_SIZE) < total

    ctx_entries = [_build_entry_context(e) for e in entries]
    return templates.TemplateResponse(request, "partials/timeline_feed.html", {
        "entries": ctx_entries, "page": page, "has_more": has_more, "next_page": page + 1, "current_filter": entry_type
    })

@router.get("/search")
def search(request: Request, q: str = Query("", alias="q"), entry_type: str = Query("", alias="entry_type"), tag: str = Query("", alias="tag"), page: int = Query(1, ge=1), db: Session = Depends(get_db), hx_request: str | None = Header(None, alias="HX-Request")):
    if hx_request != "true": return RedirectResponse(url="/", status_code=303)
    results, total, has_more = search_entries(db, query=q.strip(), entry_type=entry_type or None, tag=tag or None, page=page, page_size=settings.SEARCH_PAGE_SIZE)
    return templates.TemplateResponse(request, "partials/search_results.html", {
        "results": results, "query": q.strip(), "total": total, "page": page, "has_more": has_more, "next_page": page + 1, "selected_entry_type": entry_type, "selected_tag": tag,
    })

@router.post("/entry")
def create_entry_form(
    request: Request, content: str = Form(...), title: str | None = Form(None), entry_type: str = Form("note"), 
    mood: str | None = Form(None), location_name: str | None = Form(None), tags_str: str = Form("", alias="tags"), 
    db: Session = Depends(get_db), hx_request: str | None = Header(None, alias="HX-Request")
):
    tag_names = [t.strip() for t in re.split(r'[，,]', tags_str) if t.strip()]
    data = {"content": content, "title": title, "entry_type": entry_type, "mood": mood, "location_name": location_name, "tags": tag_names}
    from app.schemas.entry import EntryCreate
    create_entry(db, EntryCreate(**data))
    
    # 强制非局部请求执行 303 网页重定向
    if hx_request == "true":
        return HTMLResponse(status_code=200, headers={"HX-Redirect": "/"}, content="")
    return RedirectResponse(url="/", status_code=303)

@router.delete("/entry/{entry_id}", response_class=HTMLResponse)
def delete_entry_endpoint(request: Request, entry_id: int, db: Session = Depends(get_db)):
    entry = get_entry(db, entry_id)
    if not entry: return HTMLResponse(status_code=404)
    delete_entry(db, entry)
    return HTMLResponse(status_code=200, content="")
