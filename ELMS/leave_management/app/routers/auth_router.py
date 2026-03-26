from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pymongo.database import Database

from app.controllers.auth_controller import login_user, register_user, login_user_form, setup_test_users
from app.database.session import get_db
from app.schemas.user_schema import TokenResponse, UserCreate, UserLogin, UserOut, SetupResponse


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserOut)
def register(payload: UserCreate, db: Database = Depends(get_db)):
    return register_user(payload, db)


@router.post("/token", response_model=TokenResponse)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Database = Depends(get_db)):
    return login_user_form(form_data, db)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Database = Depends(get_db)):
    return login_user(payload, db)


@router.post("/setup", response_model=SetupResponse, tags=["Setup"])
def setup(db: Database = Depends(get_db)):
    """Create admin and manager test users. Run this first to get credentials for testing other endpoints."""
    return setup_test_users(db)

