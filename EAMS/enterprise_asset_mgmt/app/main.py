from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.database.session import mongo_session
from app.middleware.exception_handler import register_exception_handlers
from app.middleware.logging import LoggingMiddleware
from app.routers.auth_router import router as auth_router
from app.routers.employee_router import router as employee_router
from app.routers.itadmin_router import router as itadmin_router
from app.routers.manager_router import router as manager_router
from app.routers.superadmin_router import router as superadmin_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.testing:
        mongo_session.connect()
    yield
    if not settings.testing:
        mongo_session.close()

app = FastAPI(title=settings.app_name, debug=settings.app_debug, lifespan=lifespan)
app.add_middleware(LoggingMiddleware)
register_exception_handlers(app)

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(superadmin_router)
app.include_router(itadmin_router)
app.include_router(manager_router)
app.include_router(employee_router)
