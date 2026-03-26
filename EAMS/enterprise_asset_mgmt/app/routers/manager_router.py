from fastapi import APIRouter, Depends, Query
from pymongo.database import Database

from app.controllers import manager_controller
from app.database.session import get_db
from app.dependencies.rbac import require_roles

router = APIRouter(prefix="/manager", tags=["manager"])


@router.get("/assets")
def view_department_assets(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    current_user: dict = Depends(require_roles("MANAGER", "SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return manager_controller.view_department_assets(current_user, page, size, db)
