from enum import Enum


class UserRole(str, Enum):
    SUPERADMIN = "SUPERADMIN"
    IT_ADMIN = "IT_ADMIN"
    MANAGER = "MANAGER"
    EMPLOYEE = "EMPLOYEE"
