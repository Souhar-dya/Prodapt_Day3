import warnings

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.core.database import connect_to_mongo, create_indexes, disconnect_mongo, get_database
from app.main import app


warnings.filterwarnings(
    "ignore",
    message=r"Accessing argon2.__version__ is deprecated.*",
    category=DeprecationWarning,
    module=r"passlib\.handlers\.argon2",
)


@pytest_asyncio.fixture(autouse=True)
async def clean_collections():
    await connect_to_mongo()
    await create_indexes()
    db = get_database()
    await db.users.delete_many({})
    await db.employees.delete_many({})
    await db.records.delete_many({})
    yield
    await db.users.delete_many({})
    await db.employees.delete_many({})
    await db.records.delete_many({})
    await disconnect_mongo()


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client
