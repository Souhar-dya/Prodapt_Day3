from datetime import date
from pydantic import BaseModel

from app.models.asset import AssetStatus, AssetType


class AssetCreate(BaseModel):
    asset_tag: str
    asset_type: AssetType
    brand: str
    model: str
    purchase_date: date
    department_id: str | None = None


class AssetUpdate(BaseModel):
    brand: str | None = None
    model: str | None = None
    status: AssetStatus | None = None
    department_id: str | None = None


class AssetOut(BaseModel):
    id: str
    asset_tag: str
    asset_type: AssetType
    brand: str
    model: str
    purchase_date: date
    status: AssetStatus
    department_id: str | None = None


class AssetListResponse(BaseModel):
    items: list[AssetOut]
    total: int
    page: int
    size: int
    pages: int
