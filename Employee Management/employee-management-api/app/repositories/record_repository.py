import datetime as dt

from bson import ObjectId

from app.core.database import get_database


def _to_dict(document: dict | None) -> dict | None:
    if document is None:
        return None
    document["_id"] = str(document["_id"])
    return document


class RecordRepository:
    @property
    def collection(self):
        return get_database().records

    async def create(self, payload: dict) -> dict:
        result = await self.collection.insert_one(payload)
        return await self.get_by_id(str(result.inserted_id))

    async def get_by_id(self, record_id: str) -> dict | None:
        if not ObjectId.is_valid(record_id):
            return None
        document = await self.collection.find_one({"_id": ObjectId(record_id)})
        return _to_dict(document)

    async def update_status(self, record_id: str, status: str) -> dict | None:
        if not ObjectId.is_valid(record_id):
            return None
        await self.collection.update_one(
            {"_id": ObjectId(record_id)},
            {"$set": {"status": status}},
        )
        return await self.get_by_id(record_id)

    async def list_records(
        self,
        employee_id: str | None = None,
        record_type: str | None = None,
        status: str | None = None,
        from_date: dt.date | None = None,
        to_date: dt.date | None = None,
    ) -> list[dict]:
        query: dict = {}
        if employee_id:
            query["employee_id"] = employee_id
        if record_type:
            query["type"] = record_type
        if status:
            query["status"] = status

        if from_date or to_date:
            date_range = {}
            if from_date:
                date_range["$gte"] = dt.datetime.combine(from_date, dt.time.min, tzinfo=dt.timezone.utc)
            if to_date:
                date_range["$lte"] = dt.datetime.combine(to_date, dt.time.max, tzinfo=dt.timezone.utc)
            query["$or"] = [
                {"date": date_range},
                {"from_date": date_range},
                {"to_date": date_range},
            ]

        cursor = self.collection.find(query)
        return [_to_dict(document) async for document in cursor]
