import datetime as dt
from enum import Enum

from pydantic import BaseModel, model_validator


class RecordType(str, Enum):
    attendance = "attendance"
    leave = "leave"


class RecordStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class RecordCreateRequest(BaseModel):
    type: RecordType
    date: dt.date | None = None
    from_date: dt.date | None = None
    to_date: dt.date | None = None

    @model_validator(mode="after")
    def validate_payload(self) -> "RecordCreateRequest":
        if self.type == RecordType.attendance and not self.date:
            raise ValueError("Attendance requires 'date'")
        if self.type == RecordType.leave and (not self.from_date or not self.to_date):
            raise ValueError("Leave requires 'from_date' and 'to_date'")
        return self


class RecordResponse(BaseModel):
    id: str
    employee_id: str
    type: RecordType
    date: dt.date | None = None
    from_date: dt.date | None = None
    to_date: dt.date | None = None
    status: RecordStatus


class RecordFilterRequest(BaseModel):
    employee_id: str | None = None
    type: RecordType | None = None
    status: RecordStatus | None = None
    from_date: dt.date | None = None
    to_date: dt.date | None = None
