from pymongo.database import Database

from app.schemas.department_schema import AssignManager, DepartmentCreate, DepartmentOut
from app.schemas.leave_schema import LeaveAction, LeaveOut
from app.schemas.user_schema import UserCreate, UserOut
from app.services.department_service import DepartmentService
from app.services.leave_service import LeaveService
from app.services.user_service import UserService


def create_user(payload: UserCreate, db: Database) -> UserOut:
    user = UserService(db).create_user(payload)
    return UserOut.model_validate(user)


def list_users(db: Database) -> list[UserOut]:
    users = UserService(db).list_users()
    return [UserOut.model_validate(user) for user in users]


def create_department(payload: DepartmentCreate, db: Database) -> DepartmentOut:
    department = DepartmentService(db).create_department(payload)
    return DepartmentOut.model_validate(department)


def assign_department_manager(department_id: int, payload: AssignManager, db: Database) -> DepartmentOut:
    department = DepartmentService(db).assign_manager(department_id, payload.manager_id)
    return DepartmentOut.model_validate(department)


def override_leave_status(leave_id: int, payload: LeaveAction, db: Database, current_user) -> LeaveOut:
    leave = LeaveService(db).review_leave(current_user=current_user, leave_id=leave_id, status_update=payload.status)
    return LeaveOut.model_validate(leave)


def list_company_leaves(page: int, size: int, db: Database) -> dict:
    result = LeaveService(db).list_all_leaves(page=page, size=size)
    result["items"] = [LeaveOut.model_validate(item) for item in result["items"]]
    return result
