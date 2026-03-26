from datetime import datetime

from pydantic import BaseModel

from app.models.asset import AssetType
from app.models.asset_request import RequestStatus


class AssetRequestCreate(BaseModel):
    asset_type: AssetType
    reason: str


class RequestReview(BaseModel):
    status: RequestStatus


class AssetRequestOut(BaseModel):
    id: str
    employee_id: str
    asset_type: AssetType
    reason: str
    status: RequestStatus
    approved_by: str | None = None
    created_at: datetime
