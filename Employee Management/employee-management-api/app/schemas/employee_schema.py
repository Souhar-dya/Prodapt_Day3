from pydantic import BaseModel, EmailStr, Field

from app.schemas.auth_schema import Role


class EmployeeResponse(BaseModel):
    id: str
    user_id: str
    name: str
    department: str
    manager_id: str | None = None


class EmployeeUpdateRequest(BaseModel):
    name: str | None = None
    department: str | None = None
    manager_id: str | None = None


class AdminEmployeeCreateRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    role: Role = Role.employee
    name: str
    department: str
    manager_id: str | None = None


class AdminEmployeeUpdateRequest(BaseModel):
    name: str | None = None
    department: str | None = None
    manager_id: str | None = None
