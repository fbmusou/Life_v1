"""Life Archive — Router layer exports."""

from app.routers.web import router as web_router
from app.routers.api import router as api_router

__all__ = ["web_router", "api_router"]