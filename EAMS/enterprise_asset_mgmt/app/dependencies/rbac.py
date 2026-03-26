from fastapi import Depends, HTTPException, status

from app.core.security import get_current_user


def require_roles(*roles: str):
    """RBAC dependency: validates user has one of the specified roles."""
    def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user.get("role") not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(roles)}",
            )
        return current_user

    return role_checker
