import pytest


async def _register_and_login(client, email: str, password: str, role: str = "employee"):
    register_response = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "role": role},
    )
    assert register_response.status_code == 201

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    return token


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_swagger_contract_and_health(client):
    health = await client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    openapi = await client.get("/openapi.json")
    assert openapi.status_code == 200
    paths = openapi.json()["paths"]

    expected_paths = {
        "/health",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/token",
        "/api/v1/employees/me",
        "/api/v1/employees",
        "/api/v1/records",
        "/api/v1/records/my",
        "/api/v1/records/{record_id}/approve",
        "/api/v1/records/{record_id}/reject",
        "/api/v1/admin/employees",
        "/api/v1/admin/employees/{employee_id}",
        "/api/v1/admin/reports",
    }
    assert expected_paths.issubset(set(paths.keys()))


@pytest.mark.asyncio
async def test_auth_and_profile_endpoints(client):
    password = "Password123"
    email = "authprofile@example.com"

    register_response = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "role": "employee"},
    )
    assert register_response.status_code == 201

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = _auth_headers(token)

    token_response = await client.post(
        "/api/v1/auth/token",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert token_response.status_code == 200
    assert "access_token" in token_response.json()

    profile_response = await client.get("/api/v1/employees/me", headers=headers)
    assert profile_response.status_code == 200
    assert profile_response.json()["department"] == "General"

    update_response = await client.put(
        "/api/v1/employees/me",
        headers=headers,
        json={"name": "Auth Profile User", "department": "QA"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Auth Profile User"
    assert update_response.json()["department"] == "QA"


@pytest.mark.asyncio
async def test_admin_employee_records_endpoints(client):
    admin_token = await _register_and_login(
        client,
        email="admin-integration@example.com",
        password="Password123",
        role="admin",
    )
    admin_headers = _auth_headers(admin_token)

    manager_create = await client.post(
        "/api/v1/admin/employees",
        headers=admin_headers,
        json={
            "email": "manager-integration@example.com",
            "password": "Password123",
            "role": "manager",
            "name": "Manager Integration",
            "department": "Engineering",
        },
    )
    assert manager_create.status_code == 201
    manager_employee = manager_create.json()

    employee_create = await client.post(
        "/api/v1/admin/employees",
        headers=admin_headers,
        json={
            "email": "employee-integration@example.com",
            "password": "Password123",
            "role": "employee",
            "name": "Employee Integration",
            "department": "Engineering",
            "manager_id": manager_employee["user_id"],
        },
    )
    assert employee_create.status_code == 201
    employee = employee_create.json()

    manager_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager-integration@example.com", "password": "Password123"},
    )
    assert manager_login.status_code == 200
    manager_headers = _auth_headers(manager_login.json()["access_token"])

    employee_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "employee-integration@example.com", "password": "Password123"},
    )
    assert employee_login.status_code == 200
    employee_headers = _auth_headers(employee_login.json()["access_token"])

    manager_team = await client.get("/api/v1/employees", headers=manager_headers)
    assert manager_team.status_code == 200
    assert len(manager_team.json()) == 1
    assert manager_team.json()[0]["id"] == employee["id"]

    attendance_create = await client.post(
        "/api/v1/records",
        headers=employee_headers,
        json={"type": "attendance", "date": "2026-03-26"},
    )
    assert attendance_create.status_code == 201
    assert attendance_create.json()["status"] == "approved"

    leave_create = await client.post(
        "/api/v1/records",
        headers=employee_headers,
        json={"type": "leave", "from_date": "2026-04-01", "to_date": "2026-04-03"},
    )
    assert leave_create.status_code == 201
    assert leave_create.json()["status"] == "pending"
    leave_record_id = leave_create.json()["id"]

    my_records = await client.get("/api/v1/records/my", headers=employee_headers)
    assert my_records.status_code == 200
    assert len(my_records.json()) == 2

    filtered_records = await client.get(
        "/api/v1/records",
        headers=employee_headers,
        params={"type": "leave", "status": "pending"},
    )
    assert filtered_records.status_code == 200
    assert len(filtered_records.json()) == 1
    assert filtered_records.json()[0]["id"] == leave_record_id

    update_employee = await client.put(
        f"/api/v1/admin/employees/{employee['id']}",
        headers=admin_headers,
        json={"department": "Platform", "manager_id": manager_employee["id"]},
    )
    assert update_employee.status_code == 200
    assert update_employee.json()["department"] == "Platform"
    assert update_employee.json()["manager_id"] == manager_employee["id"]

    approve_response = await client.put(
        f"/api/v1/records/{leave_record_id}/approve",
        headers=manager_headers,
    )
    assert approve_response.status_code == 200
    assert approve_response.json()["status"] == "approved"

    leave_create_2 = await client.post(
        "/api/v1/records",
        headers=employee_headers,
        json={"type": "leave", "from_date": "2026-05-01", "to_date": "2026-05-03"},
    )
    assert leave_create_2.status_code == 201
    second_leave_id = leave_create_2.json()["id"]

    reject_response = await client.put(
        f"/api/v1/records/{second_leave_id}/reject",
        headers=manager_headers,
    )
    assert reject_response.status_code == 200
    assert reject_response.json()["status"] == "rejected"

    reports = await client.get("/api/v1/admin/reports", headers=admin_headers)
    assert reports.status_code == 200
    report_json = reports.json()
    assert report_json["total_employees"] == 3
    assert report_json["attendance_count"] == 1
    assert report_json["leave"]["approved"] == 1
    assert report_json["leave"]["rejected"] == 1

    delete_employee = await client.delete(
        f"/api/v1/admin/employees/{employee['id']}",
        headers=admin_headers,
    )
    assert delete_employee.status_code == 204