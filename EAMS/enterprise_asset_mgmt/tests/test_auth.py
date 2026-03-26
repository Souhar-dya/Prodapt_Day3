def test_register_and_login(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Employee One",
            "email": "employee1@example.com",
            "password": "Password123!",
            "department_id": None,
        },
    )
    assert response.status_code == 200
    assert response.json()["email"] == "employee1@example.com"

    login = client.post(
        "/auth/login",
        json={"email": "employee1@example.com", "password": "Password123!"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()
