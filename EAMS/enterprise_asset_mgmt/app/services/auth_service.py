from fastapi import HTTPException, status

from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import UserRole
from app.repositories.user_repo import UserRepository


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def register(self, name: str, email: str, password: str, department_id: str | None = None) -> dict:
        if self.user_repo.get_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        user = self.user_repo.create(
            {
                "name": name,
                "email": email,
                "password": hash_password(password),
                "role": UserRole.EMPLOYEE.value,
                "department_id": department_id,
            }
        )
        return user

    def create_user(self, name: str, email: str, password: str, role: str, department_id: str | None = None) -> dict:
        if self.user_repo.get_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        return self.user_repo.create(
            {
                "name": name,
                "email": email,
                "password": hash_password(password),
                "role": role,
                "department_id": department_id,
            }
        )

    def login(self, email: str, password: str) -> dict:
        user = self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user["password"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        token = create_access_token(subject=user["id"], role=user["role"])
        return {"access_token": token, "token_type": "bearer"}

    def bootstrap_superadmin(
        self,
        name: str,
        email: str,
        password: str,
        setup_key: str,
        department_id: str | None = None,
    ) -> dict:
        if setup_key != settings.superadmin_setup_key:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid setup key")

        if self.user_repo.has_role(UserRole.SUPERADMIN.value):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Superadmin already exists")

        if self.user_repo.get_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        return self.user_repo.create(
            {
                "name": name,
                "email": email,
                "password": hash_password(password),
                "role": UserRole.SUPERADMIN.value,
                "department_id": department_id,
            }
        )
