from fastapi import APIRouter

from app.api.routes.admin import router as admin_router
from app.api.routes.auth import router as auth_router
from app.api.routes.employees import router as employee_router
from app.api.routes.records import router as record_router
from app.core.config import settings


api_router = APIRouter(prefix=settings.api_v1_prefix)
api_router.include_router(auth_router)
api_router.include_router(employee_router)
api_router.include_router(record_router)
api_router.include_router(admin_router)
