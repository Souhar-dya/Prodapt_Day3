from app.exceptions.custom_exceptions import NotFoundException
from app.repositories.employee_repository import EmployeeRepository


class EmployeeService:
    def __init__(self, employee_repository: EmployeeRepository):
        self.employee_repository = employee_repository

    async def get_profile(self, user_id: str) -> dict:
        employee = await self.employee_repository.get_by_user_id(user_id)
        if employee is None:
            raise NotFoundException("Employee profile not found")
        return self._serialize(employee)

    async def update_profile(self, user_id: str, payload: dict) -> dict:
        employee = await self.employee_repository.get_by_user_id(user_id)
        if employee is None:
            raise NotFoundException("Employee profile not found")

        update_data = {key: value for key, value in payload.items() if value is not None}
        updated = await self.employee_repository.update(employee["_id"], update_data)
        return self._serialize(updated)

    async def list_employees(self, manager_id: str | None = None) -> list[dict]:
        employees = (
            await self.employee_repository.list_by_manager(manager_id)
            if manager_id
            else await self.employee_repository.list_all()
        )
        return [self._serialize(employee) for employee in employees]

    @staticmethod
    def _serialize(employee: dict) -> dict:
        return {
            "id": employee["_id"],
            "user_id": employee["user_id"],
            "name": employee["name"],
            "department": employee["department"],
            "manager_id": employee.get("manager_id"),
        }
