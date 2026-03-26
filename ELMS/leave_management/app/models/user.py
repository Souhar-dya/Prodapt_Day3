import enum

from pydantic import BaseModel, ConfigDict

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    EMPLOYEE = "EMPLOYEE"


class User(BaseModel):
    id: int | None = None
    name: str
    email: str
    password: str
    role: UserRole
    department_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
