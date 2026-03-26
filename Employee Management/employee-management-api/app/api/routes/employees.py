from fastapi import APIRouter, Depends

from app.controllers.employee_controller import (
    get_profile_controller,
    list_employees_controller,
    update_profile_controller,
)
from app.core.dependencies import get_current_user, require_roles
from app.schemas.auth_schema import Role
from app.schemas.employee_schema import EmployeeResponse, EmployeeUpdateRequest


router = APIRouter(prefix="/employees", tags=["Employees"])


@router.get("/me", response_model=EmployeeResponse)
async def get_profile(current_user: dict = Depends(require_roles(Role.employee, Role.manager, Role.admin))):
    return await get_profile_controller(current_user)


@router.put("/me", response_model=EmployeeResponse)
async def update_profile(
    payload: EmployeeUpdateRequest,
    current_user: dict = Depends(require_roles(Role.employee, Role.manager, Role.admin)),
):
    return await update_profile_controller(current_user, payload.model_dump())


@router.get("", response_model=list[EmployeeResponse])
async def list_employees(current_user: dict = Depends(require_roles(Role.manager, Role.admin))):
    return await list_employees_controller(current_user)
