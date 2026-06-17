# app/services/search_service.py
# 搜索服务：混合搜索（LIKE + FTS5）+ 多维度过滤
#
# 搜索范围：title, content, location_name, mood, tag_names
# 过滤条件：entry_type, tag
# 中文搜索：使用 LIKE 全文匹配（FTS5 中文分词不可靠）
# 英文搜索：使用 FTS5 按相关度排序

import jieba
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List, Tuple

from app.models.entry import Entry

jieba.initialize()


def _has_chinese(text: str) -> bool:
    """检查字符串是否包含中文字符"""
    return any('\u4e00' <= c <= '\u9fff' for c in text)


def search_entries(
    db: Session,
    query: str = "",
    entry_type: str | None = None,
    tag: str | None = None,
    page: int = 1,
    page_size: int = 20
) -> Tuple[List[Entry], int, bool]:
    """
    搜索记录。
    - 包含中文的搜索：LIKE 全文匹配（title + content + location_name + mood + tag）
    - 纯英文搜索：FTS5 按相关度排序
    - 可叠加 entry_type 和 tag 过滤
    """
    q = query.strip()

    # 构建基础查询
    if q:
        if _has_chinese(q):
            # 中文搜索：LIKE 全文匹配，搜索范围覆盖所有字段
            like_filter = text("""
                (
                    title LIKE :q
                    OR content LIKE :q
                    OR location_name LIKE :q
                    OR mood LIKE :q
                    OR id IN (
                        SELECT et.entry_id FROM entry_tags et
                        JOIN tag t ON t.id = et.tag_id
                        WHERE t.name LIKE :q
                    )
                )
            """)
            base_query = db.query(Entry).filter(like_filter).params(q=f"%{q}%")
        else:
            # 英文搜索：FTS5 按相关度排序
            match_expr = _compile_english_query(q)
            if not match_expr:
                return [], 0, False
            fts_sql = text("""
                SELECT rowid FROM entry_fts
                WHERE entry_fts MATCH :match_expr
                ORDER BY bm25(entry_fts) ASC
            """)
            rowids = [r[0] for r in db.execute(fts_sql, {"match_expr": match_expr}).fetchall()]
            if not rowids:
                return [], 0, False
            base_query = db.query(Entry).filter(Entry.id.in_(rowids))
    else:
        # 无搜索词，只应用过滤
        base_query = db.query(Entry)

    # 按 entry_type 过滤
    if entry_type:
        base_query = base_query.filter(Entry.entry_type == entry_type)

    # 按 tag 过滤
    if tag:
        from app.models.tag import Tag
        base_query = base_query.join(Entry.tags).filter(Tag.name == tag)

    # 分页
    offset = max(0, page - 1) * page_size
    total = base_query.count()
    entries = base_query.order_by(Entry.created_at.desc()).offset(offset).limit(page_size).all()
    has_more = (offset + len(entries)) < total

    return entries, total, has_more


def _compile_english_query(raw: str) -> str:
    """将英文搜索词编译为 FTS5 MATCH 表达式"""
    if not raw:
        return ""
    tokens = [t for t in jieba.lcut(raw) if t.strip()]
    if not tokens:
        return ""
    # 每个 token 用前缀匹配
    return " ".join('"' + t.replace('"', '""') + '*"' for t in tokens)
