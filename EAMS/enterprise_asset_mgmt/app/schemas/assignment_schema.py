from datetime import datetime

from pydantic import BaseModel


class AssignmentCreate(BaseModel):
    asset_id: str
    user_id: str


class AssignmentReturn(BaseModel):
    condition_on_return: str


class AssignmentOut(BaseModel):
    id: str
    asset_id: str
    user_id: str
    assigned_date: datetime
    returned_date: datetime | None = None
    condition_on_return: str | None = None
    is_active: bool
