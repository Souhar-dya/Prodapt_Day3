from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.controllers import employee_controller
from app.database.session import get_db
from app.dependencies.rbac import require_roles
from app.schemas.request_schema import AssetRequestCreate

router = APIRouter(prefix="/employee", tags=["employee"])


@router.post("/requests")
def request_asset(
    payload: AssetRequestCreate,
    current_user: dict = Depends(require_roles("EMPLOYEE", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return employee_controller.create_asset_request(payload, current_user, db)


@router.get("/requests")
def my_requests(
    current_user: dict = Depends(require_roles("EMPLOYEE", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return employee_controller.list_my_requests(current_user, db)


@router.get("/assets")
def my_assets(
    current_user: dict = Depends(require_roles("EMPLOYEE", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return employee_controller.list_my_assets(current_user, db)
