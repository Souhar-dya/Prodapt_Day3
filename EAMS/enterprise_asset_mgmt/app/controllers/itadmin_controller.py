from pymongo.database import Database

from app.repositories.asset_repo import AssetRepository
from app.repositories.assignment_repo import AssignmentRepository
from app.repositories.request_repo import RequestRepository
from app.schemas.asset_schema import AssetCreate, AssetUpdate
from app.schemas.assignment_schema import AssignmentCreate, AssignmentReturn
from app.schemas.request_schema import RequestReview
from app.services.asset_service import AssetService
from app.services.assignment_service import AssignmentService
from app.services.request_service import RequestService


def create_asset(payload: AssetCreate, current_user: dict, db: Database):
    return AssetService(db, AssetRepository(db)).create_asset(current_user["id"], payload.model_dump(mode="json"))


def update_asset(asset_id: str, payload: AssetUpdate, current_user: dict, db: Database):
    update_payload = {k: v for k, v in payload.model_dump(mode="json").items() if v is not None}
    return AssetService(db, AssetRepository(db)).update_asset(current_user["id"], asset_id, update_payload)


def list_assets(
    page: int,
    size: int,
    status: str | None,
    search: str | None,
    sort_by: str,
    order: str,
    db: Database,
):
    return AssetService(db, AssetRepository(db)).list_assets(page, size, status, search, sort_by, order)


def assign_asset(payload: AssignmentCreate, current_user: dict, db: Database):
    return AssignmentService(db, AssetRepository(db), AssignmentRepository(db)).assign_asset(
        current_user["id"], payload.asset_id, payload.user_id
    )


def return_asset(assignment_id: str, payload: AssignmentReturn, current_user: dict, db: Database):
    return AssignmentService(db, AssetRepository(db), AssignmentRepository(db)).return_asset(
        current_user["id"], assignment_id, payload.condition_on_return
    )


def review_request(request_id: str, payload: RequestReview, current_user: dict, db: Database):
    return RequestService(
        db,
        RequestRepository(db),
        AssetRepository(db),
        AssignmentRepository(db),
    ).review_request(current_user["id"], request_id, payload.status.value)
