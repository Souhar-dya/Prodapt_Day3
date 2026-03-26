from fastapi import HTTPException, status
from pymongo.database import Database

from app.core.pagination import build_page
from app.models.leave_request import LeaveRequest, LeaveStatus
from app.models.user import User, UserRole
from app.repositories.leave_repo import LeaveRepository
from app.repositories.user_repo import UserRepository
from app.schemas.leave_schema import LeaveApply


class LeaveService:
    def __init__(self, db: Database):
        self.leave_repo = LeaveRepository(db)
        self.user_repo = UserRepository(db)

    def apply_leave(self, current_user: User, payload: LeaveApply) -> LeaveRequest:
        if current_user.role != UserRole.EMPLOYEE:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only employees can apply leave")

        if payload.start_date > payload.end_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid date range")

        if self.leave_repo.has_overlap(current_user.id, payload.start_date, payload.end_date):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Overlapping leave exists")

        leave = LeaveRequest(
            employee_id=current_user.id,
            start_date=payload.start_date,
            end_date=payload.end_date,
            reason=payload.reason,
            status=LeaveStatus.PENDING,
        )
        return self.leave_repo.create(leave)

    def list_my_leaves(self, current_user: User) -> list[LeaveRequest]:
        return self.leave_repo.list_by_employee(current_user.id)

    def review_leave(self, current_user: User, leave_id: int, status_update: LeaveStatus) -> LeaveRequest:
        if status_update not in [LeaveStatus.APPROVED, LeaveStatus.REJECTED]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid status")

        leave = self.leave_repo.get_by_id(leave_id)
        if not leave:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leave not found")

        employee = self.user_repo.get_by_id(leave.employee_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        if current_user.role == UserRole.MANAGER:
            if current_user.department_id is None or employee.department_id != current_user.department_id:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this leave")
        elif current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

        if leave.status != LeaveStatus.PENDING and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending leaves can be reviewed")

        leave.status = status_update
        leave.approved_by = current_user.id
        return self.leave_repo.save(leave)

    def list_all_leaves(self, page: int, size: int) -> dict:
        offset = (page - 1) * size
        items, total = self.leave_repo.list_all_paginated(offset=offset, limit=size)
        return build_page(items=items, total=total, page=page, size=size)

    def list_department_leaves(self, department_id: int, page: int, size: int) -> dict:
        offset = (page - 1) * size
        items, total = self.leave_repo.list_by_department_paginated(department_id=department_id, offset=offset, limit=size)
        return build_page(items=items, total=total, page=page, size=size)
