import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ServerSelectionTimeoutError

from app.core.config import settings

logger = logging.getLogger(__name__)

mongo_client: AsyncIOMotorClient | None = None
database: AsyncIOMotorDatabase | None = None


async def connect_to_mongo() -> None:
    global mongo_client, database
    try:
        logger.info(f"Connecting to MongoDB at {settings.mongo_uri}")
        mongo_client = AsyncIOMotorClient(
            settings.mongo_uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
        )
        database = mongo_client[settings.mongo_db_name]
        await database.command("ping")
        logger.info(f"Successfully connected to MongoDB database: {settings.mongo_db_name}")
    except ServerSelectionTimeoutError as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        logger.error(f"Please ensure MongoDB is running at {settings.mongo_uri}")
        raise RuntimeError(
            f"MongoDB connection failed. Ensure MongoDB is running at {settings.mongo_uri}"
        ) from e
    except Exception as e:
        logger.error(f"Unexpected error connecting to MongoDB: {e}")
        raise RuntimeError(f"Failed to initialize database connection: {e}") from e


async def disconnect_mongo() -> None:
    global mongo_client, database
    if mongo_client:
        mongo_client.close()
    mongo_client = None
    database = None


def get_database() -> AsyncIOMotorDatabase:
    if database is None:
        raise RuntimeError("Database connection is not initialized.")
    return database


async def create_indexes() -> None:
    db = get_database()
    await db.users.create_index("email", unique=True)
    await db.employees.create_index("user_id", unique=True)
    await db.employees.create_index("manager_id")
    await db.records.create_index("employee_id")
    await db.records.create_index("type")
    await db.records.create_index("status")
    await db.records.create_index("date")
    await db.records.create_index("from_date")
    await db.records.create_index("to_date")
