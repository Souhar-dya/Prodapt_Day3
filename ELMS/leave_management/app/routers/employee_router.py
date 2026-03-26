from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.controllers import employee_controller
from app.database.session import get_db
from app.dependencies.rbac import require_role
from app.models.user import UserRole
from app.schemas.leave_schema import LeaveApply, LeaveOut


router = APIRouter(prefix="/employee", tags=["Employee"])


@router.post("/leaves", response_model=LeaveOut)
def apply_leave(
    payload: LeaveApply,
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.EMPLOYEE)),
):
    return employee_controller.apply_leave(payload, current_user, db)


@router.get("/leaves", response_model=list[LeaveOut])
def list_my_leaves(
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.EMPLOYEE)),
):
    return employee_controller.list_my_leaves(current_user, db)
