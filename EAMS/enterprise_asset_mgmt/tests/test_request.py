from tests.conftest import auth_headers, create_user


def _create_available_asset(client, admin, tag="REQ-A1"):
    response = client.post(
        "/itadmin/assets",
        headers=auth_headers(admin["id"], admin["role"]),
        json={
            "asset_tag": tag,
            "asset_type": "LAPTOP",
            "brand": "Lenovo",
            "model": "ThinkPad",
            "purchase_date": "2025-01-01",
            "department_id": None,
        },
    )
    return response.json()


def test_request_asset(client):
    employee = create_user(client.mock_db, "EMPLOYEE", "req-emp@example.com")

    response = client.post(
        "/employee/requests",
        headers=auth_headers(employee["id"], employee["role"]),
        json={"asset_type": "LAPTOP", "reason": "For development work"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "PENDING"


def test_approve_request(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "req-admin@example.com")
    employee = create_user(client.mock_db, "EMPLOYEE", "req-emp2@example.com")
    _create_available_asset(client, admin, "REQ-A2")

    request = client.post(
        "/employee/requests",
        headers=auth_headers(employee["id"], employee["role"]),
        json={"asset_type": "LAPTOP", "reason": "Project"},
    ).json()

    reviewed = client.post(
        f"/itadmin/requests/{request['id']}/review",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"status": "APPROVED"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "APPROVED"


def test_reject_request(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "req-admin2@example.com")
    employee = create_user(client.mock_db, "EMPLOYEE", "req-emp3@example.com")

    request = client.post(
        "/employee/requests",
        headers=auth_headers(employee["id"], employee["role"]),
        json={"asset_type": "LAPTOP", "reason": "Need one"},
    ).json()

    reviewed = client.post(
        f"/itadmin/requests/{request['id']}/review",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"status": "REJECTED"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "REJECTED"
