"""
Life Archive — FTS5 Search Indexing & Triggers
动态生成的触发器：保障多维度数据（书籍、影视、人物等）修改时，
能够实时同步到 FTS5 虚拟表，解决“改了查不到”的 Bug。
"""
import logging
from sqlalchemy import text
from sqlalchemy.engine import Engine

logger = logging.getLogger("life-archive")

# ── 1. FTS5 虚拟表建表语句 ──
FTS5_CREATE = """
CREATE VIRTUAL TABLE IF NOT EXISTS entry_fts USING fts5(
    title,
    content,
    location_name,
    tag_names,
    dimension_title,
    dimension_detail,
    content='entry',
    content_rowid='id',
    tokenize='unicode61'
);
"""

# ── 2. 核心表 (entry / entry_tags) 的触发器 ──
CORE_TRIGGERS = [
    # Entry 新增
    "CREATE TRIGGER IF NOT EXISTS trg_entry_fts_insert AFTER INSERT ON entry BEGIN INSERT INTO entry_fts(rowid, title, content, location_name, tag_names, dimension_title, dimension_detail) VALUES (NEW.id, NEW.title, NEW.content_fts, NEW.location_name, '', '', ''); END;",
    # Entry 更新
    "CREATE TRIGGER IF NOT EXISTS trg_entry_fts_update AFTER UPDATE ON entry BEGIN UPDATE entry_fts SET title = NEW.title, content = NEW.content_fts, location_name = NEW.location_name WHERE rowid = NEW.id; END;",
    # Entry 删除
    "CREATE TRIGGER IF NOT EXISTS trg_entry_fts_delete AFTER DELETE ON entry BEGIN DELETE FROM entry_fts WHERE rowid = OLD.id; END;",
    # Tag 关联添加
    "CREATE TRIGGER IF NOT EXISTS trg_entry_tags_fts_insert AFTER INSERT ON entry_tags BEGIN UPDATE entry_fts SET tag_names = (SELECT GROUP_CONCAT(t.name, ' ') FROM entry_tags et JOIN tag t ON t.id = et.tag_id WHERE et.entry_id = NEW.entry_id) WHERE rowid = NEW.entry_id; END;",
    # Tag 关联移除
    "CREATE TRIGGER IF NOT EXISTS trg_entry_tags_fts_delete AFTER DELETE ON entry_tags BEGIN UPDATE entry_fts SET tag_names = (SELECT GROUP_CONCAT(t.name, ' ') FROM entry_tags et JOIN tag t ON t.id = et.tag_id WHERE et.entry_id = OLD.entry_id) WHERE rowid = OLD.entry_id; END;"
]

# ── 3. 维度表的映射配置 ──
# 格式： "表名": ("主标题列", "详情/副标题列")
# 作用：将各维度的散落字段映射到 FTS5 的统一搜索列中
DIMENSION_MAPPINGS = {
    "book": ("title", "author"),
    "movie_show": ("title", "director"),
    "music_track": ("song_title", "artist"),
    "music_concert": ("artist", "venue"),
    "job": ("company", "title"),
    "expense": ("category", "description"),
    "trip": ("name", "destination"),
    "person": ("name", "description"),
    "goal": ("title", "category"),
    "habit": ("name", "''"),  # 没有次要描述的用空字符串代替
    "time_capsule": ("title", "label"),
    "home_move": ("address", "description"),
    "home_item": ("name", "category"),
    "skill": ("name", "category"),
    "checkup": ("test_name", "hospital"),
}

def _generate_dimension_triggers() -> list[str]:
    """通过代码动态生成所有 15 个维度表的同步触发器"""
    triggers = []
    for table, (t_col, d_col) in DIMENSION_MAPPINGS.items():
        # 处理空字符串字面量
        t_sql = f"NEW.{t_col}" if t_col != "''" else "''"
        d_sql = f"NEW.{d_col}" if d_col != "''" else "''"
        
        # AFTER INSERT 触发器 (维度表附加到 entry 时)
        triggers.append(f"""
        CREATE TRIGGER IF NOT EXISTS trg_{table}_fts_insert AFTER INSERT ON {table}
        BEGIN
            UPDATE entry_fts 
            SET dimension_title = IFNULL({t_sql}, ''), 
                dimension_detail = IFNULL({d_sql}, '')
            WHERE rowid = NEW.entry_id;
        END;
        """)
        
        # AFTER UPDATE 触发器 (维度表字段更新时)
        triggers.append(f"""
        CREATE TRIGGER IF NOT EXISTS trg_{table}_fts_update AFTER UPDATE ON {table}
        BEGIN
            UPDATE entry_fts 
            SET dimension_title = IFNULL({t_sql}, ''), 
                dimension_detail = IFNULL({d_sql}, '')
            WHERE rowid = NEW.entry_id;
        END;
        """)
    return triggers

def create_fts5_tables(engine: Engine):
    """应用启动时执行，挂载所有的引擎与触发器"""
    with engine.begin() as conn:
        # 1. 创建虚拟表
        conn.execute(text(FTS5_CREATE))
        
        # 2. 挂载核心表触发器
        for sql in CORE_TRIGGERS:
            conn.execute(text(sql))
            
        # 3. 动态生成并挂载所有维度表触发器
        dimension_triggers = _generate_dimension_triggers()
        for sql in dimension_triggers:
            try:
                conn.execute(text(sql))
            except Exception as e:
                # 捕获可能因为某些表还没创建导致的失败
                logger.warning(f"Failed to create FTS trigger for table (it may not exist yet): {e}")

def _fts_dimension_update_sql() -> str:
    """为兼容 app/database.py 的调用逻辑保留的占位函数"""
    return "SELECT 1;"