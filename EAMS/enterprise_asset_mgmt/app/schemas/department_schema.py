from pydantic import BaseModel


class DepartmentCreate(BaseModel):
    name: str
    manager_id: str | None = None


class DepartmentOut(BaseModel):
    id: str
    name: str
    manager_id: str | None = None
