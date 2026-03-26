from typing import Any

from pymongo.database import Database

from app.database.base import parse_object_id, serialize_document, serialize_documents, utcnow


class UserRepository:
    def __init__(self, db: Database):
        self.collection = db.users

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        payload["created_at"] = utcnow()
        payload["updated_at"] = utcnow()
        payload["is_deleted"] = False
        result = self.collection.insert_one(payload)
        return self.get_by_id(str(result.inserted_id))

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"email": email, "is_deleted": {"$ne": True}}))

    def get_by_id(self, user_id: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"_id": parse_object_id(user_id), "is_deleted": {"$ne": True}}))

    def list_all(self) -> list[dict[str, Any]]:
        docs = list(self.collection.find({"is_deleted": {"$ne": True}}).sort("created_at", -1))
        return serialize_documents(docs)

    def has_role(self, role: str) -> bool:
        return self.collection.count_documents({"role": role, "is_deleted": {"$ne": True}}) > 0

    def soft_delete(self, user_id: str) -> bool:
        result = self.collection.update_one(
            {"_id": parse_object_id(user_id), "is_deleted": {"$ne": True}},
            {"$set": {"is_deleted": True, "updated_at": utcnow()}},
        )
        return result.modified_count > 0
