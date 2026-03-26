from tests.conftest import auth_headers, create_user


def _create_asset(client, admin, tag="ASSET-A1"):
    response = client.post(
        "/itadmin/assets",
        headers=auth_headers(admin["id"], admin["role"]),
        json={
            "asset_tag": tag,
            "asset_type": "LAPTOP",
            "brand": "Dell",
            "model": "Latitude",
            "purchase_date": "2025-01-01",
            "department_id": None,
        },
    )
    return response.json()


def test_assign_asset(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "assign-admin@example.com")
    employee = create_user(client.mock_db, "EMPLOYEE", "assign-emp@example.com")
    asset = _create_asset(client, admin, "ASSET-A2")

    response = client.post(
        "/itadmin/assignments",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"asset_id": asset["id"], "user_id": employee["id"]},
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is True


def test_assign_already_assigned_asset(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "assign-admin2@example.com")
    employee = create_user(client.mock_db, "EMPLOYEE", "assign-emp2@example.com")
    asset = _create_asset(client, admin, "ASSET-A3")

    first = client.post(
        "/itadmin/assignments",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"asset_id": asset["id"], "user_id": employee["id"]},
    )
    second = client.post(
        "/itadmin/assignments",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"asset_id": asset["id"], "user_id": employee["id"]},
    )
    assert first.status_code == 200
    assert second.status_code in (400, 409)


def test_return_asset(client):
    admin = create_user(client.mock_db, "IT_ADMIN", "assign-admin3@example.com")
    employee = create_user(client.mock_db, "EMPLOYEE", "assign-emp3@example.com")
    asset = _create_asset(client, admin, "ASSET-A4")

    assignment = client.post(
        "/itadmin/assignments",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"asset_id": asset["id"], "user_id": employee["id"]},
    ).json()

    returned = client.post(
        f"/itadmin/assignments/{assignment['id']}/return",
        headers=auth_headers(admin["id"], admin["role"]),
        json={"condition_on_return": "GOOD"},
    )
    assert returned.status_code == 200
    assert returned.json()["is_active"] is False
