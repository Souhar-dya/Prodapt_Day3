from fastapi import HTTPException, status
from pymongo.database import Database

from app.core.pagination import build_pagination_meta
from app.database.base import utcnow
from app.repositories.asset_repo import AssetRepository


class AssetService:
    def __init__(self, db: Database, asset_repo: AssetRepository):
        self.db = db
        self.asset_repo = asset_repo

    def _audit(self, actor_id: str, action: str, entity: str, entity_id: str, details: dict | None = None) -> None:
        self.db.audit_logs.insert_one(
            {
                "actor_id": actor_id,
                "action": action,
                "entity": entity,
                "entity_id": entity_id,
                "details": details or {},
                "created_at": utcnow(),
            }
        )

    def _history(self, asset_id: str, event: str, metadata: dict | None = None) -> None:
        self.db.asset_history.insert_one(
            {
                "asset_id": asset_id,
                "event": event,
                "metadata": metadata or {},
                "created_at": utcnow(),
            }
        )

    def create_asset(self, actor_id: str, payload: dict) -> dict:
        if self.asset_repo.get_by_asset_tag(payload["asset_tag"]):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Asset tag already exists")

        payload["status"] = payload.get("status", "AVAILABLE")
        asset = self.asset_repo.create(payload)
        self._audit(actor_id, "ASSET_CREATED", "asset", asset["id"], {"asset_tag": asset["asset_tag"]})
        self._history(asset["id"], "CREATED", {"status": asset["status"]})
        return asset

    def update_asset(self, actor_id: str, asset_id: str, payload: dict) -> dict:
        asset = self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        updated = self.asset_repo.update(asset_id, payload)
        self._audit(actor_id, "ASSET_UPDATED", "asset", asset_id, payload)
        if payload.get("status"):
            self._history(asset_id, "STATUS_CHANGED", {"status": payload["status"]})
            if payload["status"] == "MAINTENANCE":
                self.db.maintenance_logs.insert_one(
                    {
                        "asset_id": asset_id,
                        "status": "OPEN",
                        "notes": "Moved to maintenance",
                        "created_at": utcnow(),
                    }
                )
        return updated

    def list_assets(
        self,
        page: int,
        size: int,
        status: str | None,
        search: str | None,
        sort_by: str,
        order: str,
        department_id: str | None = None,
    ) -> dict:
        items, total = self.asset_repo.list_paginated(
            page=page,
            size=size,
            status=status,
            search=search,
            sort_by=sort_by,
            order=order,
            department_id=department_id,
        )
        return {"items": items, **build_pagination_meta(total, page, size)}
