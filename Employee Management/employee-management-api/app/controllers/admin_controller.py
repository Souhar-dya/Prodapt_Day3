from app.core.security import hash_password
from app.exceptions.custom_exceptions import ConflictException, NotFoundException
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.record_repository import RecordRepository
from app.repositories.user_repository import UserRepository
from app.schemas.employee_schema import AdminEmployeeCreateRequest, AdminEmployeeUpdateRequest


user_repository = UserRepository()
employee_repository = EmployeeRepository()
record_repository = RecordRepository()


async def create_employee_controller(payload: AdminEmployeeCreateRequest) -> dict:
    existing_user = await user_repository.get_by_email(payload.email)
    if existing_user:
        raise ConflictException("Email already exists")

    user = await user_repository.create(
        {
            "email": payload.email,
            "password": hash_password(payload.password),
            "role": payload.role.value,
        }
    )
    employee = await employee_repository.create(
        {
            "user_id": user["_id"],
            "name": payload.name,
            "department": payload.department,
            "manager_id": payload.manager_id,
        }
    )

    return {
        "id": employee["_id"],
        "user_id": employee["user_id"],
        "name": employee["name"],
        "department": employee["department"],
        "manager_id": employee.get("manager_id"),
    }


async def update_employee_controller(employee_id: str, payload: AdminEmployeeUpdateRequest) -> dict:
    updated = await employee_repository.update(
        employee_id,
        {key: value for key, value in payload.model_dump().items() if value is not None},
    )
    if updated is None:
        raise NotFoundException("Employee not found")

    return {
        "id": updated["_id"],
        "user_id": updated["user_id"],
        "name": updated["name"],
        "department": updated["department"],
        "manager_id": updated.get("manager_id"),
    }


async def delete_employee_controller(employee_id: str) -> dict:
    employee = await employee_repository.get_by_id(employee_id)
    if employee is None:
        raise NotFoundException("Employee not found")

    await employee_repository.delete(employee_id)
    await user_repository.delete(employee["user_id"])
    return {"message": "Employee deleted successfully"}


async def get_reports_controller() -> dict:
    employees = await employee_repository.list_all()
    records = await record_repository.list_records()

    leave_records = [record for record in records if record["type"] == "leave"]
    attendance_records = [record for record in records if record["type"] == "attendance"]

    return {
        "total_employees": len(employees),
        "total_records": len(records),
        "attendance_count": len(attendance_records),
        "leave": {
            "total": len(leave_records),
            "pending": len([record for record in leave_records if record["status"] == "pending"]),
            "approved": len([record for record in leave_records if record["status"] == "approved"]),
            "rejected": len([record for record in leave_records if record["status"] == "rejected"]),
        },
    }
