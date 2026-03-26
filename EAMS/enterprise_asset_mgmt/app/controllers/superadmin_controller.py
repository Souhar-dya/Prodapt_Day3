from pymongo.database import Database

from app.repositories.department_repo import DepartmentRepository
from app.repositories.user_repo import UserRepository
from app.schemas.department_schema import DepartmentCreate
from app.schemas.user_schema import UserCreateByAdmin
from app.services.auth_service import AuthService


def create_department(payload: DepartmentCreate, db: Database):
    return DepartmentRepository(db).create(payload.model_dump())


def list_departments(db: Database):
    return DepartmentRepository(db).list_all()


def create_user(payload: UserCreateByAdmin, db: Database):
    user = AuthService(UserRepository(db)).create_user(
        name=payload.name,
        email=payload.email,
        password=payload.password,
        role=payload.role.value,
        department_id=payload.department_id,
    )
    user.pop("password", None)
    return user


def list_users(db: Database):
    users = UserRepository(db).list_all()
    for user in users:
        user.pop("password", None)
    return users
