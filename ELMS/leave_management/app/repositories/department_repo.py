from pymongo import ReturnDocument
from pymongo.database import Database

from app.models.department import Department


class DepartmentRepository:
    def __init__(self, db: Database):
        self.db = db

    def _next_id(self) -> int:
        counter = self.db.counters.find_one_and_update(
            {"_id": "departments"},
            {"$inc": {"value": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return int(counter["value"])

    @staticmethod
    def _to_entity(document: dict | None) -> Department | None:
        if not document:
            return None
        document.pop("_id", None)
        return Department.model_validate(document)

    def get_by_id(self, department_id: int) -> Department | None:
        return self._to_entity(self.db.departments.find_one({"id": department_id}))

    def get_by_name(self, name: str) -> Department | None:
        return self._to_entity(self.db.departments.find_one({"name": name}))

    def list_all(self) -> list[Department]:
        cursor = self.db.departments.find().sort("id", 1)
        return [Department.model_validate({k: v for k, v in doc.items() if k != "_id"}) for doc in cursor]

    def create(self, department: Department) -> Department:
        if department.id is None:
            department.id = self._next_id()
        self.db.departments.insert_one(department.model_dump(mode="json"))
        return department

    def save(self, department: Department) -> Department:
        self.db.departments.update_one(
            {"id": department.id},
            {"$set": department.model_dump(mode="json")},
            upsert=True,
        )
        return department
