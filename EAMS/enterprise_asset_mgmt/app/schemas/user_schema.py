from pydantic import BaseModel, EmailStr

from app.models.user import UserRole


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    department_id: str | None = None


class UserCreateByAdmin(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRole
    department_id: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class SuperadminBootstrapRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    setup_key: str
    department_id: str | None = None


class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: UserRole
    department_id: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
