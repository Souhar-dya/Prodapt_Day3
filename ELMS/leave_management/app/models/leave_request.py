import enum
from datetime import date

from pydantic import BaseModel, ConfigDict

class LeaveStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class LeaveRequest(BaseModel):
    id: int | None = None
    employee_id: int
    start_date: date
    end_date: date
    reason: str
    status: LeaveStatus = LeaveStatus.PENDING
    approved_by: int | None = None

    model_config = ConfigDict(from_attributes=True)
