from pymongo import MongoClient
from pymongo.database import Database

from app.core.config import settings


class MongoSession:
    def __init__(self) -> None:
        self._client: MongoClient | None = None
        self._db: Database | None = None

    def connect(self) -> None:
        if self._client and self._db:
            return
        self._client = MongoClient(settings.mongodb_url)
        self._db = self._client[settings.mongodb_db]

    def close(self) -> None:
        if self._client:
            self._client.close()
        self._client = None
        self._db = None

    def get_db(self) -> Database:
        if self._db is None:
            self.connect()
        return self._db


mongo_session = MongoSession()


def get_db() -> Database:
    return mongo_session.get_db()
