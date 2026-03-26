import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.database import connect_to_mongo, create_indexes, disconnect_mongo
from app.exceptions.exception_handlers import register_exception_handlers
from app.middleware.logging import RequestLoggingMiddleware
from app.services.bootstrap_service import ensure_default_admin

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        await connect_to_mongo()
        await create_indexes()
        await ensure_default_admin()
        logger.info("Application startup completed successfully")
        yield
    except Exception as e:
        logger.error(f"Application startup failed: {e}")
        raise
    finally:
        await disconnect_mongo()
        logger.info("Application shutdown completed")


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(RequestLoggingMiddleware)
register_exception_handlers(app)
app.include_router(api_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
