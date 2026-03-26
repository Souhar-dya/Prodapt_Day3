from fastapi import APIRouter, Depends, Query
from pymongo.database import Database

from app.controllers import admin_controller
from app.database.session import get_db
from app.dependencies.rbac import require_role
from app.models.user import UserRole
from app.schemas.department_schema import AssignManager, DepartmentCreate, DepartmentOut
from app.schemas.leave_schema import LeaveAction
from app.schemas.user_schema import UserCreate, UserOut
from app.services.auth_service import get_current_user


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/me", response_model=UserOut, tags=["Admin"])
def get_current_admin(current_user=Depends(require_role(UserRole.ADMIN))):
    """Test endpoint to verify your admin token works. Returns your user info."""
    return UserOut.model_validate(current_user)


@router.post("/users", response_model=UserOut)
def create_user(
    payload: UserCreate,
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.create_user(payload, db)


@router.get("/users", response_model=list[UserOut])
def list_users(
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.list_users(db)


@router.post("/departments", response_model=DepartmentOut)
def create_department(
    payload: DepartmentCreate,
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.create_department(payload, db)


@router.put("/departments/{department_id}/manager", response_model=DepartmentOut)
def assign_manager(
    department_id: int,
    payload: AssignManager,
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.assign_department_manager(department_id, payload, db)


@router.get("/leaves")
def list_leaves(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.list_company_leaves(page, size, db)


@router.patch("/leaves/{leave_id}")
def override_leave(
    leave_id: int,
    payload: LeaveAction,
    db: Database = Depends(get_db),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.override_leave_status(leave_id, payload, db, current_user)
