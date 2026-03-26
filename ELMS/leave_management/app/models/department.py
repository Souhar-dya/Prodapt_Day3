from pydantic import BaseModel, ConfigDict


class Department(BaseModel):
    id: int | None = None
    name: str
    manager_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
