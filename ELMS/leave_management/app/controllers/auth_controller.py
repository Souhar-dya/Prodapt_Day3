from fastapi.security import OAuth2PasswordRequestForm
from pymongo.database import Database

from app.models.department import Department
from app.models.user import User, UserRole
from app.schemas.user_schema import TokenResponse, UserCreate, UserLogin, UserOut, SetupResponse, UserWithToken
from app.services.auth_service import AuthService
from app.services.department_service import DepartmentService
from app.services.user_service import UserService


def register_user(payload: UserCreate, db: Database) -> UserOut:
    user = AuthService(db).register(payload)
    return UserOut.model_validate(user)


def login_user(payload: UserLogin, db: Database) -> TokenResponse:
    return AuthService(db).login(payload)


def login_user_form(form_data: OAuth2PasswordRequestForm, db: Database) -> TokenResponse:
    payload = UserLogin(email=form_data.username, password=form_data.password)
    return AuthService(db).login(payload)


def setup_test_users(db: Database) -> SetupResponse:
    """Create admin and manager users for testing"""
    auth_service = AuthService(db)
    dept_service = DepartmentService(db)
    
    # Create admin user
    admin_payload = UserCreate(
        name="Admin User",
        email="admin@example.com",
        password="AdminPass123!",
        role=UserRole.ADMIN,
    )
    admin_user = auth_service.register(admin_payload)
    admin_token = auth_service.login(UserLogin(email="admin@example.com", password="AdminPass123!"))
    
    # Create Engineering department
    dept = Department(name="Engineering", manager_id=None)
    eng_dept = dept_service.create_department(dept)
    
    # Create manager user
    manager_payload = UserCreate(
        name="Manager User",
        email="manager@example.com",
        password="ManagerPass123!",
        role=UserRole.MANAGER,
        department_id=eng_dept.id,
    )
    manager_user = auth_service.register(manager_payload)
    
    # Assign manager to department
    dept_service.assign_manager(eng_dept.id, manager_user.id)
    
    manager_token = auth_service.login(UserLogin(email="manager@example.com", password="ManagerPass123!"))
    
    return SetupResponse(
        admin=UserWithToken(
            user=UserOut.model_validate(admin_user),
            token=admin_token,
            password="AdminPass123!",
        ),
        manager=UserWithToken(
            user=UserOut.model_validate(manager_user),
            token=manager_token,
            password="ManagerPass123!",
        ),
    )

