from typing import Any

from pymongo.database import Database

from app.database.base import parse_object_id, serialize_document, serialize_documents, utcnow


class DepartmentRepository:
    def __init__(self, db: Database):
        self.collection = db.departments

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        payload["created_at"] = utcnow()
        payload["updated_at"] = utcnow()
        payload["is_deleted"] = False
        result = self.collection.insert_one(payload)
        return self.get_by_id(str(result.inserted_id))

    def get_by_id(self, department_id: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"_id": parse_object_id(department_id), "is_deleted": {"$ne": True}}))

    def list_all(self) -> list[dict[str, Any]]:
        docs = list(self.collection.find({"is_deleted": {"$ne": True}}).sort("name", 1))
        return serialize_documents(docs)
