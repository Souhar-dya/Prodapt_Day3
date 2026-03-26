from typing import Any

from pymongo.database import Database

from app.database.base import parse_object_id, serialize_document, serialize_documents, utcnow


class AssignmentRepository:
    def __init__(self, db: Database):
        self.collection = db.asset_assignments

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        payload["created_at"] = utcnow()
        payload["updated_at"] = utcnow()
        payload["is_active"] = True
        payload["is_deleted"] = False
        result = self.collection.insert_one(payload)
        return self.get_by_id(str(result.inserted_id))

    def get_by_id(self, assignment_id: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"_id": parse_object_id(assignment_id), "is_deleted": {"$ne": True}}))

    def get_active_by_asset(self, asset_id: str) -> dict[str, Any] | None:
        doc = self.collection.find_one(
            {"asset_id": asset_id, "is_active": True, "is_deleted": {"$ne": True}},
            sort=[("assigned_date", -1)],
        )
        return serialize_document(doc)

    def list_active_by_user(self, user_id: str) -> list[dict[str, Any]]:
        docs = list(self.collection.find({"user_id": user_id, "is_active": True, "is_deleted": {"$ne": True}}))
        return serialize_documents(docs)

    def return_asset(self, assignment_id: str, condition_on_return: str) -> dict[str, Any] | None:
        self.collection.update_one(
            {"_id": parse_object_id(assignment_id), "is_deleted": {"$ne": True}},
            {
                "$set": {
                    "is_active": False,
                    "returned_date": utcnow(),
                    "condition_on_return": condition_on_return,
                    "updated_at": utcnow(),
                }
            },
        )
        return self.get_by_id(assignment_id)
