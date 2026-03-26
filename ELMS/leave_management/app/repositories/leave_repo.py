from datetime import date

from pymongo import ReturnDocument
from pymongo.database import Database

from app.models.leave_request import LeaveRequest, LeaveStatus


class LeaveRepository:
    def __init__(self, db: Database):
        self.db = db

    def _next_id(self) -> int:
        counter = self.db.counters.find_one_and_update(
            {"_id": "leave_requests"},
            {"$inc": {"value": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return int(counter["value"])

    @staticmethod
    def _to_entity(document: dict | None) -> LeaveRequest | None:
        if not document:
            return None
        document.pop("_id", None)
        return LeaveRequest.model_validate(document)

    def get_by_id(self, leave_id: int) -> LeaveRequest | None:
        return self._to_entity(self.db.leave_requests.find_one({"id": leave_id}))

    def create(self, leave_request: LeaveRequest) -> LeaveRequest:
        if leave_request.id is None:
            leave_request.id = self._next_id()
        self.db.leave_requests.insert_one(leave_request.model_dump(mode="json"))
        return leave_request

    def save(self, leave_request: LeaveRequest) -> LeaveRequest:
        self.db.leave_requests.update_one(
            {"id": leave_request.id},
            {"$set": leave_request.model_dump(mode="json")},
            upsert=True,
        )
        return leave_request

    def list_by_employee(self, employee_id: int) -> list[LeaveRequest]:
        cursor = self.db.leave_requests.find({"employee_id": employee_id}).sort("id", -1)
        return [LeaveRequest.model_validate({k: v for k, v in doc.items() if k != "_id"}) for doc in cursor]

    def list_all_paginated(self, offset: int, limit: int) -> tuple[list[LeaveRequest], int]:
        cursor = self.db.leave_requests.find().sort("id", -1).skip(offset).limit(limit)
        rows = [LeaveRequest.model_validate({k: v for k, v in doc.items() if k != "_id"}) for doc in cursor]
        total = self.db.leave_requests.count_documents({})
        return rows, total

    def list_by_department_paginated(self, department_id: int, offset: int, limit: int) -> tuple[list[LeaveRequest], int]:
        users = self.db.users.find({"department_id": department_id}, {"id": 1})
        employee_ids = [item["id"] for item in users]
        if not employee_ids:
            return [], 0

        query = {"employee_id": {"$in": employee_ids}}
        cursor = self.db.leave_requests.find(query).sort("id", -1).skip(offset).limit(limit)
        rows = [LeaveRequest.model_validate({k: v for k, v in doc.items() if k != "_id"}) for doc in cursor]
        total = self.db.leave_requests.count_documents(query)
        return rows, total

    def has_overlap(self, employee_id: int, start_date: date, end_date: date) -> bool:
        start = start_date.isoformat()
        end = end_date.isoformat()
        query = {
            "employee_id": employee_id,
            "status": {"$in": [LeaveStatus.PENDING.value, LeaveStatus.APPROVED.value]},
            "start_date": {"$lte": end},
            "end_date": {"$gte": start},
        }
        return self.db.leave_requests.find_one(query) is not None
