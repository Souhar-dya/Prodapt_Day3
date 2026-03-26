from pymongo.database import Database

from app.repositories.user_repo import UserRepository
from app.schemas.user_schema import SuperadminBootstrapRequest, TokenResponse, UserLogin, UserRegister
from app.services.auth_service import AuthService


def _service(db: Database) -> AuthService:
    return AuthService(UserRepository(db))


def register(payload: UserRegister, db: Database):
    user = _service(db).register(payload.name, payload.email, payload.password, payload.department_id)
    user.pop("password", None)
    return user


def login(payload: UserLogin, db: Database) -> TokenResponse:
    return _service(db).login(payload.email, payload.password)


def login_with_credentials(email: str, password: str, db: Database) -> TokenResponse:
    return _service(db).login(email, password)


def bootstrap_superadmin(payload: SuperadminBootstrapRequest, db: Database):
    user = _service(db).bootstrap_superadmin(
        name=payload.name,
        email=payload.email,
        password=payload.password,
        setup_key=payload.setup_key,
        department_id=payload.department_id,
    )
    user.pop("password", None)
    return user
