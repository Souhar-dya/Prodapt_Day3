from app.repositories.employee_repository import EmployeeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import LoginRequest, RegisterRequest
from app.services.auth_service import AuthService


auth_service = AuthService(UserRepository(), EmployeeRepository())


async def register_controller(payload: RegisterRequest) -> dict:
    return await auth_service.register(payload)


async def login_controller(payload: LoginRequest) -> dict:
    return await auth_service.login(payload)
