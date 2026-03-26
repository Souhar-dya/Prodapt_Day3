from fastapi.testclient import TestClient
import mongomock
import pytest

from app.database.session import get_db
from app.main import app


mongo_client = mongomock.MongoClient()
TEST_DB_NAME = "elms_test_leave"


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


def _register_and_login(name: str, email: str, password: str, role: str, department_id=None) -> str:
    register_payload = {
        "name": name,
        "email": email,
        "password": password,
        "role": role,
        "department_id": department_id,
    }
    client.post("/auth/register", json=register_payload)
    login_response = client.post("/auth/login", json={"email": email, "password": password})
    return login_response.json()["access_token"]


def test_apply_leave():
    employee_token = _register_and_login("Emp One", "emp1@example.com", "pass1234", "EMPLOYEE")
    response = client.post(
        "/employee/leaves",
        headers={"Authorization": f"Bearer {employee_token}"},
        json={"start_date": "2026-04-01", "end_date": "2026-04-03", "reason": "Personal"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "PENDING"


def test_approve_leave():
    admin_token = _register_and_login("Admin", "admin@example.com", "pass1234", "ADMIN")
    manager_token = _register_and_login("Manager", "manager@example.com", "pass1234", "MANAGER")

    dep_response = client.post(
        "/admin/departments",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Engineering", "manager_id": None},
    )
    department_id = dep_response.json()["id"]

    manager_user_list = client.get("/admin/users", headers={"Authorization": f"Bearer {admin_token}"}).json()
    manager_id = next(u["id"] for u in manager_user_list if u["email"] == "manager@example.com")

    client.put(
        f"/admin/departments/{department_id}/manager",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"manager_id": manager_id},
    )

    employee_token = _register_and_login("Emp Two", "emp2@example.com", "pass1234", "EMPLOYEE", department_id)
    leave_response = client.post(
        "/employee/leaves",
        headers={"Authorization": f"Bearer {employee_token}"},
        json={"start_date": "2026-04-10", "end_date": "2026-04-12", "reason": "Travel"},
    )
    leave_id = leave_response.json()["id"]

    response = client.patch(
        f"/manager/leaves/{leave_id}",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={"status": "APPROVED"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "APPROVED"


def test_unauthorized_access():
    employee_token = _register_and_login("Emp Three", "emp3@example.com", "pass1234", "EMPLOYEE")
    response = client.get("/admin/users", headers={"Authorization": f"Bearer {employee_token}"})
    assert response.status_code == 403
