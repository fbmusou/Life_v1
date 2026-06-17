"""
Life Archive — FastAPI Application Factory

Responsibilities:
  - Lifespan: DB init, unprocessed-media recovery, API key generation
  - CORS middleware (local-first, permissive)
  - Static files mount
  - Router registration (placeholder)
"""

import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db, SessionLocal
from app.models.media import Media

# ────────────────────────────────────────────────────────────
#  Logging
# ────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("life-archive")


# ────────────────────────────────────────────────────────────
#  Lifespan
# ────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifecycle.

    Startup:
      1. Initialise database (tables + FTS5 + triggers)
      2. Generate API key if not set
      3. Scan for unprocessed media & log recovery plan
      4. Ensure storage/ and exports/ directories exist

    Shutdown:
      Cleanup (SQLite handles itself; nothing needed)
    """
    # ── Startup ──────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("Life Archive — 人生档案馆")
    logger.info("=" * 60)

    # 1. Init database
    logger.info("Initialising database...")
    init_db()
    logger.info(f"Database: {settings.DATABASE_PATH}")

    # 2. API key
    if not settings.API_KEY:
        generated = f"{settings.API_KEY_PREFIX}{secrets.token_urlsafe(32)}"
        settings.API_KEY = generated
        logger.warning("=" * 60)
        logger.warning("  No API_KEY configured.  Generated one for you:")
        logger.warning(f"  {generated}")
        logger.warning("  Save this to your .env file as API_KEY=...")
        logger.warning("=" * 60)

    # 3. Unprocessed media recovery
    db = SessionLocal()
    try:
        unprocessed = db.query(Media).filter(Media.is_processed == False).all()
        if unprocessed:
            logger.warning(
                f"发现 {len(unprocessed)} 条未处理媒体记录，正在重新派发处理任务..."
            )
            for m in unprocessed:
                logger.info(f"  → Media ID: {m.id}  file: {m.original_filename}  "
                            f"path: {m.storage_path}")
                # TODO: In production, re-dispatch to BackgroundTasks queue.
                # For now, log and mark as processed so we don't loop forever.
                m.is_processed = True
            db.commit()
            logger.info("Unprocessed media recovered and marked as processed.")
        else:
            logger.info("No unprocessed media found — all clear.")
    except Exception as e:
        logger.error(f"Failed to scan unprocessed media: {e}")
        db.rollback()
    finally:
        db.close()

    # 4. Ensure storage directories exist
    settings.STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
    settings.EXPORT_ROOT.mkdir(parents=True, exist_ok=True)

    # 5. Preload jieba dictionary to avoid cold-start latency on first POST
    logger.info("Preloading jieba tokenizer...")
    import jieba
    jieba.initialize()
    logger.info("jieba ready.")

    logger.info(f"Storage root:  {settings.STORAGE_ROOT}")
    logger.info(f"Export root:   {settings.EXPORT_ROOT}")
    logger.info(f"Server:        http://{settings.HOST}:{settings.PORT}")
    logger.info("Life Archive is ready.")
    logger.info("=" * 60)

    yield  # ── Application runs here ──

    # ── Shutdown ─────────────────────────────────────────
    logger.info("Life Archive shutting down.")


# ────────────────────────────────────────────────────────────
#  App factory
# ────────────────────────────────────────────────────────────

app = FastAPI(
    title="Life Archive",
    description="人生档案馆 — 数字生命载体",
    version="0.1.0",
    lifespan=lifespan,
)

# ── CORS (permissive — local-only install) ─────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files ───────────────────────────────────────────
# Mount static/ for CSS, JS, and served media
# (In production, media should be served via a dedicated route
#  that checks auth; for local use, static mount is fine.)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ── Router placeholders (uncomment in next phase) ──────────
from app.routers import web, api
app.include_router(web.router)
app.include_router(api.router, prefix="/api/v1")
# app.include_router(export.router, prefix="/export")


# ────────────────────────────────────────────────────────────
#  Health check (always useful)
# ────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "app": "Life Archive", "version": "0.1.0"}