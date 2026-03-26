from collections.abc import Generator

from pymongo import MongoClient
from pymongo.database import Database

from app.core.config import settings


mongo_client = MongoClient(settings.MONGODB_URL)


def get_db() -> Generator[Database, None, None]:
    yield mongo_client[settings.MONGODB_DB]
