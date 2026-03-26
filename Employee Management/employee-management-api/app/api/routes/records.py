from datetime import date

from fastapi import APIRouter, Depends, Query, status

from app.controllers.record_controller import (
    approve_record_controller,
    create_record_controller,
    get_my_records_controller,
    get_records_controller,
    reject_record_controller,
)
from app.core.dependencies import require_roles
from app.schemas.auth_schema import Role
from app.schemas.record_schema import RecordCreateRequest, RecordResponse, RecordStatus, RecordType


router = APIRouter(prefix="/records", tags=["Records"])


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(
    payload: RecordCreateRequest,
    current_user: dict = Depends(require_roles(Role.employee, Role.admin)),
):
    return await create_record_controller(current_user, payload)


@router.get("/my", response_model=list[RecordResponse])
async def get_my_records(current_user: dict = Depends(require_roles(Role.employee, Role.manager, Role.admin))):
    return await get_my_records_controller(current_user)


@router.get("", response_model=list[RecordResponse])
async def get_records(
    employee_id: str | None = Query(default=None),
    type: RecordType | None = Query(default=None),
    status: RecordStatus | None = Query(default=None),
    from_date: date | None = Query(default=None),
    to_date: date | None = Query(default=None),
    current_user: dict = Depends(require_roles(Role.employee, Role.manager, Role.admin)),
):
    filters = {
        "employee_id": employee_id,
        "type": type.value if type else None,
        "status": status.value if status else None,
        "from_date": from_date,
        "to_date": to_date,
    }
    return await get_records_controller(current_user, filters)


@router.put("/{record_id}/approve", response_model=RecordResponse)
async def approve_record(
    record_id: str,
    current_user: dict = Depends(require_roles(Role.manager, Role.admin)),
):
    return await approve_record_controller(record_id, current_user)


@router.put("/{record_id}/reject", response_model=RecordResponse)
async def reject_record(
    record_id: str,
    current_user: dict = Depends(require_roles(Role.manager, Role.admin)),
):
    return await reject_record_controller(record_id, current_user)
