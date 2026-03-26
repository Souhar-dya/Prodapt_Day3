import pytest


@pytest.mark.asyncio
async def test_employee_creation(client):
    register = await client.post(
        "/api/v1/auth/register",
        json={"email": "employee@example.com", "password": "Password123", "role": "employee"},
    )
    assert register.status_code == 201

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "employee@example.com", "password": "Password123"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


@pytest.mark.asyncio
async def test_leave_approval_flow(client):
    admin_register = await client.post(
        "/api/v1/auth/register",
        json={"email": "admin@example.com", "password": "Password123", "role": "admin"},
    )
    assert admin_register.status_code == 201

    admin_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "Password123"},
    )
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    manager_create = await client.post(
        "/api/v1/admin/employees",
        headers=admin_headers,
        json={
            "email": "manager@example.com",
            "password": "Password123",
            "role": "manager",
            "name": "Manager One",
            "department": "Engineering",
        },
    )
    assert manager_create.status_code == 201
    manager_employee_id = manager_create.json()["id"]

    manager_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@example.com", "password": "Password123"},
    )
    manager_token = manager_login.json()["access_token"]
    manager_headers = {"Authorization": f"Bearer {manager_token}"}

    employee_create = await client.post(
        "/api/v1/admin/employees",
        headers=admin_headers,
        json={
            "email": "employee2@example.com",
            "password": "Password123",
            "role": "employee",
            "name": "Employee Two",
            "department": "Engineering",
            "manager_id": manager_employee_id,
        },
    )
    assert employee_create.status_code == 201

    employee_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "employee2@example.com", "password": "Password123"},
    )
    employee_token = employee_login.json()["access_token"]
    employee_headers = {"Authorization": f"Bearer {employee_token}"}

    leave_apply = await client.post(
        "/api/v1/records",
        headers=employee_headers,
        json={"type": "leave", "from_date": "2026-04-01", "to_date": "2026-04-03"},
    )
    assert leave_apply.status_code == 201
    record_id = leave_apply.json()["id"]

    approve = await client.put(f"/api/v1/records/{record_id}/approve", headers=manager_headers)
    assert approve.status_code == 200
    assert approve.json()["status"] == "approved"


@pytest.mark.asyncio
async def test_attendance_tracking(client):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "attendance@example.com", "password": "Password123", "role": "employee"},
    )
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "attendance@example.com", "password": "Password123"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    create_attendance = await client.post(
        "/api/v1/records",
        headers=headers,
        json={"type": "attendance", "date": "2026-03-25"},
    )
    assert create_attendance.status_code == 201
    assert create_attendance.json()["status"] == "approved"

    my_records = await client.get("/api/v1/records/my", headers=headers)
    assert my_records.status_code == 200
    assert len(my_records.json()) == 1
