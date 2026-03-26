from fastapi import APIRouter, Depends, Query
from pymongo.database import Database

from app.controllers import itadmin_controller
from app.database.session import get_db
from app.dependencies.rbac import require_roles
from app.schemas.asset_schema import AssetCreate, AssetUpdate
from app.schemas.assignment_schema import AssignmentCreate, AssignmentReturn
from app.schemas.request_schema import RequestReview

router = APIRouter(prefix="/itadmin", tags=["itadmin"])


@router.post("/assets")
def create_asset(
    payload: AssetCreate,
    current_user: dict = Depends(require_roles("IT_ADMIN", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return itadmin_controller.create_asset(payload, current_user, db)


@router.patch("/assets/{asset_id}")
def update_asset(
    asset_id: str,
    payload: AssetUpdate,
    current_user: dict = Depends(require_roles("IT_ADMIN", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return itadmin_controller.update_asset(asset_id, payload, current_user, db)


@router.get("/assets")
def list_assets(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    status: str | None = None,
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "desc",
    _: dict = Depends(require_roles("IT_ADMIN", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return itadmin_controller.list_assets(page, size, status, search, sort_by, order, db)


@router.post("/assignments")
def assign_asset(
    payload: AssignmentCreate,
    current_user: dict = Depends(require_roles("IT_ADMIN", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return itadmin_controller.assign_asset(payload, current_user, db)


@router.post("/assignments/{assignment_id}/return")
def return_asset(
    assignment_id: str,
    payload: AssignmentReturn,
    current_user: dict = Depends(require_roles("IT_ADMIN", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return itadmin_controller.return_asset(assignment_id, payload, current_user, db)


@router.post("/requests/{request_id}/review")
def review_request(
    request_id: str,
    payload: RequestReview,
    current_user: dict = Depends(require_roles("IT_ADMIN", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return itadmin_controller.review_request(request_id, payload, current_user, db)
