from typing import Any

from pymongo.database import Database

from app.core.pagination import build_asset_query, parse_sort
from app.database.base import parse_object_id, serialize_document, serialize_documents, utcnow


class AssetRepository:
    def __init__(self, db: Database):
        self.collection = db.assets

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        payload["created_at"] = utcnow()
        payload["updated_at"] = utcnow()
        payload["is_deleted"] = False
        result = self.collection.insert_one(payload)
        return self.get_by_id(str(result.inserted_id))

    def get_by_id(self, asset_id: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"_id": parse_object_id(asset_id), "is_deleted": {"$ne": True}}))

    def get_by_asset_tag(self, asset_tag: str) -> dict[str, Any] | None:
        return serialize_document(self.collection.find_one({"asset_tag": asset_tag, "is_deleted": {"$ne": True}}))

    def update(self, asset_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        payload["updated_at"] = utcnow()
        self.collection.update_one(
            {"_id": parse_object_id(asset_id), "is_deleted": {"$ne": True}},
            {"$set": payload},
        )
        return self.get_by_id(asset_id)

    def list_paginated(
        self,
        page: int,
        size: int,
        status: str | None = None,
        search: str | None = None,
        sort_by: str = "created_at",
        order: str = "desc",
        department_id: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        query = build_asset_query(status=status, search=search, department_id=department_id)
        skip = (page - 1) * size
        total = self.collection.count_documents(query)
        docs = list(self.collection.find(query).sort(parse_sort(sort_by, order)).skip(skip).limit(size))
        return serialize_documents(docs), total

    def find_available_by_type(self, asset_type: str) -> dict[str, Any] | None:
        doc = self.collection.find_one(
            {
                "asset_type": asset_type,
                "status": "AVAILABLE",
                "is_deleted": {"$ne": True},
            },
            sort=[("created_at", 1)],
        )
        return serialize_document(doc)
