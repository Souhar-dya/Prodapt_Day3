from fastapi import FastAPI

from app.core.config import settings
from app.middleware.exception_handler import add_exception_handlers
from app.middleware.logging import RequestLoggingMiddleware
from app.routers.admin_router import router as admin_router
from app.routers.auth_router import router as auth_router
from app.routers.employee_router import router as employee_router
from app.routers.manager_router import router as manager_router


app = FastAPI(title=settings.APP_NAME)
app.add_middleware(RequestLoggingMiddleware)
add_exception_handlers(app)

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(manager_router)
app.include_router(employee_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
