
from fastapi.testclient import TestClient

from app.models.user import UserRole
from tests.conftest import auth_headers, create_user


def test_all_api_routes_as_superadmin(client: TestClient):
    db = client.mock_db
    superadmin = create_user(db, role=UserRole.SUPERADMIN.value, email="super@example.com")
    headers = auth_headers(superadmin["id"], superadmin["role"])

    
    # Create Department
    dept_res = client.post(
        "/superadmin/departments",
        json={"name": "Engineering", "description": "Core tech team"},
        headers=headers,
    )
    assert dept_res.status_code in (200, 201), f"Failed to create dept: {dept_res.text}"
    dept_id = dept_res.json().get("id") or dept_res.json().get("_id")

    # List Departments
    depts_res = client.get("/superadmin/departments", headers=headers)
    assert depts_res.status_code == 200, f"Failed to list depts: {depts_res.text}"

    user_res = client.post(
        "/superadmin/users",
        json={
            "name": "IT Guy",
            "email": "it@example.com",
            "password": "Password123!",
            "role": UserRole.IT_ADMIN.value,
            "department_id": dept_id
        },
        headers=headers,
    )
    assert user_res.status_code in (200, 201), f"Failed to create user: {user_res.text}"

    # List Users
    users_res = client.get("/superadmin/users", headers=headers)
    assert users_res.status_code == 200, f"Failed to list users: {users_res.text}"

    it_admin_id = user_res.json().get("id") or user_res.json().get("_id")

    # Manager User
    manager = create_user(db, role=UserRole.MANAGER.value, email="manager@example.com", department_id=dept_id)
    # Employee User
    employee = create_user(db, role=UserRole.EMPLOYEE.value, email="emp@example.com", department_id=dept_id)

    # --- Test IT ADMIN Routes ---
    it_headers = auth_headers(it_admin_id, UserRole.IT_ADMIN.value)

    # Create Asset
    asset_res = client.post(
        "/itadmin/assets",
        json={
            "asset_tag": "ASSET-1234",
            "asset_type": "LAPTOP",
            "model": "ThinkPad",
            "brand": "Lenovo",
            "condition": "New",
            "purchase_date": "2023-01-01",
            "status": "Available",
        },
        headers=it_headers,
    )
    assert asset_res.status_code in (200, 201), f"Failed to create asset: {asset_res.text}"
    asset_id = asset_res.json().get("id") or asset_res.json().get("_id")

    # --- Test EMPLOYEE Routes ---
    emp_headers = auth_headers(employee["id"], UserRole.EMPLOYEE.value)

    # Request Asset
    req_res = client.post(
        "/employee/requests",
        json={
            "asset_type": "LAPTOP",
            "reason": "Need for project",
        },
        headers=emp_headers,
    )
    assert req_res.status_code in (200, 201), f"Failed to request asset: {req_res.text}"
    req_id = req_res.json().get("id") or req_res.json().get("_id")

    # --- Test MANAGER Routes ---
    mgr_headers = auth_headers(manager["id"], UserRole.MANAGER.value)

    # List department assets
    mgr_assets = client.get("/manager/assets", headers=mgr_headers)
    assert mgr_assets.status_code == 200, f"Failed to list department assets: {mgr_assets.text}"

    # Review request via IT Admin
    review_res = client.post(
        f"/itadmin/requests/{req_id}/review",
        json={"status": "APPROVED"},
        headers=it_headers,
    )
    assert review_res.status_code == 200, f"Failed to approve request: {review_res.text}"

    
    second_asset_res = client.post(
        "/itadmin/assets",
        json={
            "asset_tag": "ASSET-5678",
            "asset_type": "LAPTOP",
            "model": "XPS 13",
            "brand": "Dell",
            "condition": "New",
            "purchase_date": "2023-02-01",
            "status": "Available",
        },
        headers=it_headers,
    )
    assert second_asset_res.status_code in (200, 201), f"Failed to create second asset: {second_asset_res.text}"
    second_asset_id = second_asset_res.json().get("id") or second_asset_res.json().get("_id")

    # --- Test IT ADMIN (Assign Asset) ---
    assign_res = client.post(
        "/itadmin/assignments",
        json={
            "asset_id": second_asset_id,
            "user_id": employee["id"],
        },
        headers=it_headers,
    )
    assert assign_res.status_code in (200, 201), f"Failed to assign asset: {assign_res.text}"
