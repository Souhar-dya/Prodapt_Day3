from pymongo.database import Database

from app.models.user import User
from app.schemas.leave_schema import LeaveApply, LeaveOut
from app.services.leave_service import LeaveService


def apply_leave(payload: LeaveApply, current_user: User, db: Database) -> LeaveOut:
    leave = LeaveService(db).apply_leave(current_user=current_user, payload=payload)
    return LeaveOut.model_validate(leave)


def list_my_leaves(current_user: User, db: Database) -> list[LeaveOut]:
    leaves = LeaveService(db).list_my_leaves(current_user=current_user)
    return [LeaveOut.model_validate(leave) for leave in leaves]
