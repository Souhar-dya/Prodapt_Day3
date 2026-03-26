from bson import ObjectId

from app.core.database import get_database


def _to_dict(document: dict | None) -> dict | None:
    if document is None:
        return None
    document["_id"] = str(document["_id"])
    return document


class EmployeeRepository:
    @property
    def collection(self):
        return get_database().employees

    async def create(self, payload: dict) -> dict:
        result = await self.collection.insert_one(payload)
        return await self.get_by_id(str(result.inserted_id))

    async def get_by_user_id(self, user_id: str) -> dict | None:
        document = await self.collection.find_one({"user_id": user_id})
        return _to_dict(document)

    async def get_by_id(self, employee_id: str) -> dict | None:
        if not ObjectId.is_valid(employee_id):
            return None
        document = await self.collection.find_one({"_id": ObjectId(employee_id)})
        return _to_dict(document)

    async def update(self, employee_id: str, payload: dict) -> dict | None:
        if not ObjectId.is_valid(employee_id):
            return None
        await self.collection.update_one(
            {"_id": ObjectId(employee_id)},
            {"$set": payload},
        )
        return await self.get_by_id(employee_id)

    async def list_all(self) -> list[dict]:
        cursor = self.collection.find()
        return [_to_dict(document) async for document in cursor]

    async def list_by_manager(self, manager_id: str) -> list[dict]:
        cursor = self.collection.find({"manager_id": manager_id})
        return [_to_dict(document) async for document in cursor]

    async def delete(self, employee_id: str) -> bool:
        if not ObjectId.is_valid(employee_id):
            return False
        result = await self.collection.delete_one({"_id": ObjectId(employee_id)})
        return result.deleted_count > 0
