"""
Life Archive — Web Router Aggregator
"""
from fastapi import APIRouter

# 引入被拆分开的领域模块
from app.routers import web_core, web_dimensions, web_stats

router = APIRouter()

# 无缝挂载所有的路由（对外表现等同于没拆分一样）
router.include_router(web_core.router)
router.include_router(web_dimensions.router)
router.include_router(web_stats.router)