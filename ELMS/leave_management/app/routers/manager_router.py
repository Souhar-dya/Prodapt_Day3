from fastapi import APIRouter, Depends, Query
from pymongo.database import Database

from app.controllers import manager_controller
from app.database.session import get_db
from app.dependencies.rbac import require_role
from app.models.user import UserRole
from app.schemas.leave_schema import LeaveAction, LeaveOut
from app.schemas.user_schema import UserOut


router = APIRouter(prefix="/manager", tags=["Manager"])


@router.get("/employees", response_model=list[UserOut])
def get_department_employees(
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.get_department_employees(current_user, db)


@router.patch("/leaves/{leave_id}", response_model=LeaveOut)
def review_leave(
    leave_id: int,
    payload: LeaveAction,
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.review_leave(leave_id, payload, current_user, db)


@router.get("/leaves")
def list_department_leaves(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.list_department_leaves(current_user, page, size, db)
