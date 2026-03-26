from app.core.security import create_access_token, hash_password, verify_password
from app.exceptions.custom_exceptions import ConflictException, UnauthorizedException
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import LoginRequest, RegisterRequest


class AuthService:
    def __init__(self, user_repository: UserRepository, employee_repository: EmployeeRepository):
        self.user_repository = user_repository
        self.employee_repository = employee_repository

    async def register(self, payload: RegisterRequest) -> dict:
        existing_user = await self.user_repository.get_by_email(payload.email)
        if existing_user:
            raise ConflictException("Email already exists")

        user = await self.user_repository.create(
            {
                "email": payload.email,
                "password": hash_password(payload.password),
                "role": payload.role.value,
            }
        )

        await self.employee_repository.create(
            {
                "user_id": user["_id"],
                "name": payload.email.split("@")[0],
                "department": "General",
                "manager_id": None,
            }
        )

        return {"id": user["_id"], "email": user["email"], "role": user["role"]}

    async def login(self, payload: LoginRequest) -> dict:
        user = await self.user_repository.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user["password"]):
            raise UnauthorizedException("Invalid email or password")

        token = create_access_token(subject=user["_id"], role=user["role"])
        return {"access_token": token, "token_type": "bearer"}
