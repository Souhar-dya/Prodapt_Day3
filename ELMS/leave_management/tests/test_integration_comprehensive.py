from fastapi.testclient import TestClient
import mongomock
import pytest

from app.database.session import get_db
from app.main import app


mongo_client = mongomock.MongoClient()
TEST_DB_NAME = "elms_test_integration_comprehensive"


def override_get_db():
    yield mongo_client[TEST_DB_NAME]


client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    app.dependency_overrides[get_db] = override_get_db
    mongo_client.drop_database(TEST_DB_NAME)
    yield
    mongo_client.drop_database(TEST_DB_NAME)
    app.dependency_overrides.clear()


def _register_user(name: str, email: str, password: str, role: str, department_id=None):
    payload = {
        "name": name,
        "email": email,
        "password": password,
        "role": role,
        "department_id": department_id,
    }
    return client.post("/auth/register", json=payload)


def _login(email: str, password: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_full_leave_lifecycle_and_access_controls():
    admin_register = _register_user("System Admin", "sysadmin@example.com", "AdminPass123!", "ADMIN")
    assert admin_register.status_code == 200
    admin_id = admin_register.json()["id"]
    admin_token = _login("sysadmin@example.com", "AdminPass123!")

    invalid_manager_department = client.post(
        "/admin/departments",
        headers=_auth_header(admin_token),
        json={"name": "InvalidDept", "manager_id": 9999},
    )
    assert invalid_manager_department.status_code == 400
    assert invalid_manager_department.json()["detail"] == "Invalid manager"

    create_department = client.post(
        "/admin/departments",
        headers=_auth_header(admin_token),
        json={"name": "IT", "manager_id": None},
    )
    assert create_department.status_code == 200
    department_id = create_department.json()["id"]

    create_manager = client.post(
        "/admin/users",
        headers=_auth_header(admin_token),
        json={
            "name": "IT Manager",
            "email": "it.manager@example.com",
            "password": "ManagerPass123!",
            "role": "MANAGER",
            "department_id": department_id,
        },
    )
    assert create_manager.status_code == 200
    manager_id = create_manager.json()["id"]

    assign_manager = client.put(
        f"/admin/departments/{department_id}/manager",
        headers=_auth_header(admin_token),
        json={"manager_id": manager_id},
    )
    assert assign_manager.status_code == 200
    assert assign_manager.json()["manager_id"] == manager_id

    manager_token = _login("it.manager@example.com", "ManagerPass123!")

    create_employee = _register_user(
        "IT Employee",
        "it.employee@example.com",
        "EmployeePass123!",
        "EMPLOYEE",
        department_id=department_id,
    )
    assert create_employee.status_code == 200
    employee_id = create_employee.json()["id"]

    employee_token = _login("it.employee@example.com", "EmployeePass123!")

    apply_leave = client.post(
        "/employee/leaves",
        headers=_auth_header(employee_token),
        json={
            "start_date": "2026-05-10",
            "end_date": "2026-05-12",
            "reason": "Family event",
        },
    )
    assert apply_leave.status_code == 200
    leave_id = apply_leave.json()["id"]
    assert apply_leave.json()["status"] == "PENDING"

    department_employees = client.get("/manager/employees", headers=_auth_header(manager_token))
    assert department_employees.status_code == 200
    assert any(user["id"] == employee_id for user in department_employees.json())

    department_leaves = client.get("/manager/leaves?page=1&size=10", headers=_auth_header(manager_token))
    assert department_leaves.status_code == 200
    assert department_leaves.json()["total"] == 1
    assert department_leaves.json()["items"][0]["id"] == leave_id

    approve_leave = client.patch(
        f"/manager/leaves/{leave_id}",
        headers=_auth_header(manager_token),
        json={"status": "APPROVED"},
    )
    assert approve_leave.status_code == 200
    assert approve_leave.json()["status"] == "APPROVED"
    assert approve_leave.json()["approved_by"] == manager_id

    employee_leaves = client.get("/employee/leaves", headers=_auth_header(employee_token))
    assert employee_leaves.status_code == 200
    assert employee_leaves.json()[0]["status"] == "APPROVED"

    admin_company_leaves = client.get("/admin/leaves?page=1&size=10", headers=_auth_header(admin_token))
    assert admin_company_leaves.status_code == 200
    assert admin_company_leaves.json()["total"] == 1

    unauthorized_admin_access = client.get("/admin/users", headers=_auth_header(employee_token))
    assert unauthorized_admin_access.status_code == 403

    manager_cannot_create_user = client.post(
        "/admin/users",
        headers=_auth_header(manager_token),
        json={
            "name": "Should Fail",
            "email": "fail@example.com",
            "password": "FailPass123!",
            "role": "EMPLOYEE",
            "department_id": department_id,
        },
    )
    assert manager_cannot_create_user.status_code == 403

    admin_override_rejected = client.patch(
        f"/admin/leaves/{leave_id}",
        headers=_auth_header(admin_token),
        json={"status": "REJECTED"},
    )
    assert admin_override_rejected.status_code == 200
    assert admin_override_rejected.json()["status"] == "REJECTED"
    assert admin_override_rejected.json()["approved_by"] == admin_id
