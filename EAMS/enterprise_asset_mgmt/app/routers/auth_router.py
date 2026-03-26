from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pymongo.database import Database

from app.controllers import auth_controller
from app.database.session import get_db
from app.schemas.user_schema import SuperadminBootstrapRequest, TokenResponse, UserLogin, UserRegister

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register(payload: UserRegister, db: Database = Depends(get_db)):
    return auth_controller.register(payload, db)


@router.post("/bootstrap-superadmin")
def bootstrap_superadmin(payload: SuperadminBootstrapRequest, db: Database = Depends(get_db)):
    return auth_controller.bootstrap_superadmin(payload, db)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Database = Depends(get_db)):
    return auth_controller.login(payload, db)


@router.post("/token", response_model=TokenResponse)
def token(form_data: OAuth2PasswordRequestForm = Depends(), db: Database = Depends(get_db)):
    return auth_controller.login_with_credentials(form_data.username, form_data.password, db)
