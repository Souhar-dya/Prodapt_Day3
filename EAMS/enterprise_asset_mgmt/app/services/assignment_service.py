from fastapi import HTTPException, status
from pymongo.database import Database

from app.database.base import utcnow
from app.repositories.asset_repo import AssetRepository
from app.repositories.assignment_repo import AssignmentRepository


class AssignmentService:
    def __init__(self, db: Database, asset_repo: AssetRepository, assignment_repo: AssignmentRepository):
        self.db = db
        self.asset_repo = asset_repo
        self.assignment_repo = assignment_repo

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

    def assign_asset(self, actor_id: str, asset_id: str, user_id: str) -> dict:
        asset = self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
        if asset["status"] != "AVAILABLE":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Asset is not available")

        existing = self.assignment_repo.get_active_by_asset(asset_id)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Asset already assigned")

        assignment = self.assignment_repo.create(
            {
                "asset_id": asset_id,
                "user_id": user_id,
                "assigned_date": utcnow(),
                "returned_date": None,
                "condition_on_return": None,
            }
        )
        self.asset_repo.update(asset_id, {"status": "ASSIGNED"})
        self.db.asset_history.insert_one(
            {
                "asset_id": asset_id,
                "event": "ASSIGNED",
                "metadata": {"user_id": user_id, "assignment_id": assignment["id"]},
                "created_at": utcnow(),
            }
        )
        self._audit(actor_id, "ASSET_ASSIGNED", "assignment", assignment["id"], {"asset_id": asset_id, "user_id": user_id})
        return assignment

    def return_asset(self, actor_id: str, assignment_id: str, condition_on_return: str) -> dict:
        assignment = self.assignment_repo.get_by_id(assignment_id)
        if not assignment or not assignment["is_active"]:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active assignment not found")

        returned = self.assignment_repo.return_asset(assignment_id, condition_on_return)
        self.asset_repo.update(assignment["asset_id"], {"status": "AVAILABLE"})
        self.db.asset_history.insert_one(
            {
                "asset_id": assignment["asset_id"],
                "event": "RETURNED",
                "metadata": {"assignment_id": assignment_id, "condition_on_return": condition_on_return},
                "created_at": utcnow(),
            }
        )
        self._audit(actor_id, "ASSET_RETURNED", "assignment", assignment_id, {"asset_id": assignment["asset_id"]})
        return returned
