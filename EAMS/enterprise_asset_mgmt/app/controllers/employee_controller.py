from pymongo.database import Database

from app.repositories.asset_repo import AssetRepository
from app.repositories.assignment_repo import AssignmentRepository
from app.repositories.request_repo import RequestRepository
from app.schemas.request_schema import AssetRequestCreate
from app.services.request_service import RequestService


def create_asset_request(payload: AssetRequestCreate, current_user: dict, db: Database):
    return RequestService(
        db,
        RequestRepository(db),
        AssetRepository(db),
        AssignmentRepository(db),
    ).create_request(current_user["id"], payload.asset_type.value, payload.reason)


def list_my_requests(current_user: dict, db: Database):
    return RequestService(
        db,
        RequestRepository(db),
        AssetRepository(db),
        AssignmentRepository(db),
    ).list_my_requests(current_user["id"])


def list_my_assets(current_user: dict, db: Database):
    assignments = AssignmentRepository(db).list_active_by_user(current_user["id"])
    asset_repo = AssetRepository(db)
    assets = []
    for assignment in assignments:
        asset = asset_repo.get_by_id(assignment["asset_id"])
        if asset:
            assets.append(asset)
    return assets
