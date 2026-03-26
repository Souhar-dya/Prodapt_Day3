from pydantic import BaseModel, Field

from app.schemas.auth_schema import Role


class UserModel(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    email: str
    password: str
    role: Role
