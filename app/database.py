"""
Life Archive — Database layer

Responsibilities:
  1. SQLAlchemy engine & session factory (single SQLite file)
  2. FTS5 virtual table creation + sync triggers
  3. init_db() entry point called from FastAPI lifespan
  4. get_db() dependency for route handlers
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import Engine

from app.config import settings

# ────────────────────────────────────────────────────────────
#  Engine (single-writer-safe SQLite via WAL mode)
# ────────────────────────────────────────────────────────────
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={
        "check_same_thread": False,  # FastAPI uses multiple threads
    },
    # SQLite optimisations
    pool_pre_ping=True,
    echo=False,
)


@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable WAL mode + foreign keys on every connection."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA foreign_keys=ON;")
    cursor.execute("PRAGMA busy_timeout=5000;")
    cursor.close()


# ────────────────────────────────────────────────────────────
#  Session & declarative base
# ────────────────────────────────────────────────────────────
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def init_db():
    """
    Initialise the database for application startup.
    Creates data directory, runs migrations, and setups FTS5.
    """
    import os
    import logging
    logger = logging.getLogger("life-archive")
    
    # Ensure the data directory exists
    settings.DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # Import models so Base.metadata knows about them
    import app.models  # noqa: F401

    # 【变更说明】：废弃 Base.metadata.create_all()
    # 采用 Alembic 在代码层级自动执行 `alembic upgrade head`
    try:
        from alembic.config import Config
        from alembic import command
        
        if os.path.exists("alembic.ini"):
            logger.info("Checking database migrations...")
            alembic_cfg = Config("alembic.ini")
            alembic_cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
            # 自动升级到最新版本
            command.upgrade(alembic_cfg, "head")
        else:
            logger.warning("alembic.ini not found! Skipping database migrations.")
    except Exception as e:
        logger.error(f"Failed to auto-upgrade database schemas: {e}")

    # Create FTS5 virtual table + triggers
    from app.models.fts import create_fts5_tables
    create_fts5_tables(engine)

    # Rebuild FTS5 index to include new dimension columns
    from app.models.fts import _fts_dimension_update_sql
    _rebuild_fts_index(engine)


def _rebuild_fts_index(engine: Engine) -> None:
    """Rebuild the FTS5 index to include dimension_title/dimension_detail columns.

    FTS5 virtual tables cannot be altered, so we need to:
    1. Drop the old entry_fts table (if corrupted, force drop)
    2. Recreate it with the new schema
    3. Re-index all entries
    """
    from app.models.fts import FTS5_CREATE, _ALL_TRIGGERS, _fts_dimension_update_sql
    from sqlalchemy import text

    with engine.connect() as conn:
        # Always rebuild FTS5 if schema changed (simpler and safer)
        # Check if entry_fts exists
        result = conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='entry_fts'"
        )).fetchone()

        if result is None:
            # New database, nothing to migrate
            return

        # Save existing FTS5 data
        try:
            rows = conn.execute(text(
                "SELECT rowid, title, content, location_name, tag_names FROM entry_fts"
            )).fetchall()
        except Exception:
            rows = []

        # Drop old FTS5 table and triggers (force drop, ignore errors)
        try:
            conn.execute(text("DROP TABLE IF EXISTS entry_fts"))
        except Exception:
            pass
        for trigger_name in [
            "trg_entry_fts_insert", "trg_entry_fts_update",
            "trg_entry_fts_delete", "trg_entry_tags_fts_insert",
            "trg_entry_tags_fts_delete",
        ]:
            try:
                conn.execute(text(f"DROP TRIGGER IF EXISTS {trigger_name}"))
            except Exception:
                pass

        conn.commit()

        # Recreate with new schema
        conn.execute(text(FTS5_CREATE))
        for trigger_sql in _ALL_TRIGGERS:
            conn.execute(text(trigger_sql))

        # Restore data
        for row in rows:
            rowid, title, content, location_name, tag_names = row
            conn.execute(text("""
                INSERT INTO entry_fts(rowid, title, content, location_name, tag_names, dimension_title, dimension_detail)
                VALUES (:rowid, :title, :content, :loc, :tags, '', '')
            """), {
                "rowid": rowid,
                "title": title,
                "content": content,
                "loc": location_name,
                "tags": tag_names,
            })

        conn.commit()

        # Update dimension_title/detail for all dimension-type entries
        try:
            dim_sql = _fts_dimension_update_sql()
            conn.execute(text(dim_sql))
            conn.commit()
        except Exception:
            # If dimension tables don't exist yet (shouldn't happen), skip
            pass


def get_db():
    """
    FastAPI dependency: yields a SQLAlchemy session per request.

    Usage:
        @router.get("/")
        def timeline(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()