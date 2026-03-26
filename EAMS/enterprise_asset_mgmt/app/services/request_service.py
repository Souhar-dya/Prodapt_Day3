from fastapi import HTTPException, status
from pymongo.database import Database

from app.database.base import utcnow
from app.repositories.asset_repo import AssetRepository
from app.repositories.assignment_repo import AssignmentRepository
from app.repositories.request_repo import RequestRepository
from app.services.assignment_service import AssignmentService


class RequestService:
    def __init__(
        self,
        db: Database,
        request_repo: RequestRepository,
        asset_repo: AssetRepository,
        assignment_repo: AssignmentRepository,
    ):
        self.db = db
        self.request_repo = request_repo
        self.asset_repo = asset_repo
        self.assignment_repo = assignment_repo
        self.assignment_service = AssignmentService(db, asset_repo, assignment_repo)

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

    def create_request(self, employee_id: str, asset_type: str, reason: str) -> dict:
        request = self.request_repo.create(
            {
                "employee_id": employee_id,
                "asset_type": asset_type,
                "reason": reason,
                "status": "PENDING",
                "approved_by": None,
            }
        )
        self._audit(employee_id, "REQUEST_CREATED", "asset_request", request["id"], {"asset_type": asset_type})
        return request

    def list_my_requests(self, employee_id: str) -> list[dict]:
        return self.request_repo.list_by_employee(employee_id)

    def review_request(self, reviewer_id: str, request_id: str, decision: str) -> dict:
        request = self.request_repo.get_by_id(request_id)
        if not request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
        if request["status"] != "PENDING":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request already processed")

        if decision == "REJECTED":
            updated = self.request_repo.update_status(request_id, {"status": "REJECTED", "approved_by": reviewer_id})
            self._audit(reviewer_id, "REQUEST_REJECTED", "asset_request", request_id, {})
            return updated

        available_asset = self.asset_repo.find_available_by_type(request["asset_type"])
        if not available_asset:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No available asset to auto-assign")

        self.assignment_service.assign_asset(
            actor_id=reviewer_id,
            asset_id=available_asset["id"],
            user_id=request["employee_id"],
        )
        updated = self.request_repo.update_status(request_id, {"status": "APPROVED", "approved_by": reviewer_id})
        self._audit(
            reviewer_id,
            "REQUEST_APPROVED",
            "asset_request",
            request_id,
            {"asset_id": available_asset["id"]},
        )
        return updated
