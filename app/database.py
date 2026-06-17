"""
Life Archive — Database layer
"""
import logging
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

logger = logging.getLogger("life-archive")

# ── 1. 引擎配置 (支持并发与 WAL 模式) ──
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
    echo=False,
)

@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA foreign_keys=ON;")
    cursor.execute("PRAGMA busy_timeout=5000;")
    cursor.close()

# ── 2. 会话工厂与基类 ──
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ── 3. 初始化入口 (生命周期调用) ──
def init_db():
    import os
    settings.DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    import app.models  # noqa: F401 (确保模型被加载)

    # 【核心1】：执行 Alembic 自动迁移
    try:
        from alembic.config import Config
        from alembic import command
        if os.path.exists("alembic.ini"):
            logger.info("Checking database migrations...")
            alembic_cfg = Config("alembic.ini")
            alembic_cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
            command.upgrade(alembic_cfg, "head")
        else:
            logger.warning("alembic.ini not found! Skipping database migrations.")
    except Exception as e:
        logger.error(f"Failed to auto-upgrade database schemas: {e}")

    # 【核心2】：动态挂载 FTS5 全文搜索引擎与 30+ 个监听触发器
    from app.models.fts import create_fts5_tables
    create_fts5_tables(engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()