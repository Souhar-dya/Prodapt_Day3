from bson import ObjectId

from app.core.database import get_database


def _to_dict(document: dict | None) -> dict | None:
    if document is None:
        return None
    document["_id"] = str(document["_id"])
    return document


class UserRepository:
    @property
    def collection(self):
        return get_database().users

    async def create(self, payload: dict) -> dict:
        result = await self.collection.insert_one(payload)
        return await self.get_by_id(str(result.inserted_id))

    async def get_by_email(self, email: str) -> dict | None:
        document = await self.collection.find_one({"email": email})
        return _to_dict(document)

    async def get_by_id(self, user_id: str) -> dict | None:
        if not ObjectId.is_valid(user_id):
            return None
        document = await self.collection.find_one({"_id": ObjectId(user_id)})
        return _to_dict(document)

    async def delete(self, user_id: str) -> bool:
        if not ObjectId.is_valid(user_id):
            return False
        result = await self.collection.delete_one({"_id": ObjectId(user_id)})
        return result.deleted_count > 0
