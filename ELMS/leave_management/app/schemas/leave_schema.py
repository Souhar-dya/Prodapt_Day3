from datetime import date

from pydantic import BaseModel, ConfigDict

from app.models.leave_request import LeaveStatus


class LeaveApply(BaseModel):
    start_date: date
    end_date: date
    reason: str


class LeaveAction(BaseModel):
    status: LeaveStatus


class LeaveOut(BaseModel):
    id: int
    employee_id: int
    start_date: date
    end_date: date
    reason: str
    status: LeaveStatus
    approved_by: int | None = None

    model_config = ConfigDict(from_attributes=True)
