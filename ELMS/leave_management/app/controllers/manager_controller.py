from pymongo.database import Database

from app.models.user import User
from app.schemas.leave_schema import LeaveAction, LeaveOut
from app.schemas.user_schema import UserOut
from app.services.leave_service import LeaveService
from app.services.user_service import UserService


def get_department_employees(current_user: User, db: Database) -> list[UserOut]:
    if current_user.department_id is None:
        return []
    users = UserService(db).list_department_employees(current_user.department_id)
    return [UserOut.model_validate(user) for user in users]


def review_leave(leave_id: int, payload: LeaveAction, current_user: User, db: Database) -> LeaveOut:
    leave = LeaveService(db).review_leave(current_user=current_user, leave_id=leave_id, status_update=payload.status)
    return LeaveOut.model_validate(leave)


def list_department_leaves(current_user: User, page: int, size: int, db: Database) -> dict:
    department_id = current_user.department_id
    if department_id is None:
        return {"page": page, "size": size, "total": 0, "items": []}

    result = LeaveService(db).list_department_leaves(department_id=department_id, page=page, size=size)
    result["items"] = [LeaveOut.model_validate(item) for item in result["items"]]
    return result
