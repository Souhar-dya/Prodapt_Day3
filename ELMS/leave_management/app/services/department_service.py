from fastapi import HTTPException, status
from pymongo.database import Database

from app.models.department import Department
from app.models.user import UserRole
from app.repositories.department_repo import DepartmentRepository
from app.repositories.user_repo import UserRepository
from app.schemas.department_schema import DepartmentCreate


class DepartmentService:
    def __init__(self, db: Database):
        self.department_repo = DepartmentRepository(db)
        self.user_repo = UserRepository(db)

    def create_department(self, payload: DepartmentCreate) -> Department:
        if self.department_repo.get_by_name(payload.name):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department already exists")

        if payload.manager_id is not None:
            manager = self.user_repo.get_by_id(payload.manager_id)
            if not manager or manager.role != UserRole.MANAGER:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid manager")

        department = Department(name=payload.name, manager_id=payload.manager_id)
        return self.department_repo.create(department)

    def assign_manager(self, department_id: int, manager_id: int) -> Department:
        department = self.department_repo.get_by_id(department_id)
        if not department:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")

        manager = self.user_repo.get_by_id(manager_id)
        if not manager or manager.role != UserRole.MANAGER:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid manager")

        manager.department_id = department.id
        self.user_repo.save(manager)
        department.manager_id = manager_id
        return self.department_repo.save(department)
