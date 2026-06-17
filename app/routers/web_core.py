import re
from fastapi import APIRouter, Depends, Form, Query, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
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
    return templates.TemplateResponse(request, "index.html", {
        "entries": ctx_entries, "page": 1, "total": total,
        "has_more": has_more, "next_page": 2,
    })

@router.get("/timeline", response_class=HTMLResponse)
def timeline(request: Request, page: int = Query(1, ge=1), db: Session = Depends(get_db)) -> HTMLResponse:
    entries, total, _ = list_entries(db, page=page, page_size=settings.TIMELINE_PAGE_SIZE)
    has_more = (page * settings.TIMELINE_PAGE_SIZE) < total
    ctx_entries = [_build_entry_context(e) for e in entries]
    return templates.TemplateResponse(request, "partials/timeline_feed.html", {
        "entries": ctx_entries, "page": page, "has_more": has_more, "next_page": page + 1,
    })

@router.get("/search")
def search(
    request: Request, 
    q: str = Query("", alias="q"), 
    entry_type: str = Query("", alias="entry_type"), 
    tag: str = Query("", alias="tag"), 
    page: int = Query(1, ge=1), 
    db: Session = Depends(get_db),
    hx_request: str | None = Header(None, alias="HX-Request")
):
    # 【修复核心】：如果是不正常访问导致了乱入，一律强制返回好看的首页
    if hx_request != "true":
        return RedirectResponse(url="/", status_code=303)

    query = q.strip()
    et = entry_type if entry_type else None
    tg = tag if tag else None
    results, total, has_more = search_entries(db, query=query, entry_type=et, tag=tg, page=page, page_size=settings.SEARCH_PAGE_SIZE)
    return templates.TemplateResponse(request, "partials/search_results.html", {
        "results": results, "query": query, "total": total, "page": page,
        "has_more": has_more, "next_page": page + 1, "selected_entry_type": et, "selected_tag": tg,
    })

@router.get("/entry/{entry_id}", response_class=HTMLResponse)
def entry_detail(request: Request, entry_id: int, db: Session = Depends(get_db)) -> HTMLResponse:
    entry = get_entry(db, entry_id)
    if not entry:
        return templates.TemplateResponse(request, "partials/empty_state.html", {
            "icon": "📭", "message": "条目不存在", "hint": "它可能已被删除，或链接已失效"
        }, status_code=404)
    ctx = _build_entry_context(entry)
    return templates.TemplateResponse(request, "partials/entry_detail.html", {"entry": ctx})

@router.post("/entry", response_class=HTMLResponse)
def create_entry_form(request: Request, content: str = Form(..., min_length=1), title: str | None = Form(None), entry_type: str = Form("note"), mood: str | None = Form(None), location_name: str | None = Form(None), tags_str: str = Form("", alias="tags"), db: Session = Depends(get_db)) -> HTMLResponse:
    tag_names = [t.strip() for t in re.split(r'[，,]', tags_str) if t.strip()]
    data = {"content": content, "title": title, "entry_type": entry_type, "mood": mood, "location_name": location_name, "tags": tag_names}
    from app.schemas.entry import EntryCreate
    create_entry(db, EntryCreate(**data))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/"}, content="")

@router.post("/entry/{entry_id}/favorite", response_class=HTMLResponse)
def fav_toggle(request: Request, entry_id: int, db: Session = Depends(get_db)) -> HTMLResponse:
    entry = get_entry(db, entry_id)
    if not entry: return HTMLResponse(status_code=404)
    entry = toggle_favorite(db, entry)
    ctx = _build_entry_context(entry)
    return templates.TemplateResponse(request, "partials/entry_card.html", {"entry": ctx})

@router.delete("/entry/{entry_id}", response_class=HTMLResponse)
def delete_entry_endpoint(request: Request, entry_id: int, db: Session = Depends(get_db)) -> HTMLResponse:
    entry = get_entry(db, entry_id)
    if not entry: return HTMLResponse(status_code=404)
    delete_entry(db, entry)
    return HTMLResponse(status_code=200, content="")

@router.post("/entry/{entry_id}/edit", response_class=HTMLResponse)
def edit_entry_form(request: Request, entry_id: int, content: str = Form(..., min_length=1), title: str | None = Form(None), entry_type: str = Form("note"), mood: str | None = Form(None), location_name: str | None = Form(None), tags_str: str = Form("", alias="tags"), db: Session = Depends(get_db)) -> HTMLResponse:
    entry = get_entry(db, entry_id)
    if not entry: return HTMLResponse(status_code=404)
    tag_names = [t.strip() for t in re.split(r'[，,]', tags_str) if t.strip()]
    data = {"content": content, "title": title, "entry_type": entry_type, "mood": mood, "location_name": location_name, "tags": tag_names}
    from app.schemas.entry import EntryUpdate
    from app.services.entry_service import update_entry
    update_entry(db, entry, EntryUpdate(**{k: v for k, v in data.items() if v is not None}))
    return HTMLResponse(status_code=200, headers={"HX-Redirect": "/"}, content="")