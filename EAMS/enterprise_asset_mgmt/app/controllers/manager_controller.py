from fastapi import HTTPException, status
from pymongo.database import Database

from app.repositories.asset_repo import AssetRepository
from app.services.asset_service import AssetService


def view_department_assets(current_user: dict, page: int, size: int, db: Database):
    if not current_user.get("department_id"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Manager is not linked to a department")

    return AssetService(db, AssetRepository(db)).list_assets(
        page=page,
        size=size,
        status=None,
        search=None,
        sort_by="created_at",
        order="desc",
        department_id=current_user["department_id"],
    )
