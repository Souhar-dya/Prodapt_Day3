import datetime as dt

from app.exceptions.custom_exceptions import ForbiddenException, NotFoundException, ValidationException
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.record_repository import RecordRepository
from app.schemas.auth_schema import Role
from app.schemas.record_schema import RecordCreateRequest, RecordStatus, RecordType


class RecordService:
    def __init__(self, record_repository: RecordRepository, employee_repository: EmployeeRepository):
        self.record_repository = record_repository
        self.employee_repository = employee_repository

    async def create_record(self, user: dict, payload: RecordCreateRequest) -> dict:
        employee = await self.employee_repository.get_by_user_id(user["_id"])
        if employee is None:
            raise NotFoundException("Employee profile not found")

        status = RecordStatus.approved.value if payload.type == RecordType.attendance else RecordStatus.pending.value
        record = await self.record_repository.create(
            {
                "employee_id": employee["_id"],
                "type": payload.type.value,
                "date": self._to_datetime(payload.date),
                "from_date": self._to_datetime(payload.from_date),
                "to_date": self._to_datetime(payload.to_date),
                "status": status,
            }
        )
        return self._serialize(record)

    async def get_my_records(self, user: dict) -> list[dict]:
        employee = await self.employee_repository.get_by_user_id(user["_id"])
        if employee is None:
            raise NotFoundException("Employee profile not found")
        records = await self.record_repository.list_records(employee_id=employee["_id"])
        return [self._serialize(record) for record in records]

    async def get_records(self, user: dict, filters: dict) -> list[dict]:
        if user["role"] == Role.employee.value:
            employee = await self.employee_repository.get_by_user_id(user["_id"])
            if employee is None:
                raise NotFoundException("Employee profile not found")
            filters["employee_id"] = employee["_id"]

        records = await self.record_repository.list_records(
            employee_id=filters.get("employee_id"),
            record_type=filters.get("type"),
            status=filters.get("status"),
            from_date=filters.get("from_date"),
            to_date=filters.get("to_date"),
        )
        return [self._serialize(record) for record in records]

    async def approve_or_reject(self, record_id: str, decision: RecordStatus, user: dict) -> dict:
        record = await self.record_repository.get_by_id(record_id)
        if record is None:
            raise NotFoundException("Record not found")
        if record["type"] != RecordType.leave.value:
            raise ValidationException("Only leave records can be approved/rejected")
        if record["status"] != RecordStatus.pending.value:
            raise ValidationException("Leave record is not pending")

        if user["role"] == Role.manager.value:
            manager_employee = await self.employee_repository.get_by_user_id(user["_id"])
            if manager_employee is None:
                raise ForbiddenException("Manager profile not found")
            requester = await self.employee_repository.get_by_id(record["employee_id"])
            if requester is None or requester.get("manager_id") != manager_employee["_id"]:
                raise ForbiddenException("You can only review your team's leave requests")

        updated = await self.record_repository.update_status(record_id, decision.value)
        return self._serialize(updated)

    @staticmethod
    def _serialize(record: dict) -> dict:
        return {
            "id": record["_id"],
            "employee_id": record["employee_id"],
            "type": record["type"],
            "date": RecordService._to_date(record.get("date")),
            "from_date": RecordService._to_date(record.get("from_date")),
            "to_date": RecordService._to_date(record.get("to_date")),
            "status": record["status"],
        }

    @staticmethod
    def _to_datetime(value: dt.date | None) -> dt.datetime | None:
        if value is None:
            return None
        return dt.datetime.combine(value, dt.time.min, tzinfo=dt.timezone.utc)

    @staticmethod
    def _to_date(value: dt.datetime | dt.date | None) -> dt.date | None:
        if value is None:
            return None
        if isinstance(value, dt.datetime):
            return value.date()
        return value
