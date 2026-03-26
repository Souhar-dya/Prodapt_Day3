import datetime as dt

from pydantic import BaseModel, Field

from app.schemas.record_schema import RecordStatus, RecordType


class RecordModel(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    employee_id: str
    type: RecordType
    date: dt.date | None = None
    from_date: dt.date | None = None
    to_date: dt.date | None = None
    status: RecordStatus
