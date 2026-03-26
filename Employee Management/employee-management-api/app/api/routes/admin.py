from fastapi import APIRouter, Depends, status

from app.controllers.admin_controller import (
    create_employee_controller,
    delete_employee_controller,
    get_reports_controller,
    update_employee_controller,
)
from app.core.dependencies import require_roles
from app.schemas.auth_schema import Role
from app.schemas.employee_schema import (
    AdminEmployeeCreateRequest,
    AdminEmployeeUpdateRequest,
    EmployeeResponse,
)


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/employees", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
    payload: AdminEmployeeCreateRequest,
    _: dict = Depends(require_roles(Role.admin)),
):
    return await create_employee_controller(payload)


@router.put("/employees/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: str,
    payload: AdminEmployeeUpdateRequest,
    _: dict = Depends(require_roles(Role.admin)),
):
    return await update_employee_controller(employee_id, payload)


@router.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee(
    employee_id: str,
    _: dict = Depends(require_roles(Role.admin)),
):
    return await delete_employee_controller(employee_id)


@router.get("/reports")
async def get_reports(_: dict = Depends(require_roles(Role.admin))):
    return await get_reports_controller()
