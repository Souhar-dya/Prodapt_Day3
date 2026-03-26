from app.repositories.employee_repository import EmployeeRepository
from app.services.employee_service import EmployeeService


employee_service = EmployeeService(EmployeeRepository())


async def get_profile_controller(current_user: dict) -> dict:
    return await employee_service.get_profile(current_user["_id"])


async def update_profile_controller(current_user: dict, payload: dict) -> dict:
    return await employee_service.update_profile(current_user["_id"], payload)


async def list_employees_controller(current_user: dict) -> list[dict]:
    manager_filter = current_user["_id"] if current_user["role"] == "manager" else None
    return await employee_service.list_employees(manager_filter)
