from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import settings
from app.models.entry import Entry
from app.models.tag import Tag
from app.models.entry_type import ENTRY_TYPE_LABELS, ENTRY_TYPE_COLORS

# ── Templates 模板引擎 ───────────────────────────────────────────
templates = Jinja2Templates(
    directory=str(settings.PROJECT_ROOT / "app" / "templates"),
)

def _resolve_tag_ids(db: Session, tag_names: list[str]) -> list[int]:
    """处理标签：解析现有或新建标签"""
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
    """为模板渲染准备单条 Entry 的上下文数据"""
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