from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.controllers import superadmin_controller
from app.database.session import get_db
from app.dependencies.rbac import require_roles
from app.schemas.department_schema import DepartmentCreate
from app.schemas.user_schema import UserCreateByAdmin

router = APIRouter(prefix="/superadmin", tags=["superadmin"])


@router.post("/departments")
def create_department(
    payload: DepartmentCreate,
    _: dict = Depends(require_roles("SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return superadmin_controller.create_department(payload, db)


@router.get("/departments")
def list_departments(_: dict = Depends(require_roles("SUPERADMIN")), db: Database = Depends(get_db)):
    return superadmin_controller.list_departments(db)


@router.post("/users")
def create_user(
    payload: UserCreateByAdmin,
    _: dict = Depends(require_roles("SUPERADMIN")),
    db: Database = Depends(get_db),
):
    return superadmin_controller.create_user(payload, db)


@router.get("/users")
def list_users(_: dict = Depends(require_roles("SUPERADMIN")), db: Database = Depends(get_db)):
    return superadmin_controller.list_users(db)
