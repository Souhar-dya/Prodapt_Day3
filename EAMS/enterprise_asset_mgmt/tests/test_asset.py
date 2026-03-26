from tests.conftest import auth_headers, create_user


def test_create_asset(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "itadmin@example.com")
    response = client.post(
        "/itadmin/assets",
        headers=auth_headers(admin["id"], admin["role"]),
        json={
            "asset_tag": "LP-0001",
            "asset_type": "LAPTOP",
            "brand": "Dell",
            "model": "Latitude",
            "purchase_date": "2025-01-01",
            "department_id": None,
        },
    )
    assert response.status_code == 200
    assert response.json()["asset_tag"] == "LP-0001"


def test_duplicate_asset_tag(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "itadmin2@example.com")
    payload = {
        "asset_tag": "LP-0002",
        "asset_type": "LAPTOP",
        "brand": "HP",
        "model": "ProBook",
        "purchase_date": "2025-01-01",
        "department_id": None,
    }
    first = client.post("/itadmin/assets", headers=auth_headers(admin["id"], admin["role"]), json=payload)
    second = client.post("/itadmin/assets", headers=auth_headers(admin["id"], admin["role"]), json=payload)

    assert first.status_code == 200
    assert second.status_code == 409


def test_unauthorized_asset_creation(client):
    employee = create_user(client.mock_db, "EMPLOYEE", "employee@example.com")
    response = client.post(
        "/itadmin/assets",
        headers=auth_headers(employee["id"], employee["role"]),
        json={
            "asset_tag": "LP-0003",
            "asset_type": "LAPTOP",
            "brand": "Lenovo",
            "model": "ThinkPad",
            "purchase_date": "2025-01-01",
            "department_id": None,
        },
    )
    assert response.status_code == 403
