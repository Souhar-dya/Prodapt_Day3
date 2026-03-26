from typing import Any

from pymongo.database import Database

from app.database.base import parse_object_id, serialize_document, serialize_documents, utcnow


class RequestRepository:
    def __init__(self, db: Database):
        self.collection = db.asset_requests

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        payload["created_at"] = utcnow()
        payload["updated_at"] = utcnow()
        payload["is_deleted"] = False
        result = self.collection.insert_one(payload)
        return self.get_by_id(str(result.inserted_id))

    def get_by_id(self, request_id: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"_id": parse_object_id(request_id), "is_deleted": {"$ne": True}}))

    def list_by_employee(self, employee_id: str) -> list[dict[str, Any]]:
        docs = list(
            self.collection.find({"employee_id": employee_id, "is_deleted": {"$ne": True}}).sort("created_at", -1)
        )
        return serialize_documents(docs)

    def update_status(self, request_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        payload["updated_at"] = utcnow()
        self.collection.update_one(
            {"_id": parse_object_id(request_id), "is_deleted": {"$ne": True}},
            {"$set": payload},
        )
        return self.get_by_id(request_id)
