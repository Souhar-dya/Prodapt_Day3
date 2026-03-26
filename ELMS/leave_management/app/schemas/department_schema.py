from pydantic import BaseModel, ConfigDict


class DepartmentCreate(BaseModel):
    name: str
    manager_id: int | None = None


class AssignManager(BaseModel):
    manager_id: int


class DepartmentOut(BaseModel):
    id: int
    name: str
    manager_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
