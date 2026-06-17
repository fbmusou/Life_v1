"""
Life Archive — Central Configuration (Pydantic Settings)

All magic values live here. Environment variables (.env) override defaults.
"""

from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ──────────────────────────────────────────────
    #  Project root & paths
    # ──────────────────────────────────────────────
    PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

    # Database (SQLite single-file)
    DATABASE_DIR: Path = PROJECT_ROOT / "data"
    DATABASE_NAME: str = "life_archive.db"

    @property
    def DATABASE_PATH(self) -> Path:
        return self.DATABASE_DIR / self.DATABASE_NAME

    @property
    def DATABASE_URL(self) -> str:
        # SQLite needs absolute path on Windows for SQLAlchemy
        return f"sqlite:///{self.DATABASE_PATH.as_posix()}"

    # Media storage (YYYY/MM/DD tree)
    STORAGE_ROOT: Path = PROJECT_ROOT / "storage"

    # Export output
    EXPORT_ROOT: Path = PROJECT_ROOT / "exports"

    # ──────────────────────────────────────────────
    #  Media upload & processing
    # ──────────────────────────────────────────────
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100 MB
    ALLOWED_MIME_TYPES: list[str] = [
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/heic",
        "image/heif",
        "video/mp4",
        "video/quicktime",
        "audio/mpeg",
        "audio/mp4",
        "audio/wav",
        "application/pdf",
    ]
    THUMBNAIL_WIDTH: int = 512               # px
    THUMBNAIL_QUALITY: int = 80              # webp
    THUMBNAIL_FORMAT: str = "webp"

    # ──────────────────────────────────────────────
    #  API authentication (lightweight token)
    # ──────────────────────────────────────────────
    API_KEY: str = ""                         # empty = auto-generate on first run
    API_KEY_PREFIX: str = "lf_"               # Life Archive prefix
    API_KEY_HEADER: str = "X-API-Key"

    # ──────────────────────────────────────────────
    #  Full-text search (FTS5)
    # ──────────────────────────────────────────────
    FTS5_PREFIX_LENGTH: str = "2,3"           # Chinese bigram + trigram prefix
    SEARCH_SNIPPET_LENGTH: int = 40           # chars for snippet()
    SEARCH_PAGE_SIZE: int = 20                # results per page
    TIMELINE_PAGE_SIZE: int = 20              # entries per timeline page

    # ──────────────────────────────────────────────
    #  Server
    # ──────────────────────────────────────────────
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    RELOAD: bool = True

    # ──────────────────────────────────────────────
    #  Pydantic model config
    # ──────────────────────────────────────────────
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()