from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.controllers.auth_controller import login_controller, register_controller
from app.schemas.auth_schema import LoginRequest, RegisterRequest, TokenResponse, UserResponse


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest):
    return await register_controller(payload)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    return await login_controller(payload)


@router.post("/token", response_model=TokenResponse)
async def token(form_data: OAuth2PasswordRequestForm = Depends()):
    payload = LoginRequest(email=form_data.username, password=form_data.password)
    return await login_controller(payload)
