from fastapi import HTTPException, status
from pymongo.database import Database

from app.models.user import User, UserRole
from app.repositories.department_repo import DepartmentRepository
from app.repositories.user_repo import UserRepository
from app.schemas.user_schema import UserCreate
from app.core.security import hash_password


class UserService:
    def __init__(self, db: Database):
        self.user_repo = UserRepository(db)
        self.department_repo = DepartmentRepository(db)

    def create_user(self, payload: UserCreate) -> User:
        if self.user_repo.get_by_email(payload.email):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

        if payload.department_id is not None and not self.department_repo.get_by_id(payload.department_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")

        user = User(
            name=payload.name,
            email=payload.email,
            password=hash_password(payload.password),
            role=payload.role,
            department_id=payload.department_id,
        )
        return self.user_repo.create(user)

    def list_users(self) -> list[User]:
        return self.user_repo.list_all()

    def list_department_employees(self, department_id: int) -> list[User]:
        users = self.user_repo.list_by_department(department_id)
        return [user for user in users if user.role == UserRole.EMPLOYEE]
