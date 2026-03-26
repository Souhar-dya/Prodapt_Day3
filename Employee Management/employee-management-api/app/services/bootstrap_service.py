import logging

from app.core.config import settings
from app.core.security import hash_password
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import Role


logger = logging.getLogger(__name__)


async def ensure_default_admin() -> None:
    if not settings.admin_email or not settings.admin_password:
        logger.info("Default admin bootstrap skipped (ADMIN_EMAIL/ADMIN_PASSWORD not configured)")
        return

    if len(settings.admin_password) < 8:
        logger.warning("Default admin bootstrap skipped (ADMIN_PASSWORD must be at least 8 chars)")
        return

    user_repository = UserRepository()
    employee_repository = EmployeeRepository()

    existing_user = await user_repository.get_by_email(settings.admin_email)
    if existing_user is None:
        user = await user_repository.create(
            {
                "email": settings.admin_email,
                "password": hash_password(settings.admin_password),
                "role": Role.admin.value,
            }
        )
        await employee_repository.create(
            {
                "user_id": user["_id"],
                "name": settings.admin_name,
                "department": settings.admin_department,
                "manager_id": None,
            }
        )
        logger.info(f"Default admin created: {settings.admin_email}")
        return

    if existing_user.get("role") != Role.admin.value:
        logger.warning(
            f"Configured ADMIN_EMAIL already exists with non-admin role: {existing_user.get('role')}"
        )

    existing_profile = await employee_repository.get_by_user_id(existing_user["_id"])
    if existing_profile is None:
        await employee_repository.create(
            {
                "user_id": existing_user["_id"],
                "name": settings.admin_name,
                "department": settings.admin_department,
                "manager_id": None,
            }
        )
        logger.info(f"Created missing employee profile for admin: {settings.admin_email}")
