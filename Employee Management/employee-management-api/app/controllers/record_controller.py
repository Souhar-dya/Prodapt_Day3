from app.repositories.employee_repository import EmployeeRepository
from app.repositories.record_repository import RecordRepository
from app.schemas.record_schema import RecordCreateRequest, RecordStatus
from app.services.record_service import RecordService


record_service = RecordService(RecordRepository(), EmployeeRepository())


async def create_record_controller(current_user: dict, payload: RecordCreateRequest) -> dict:
    return await record_service.create_record(current_user, payload)


async def get_my_records_controller(current_user: dict) -> list[dict]:
    return await record_service.get_my_records(current_user)


async def get_records_controller(current_user: dict, filters: dict) -> list[dict]:
    return await record_service.get_records(current_user, filters)


async def approve_record_controller(record_id: str, current_user: dict) -> dict:
    return await record_service.approve_or_reject(record_id, RecordStatus.approved, current_user)


async def reject_record_controller(record_id: str, current_user: dict) -> dict:
    return await record_service.approve_or_reject(record_id, RecordStatus.rejected, current_user)
