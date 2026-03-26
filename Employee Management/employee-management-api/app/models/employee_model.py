from pydantic import BaseModel, Field


class EmployeeModel(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    user_id: str
    name: str
    department: str
    manager_id: str | None = None
