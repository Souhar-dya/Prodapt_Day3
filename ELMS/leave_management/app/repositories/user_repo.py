from pymongo import ReturnDocument
from pymongo.database import Database

from app.models.user import User


class UserRepository:
    def __init__(self, db: Database):
        self.db = db

    def _next_id(self) -> int:
        counter = self.db.counters.find_one_and_update(
            {"_id": "users"},
            {"$inc": {"value": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return int(counter["value"])

    @staticmethod
    def _to_entity(document: dict | None) -> User | None:
        if not document:
            return None
        document.pop("_id", None)
        return User.model_validate(document)

    def get_by_id(self, user_id: int) -> User | None:
        return self._to_entity(self.db.users.find_one({"id": user_id}))

    def get_by_email(self, email: str) -> User | None:
        return self._to_entity(self.db.users.find_one({"email": email}))

    def list_all(self) -> list[User]:
        cursor = self.db.users.find().sort("id", 1)
        return [User.model_validate({k: v for k, v in doc.items() if k != "_id"}) for doc in cursor]

    def list_by_department(self, department_id: int) -> list[User]:
        cursor = self.db.users.find({"department_id": department_id}).sort("id", 1)
        return [User.model_validate({k: v for k, v in doc.items() if k != "_id"}) for doc in cursor]

    def create(self, user: User) -> User:
        if user.id is None:
            user.id = self._next_id()
        self.db.users.insert_one(user.model_dump(mode="json"))
        return user

    def save(self, user: User) -> User:
        payload = user.model_dump(mode="json")
        self.db.users.update_one({"id": user.id}, {"$set": payload}, upsert=True)
        return user
