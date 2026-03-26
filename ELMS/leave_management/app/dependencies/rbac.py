from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from app.models.user import UserRole
from app.services.auth_service import get_current_user


def require_role(role: UserRole) -> Callable:
    def wrapper(current_user=Depends(get_current_user)):
        if current_user.role != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return current_user

    return wrapper


def require_roles(*roles: UserRole) -> Callable:
    def wrapper(current_user=Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return current_user

    return wrapper
