from fastapi.testclient import TestClient
import mongomock
import pytest

from app.database.session import get_db
from app.main import app


mongo_client = mongomock.MongoClient()
TEST_DB_NAME = "elms_test_auth"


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


def test_register_user():
    response = client.post(
        "/auth/register",
        json={
            "name": "Alice Employee",
            "email": "alice@example.com",
            "password": "strong-pass-123",
            "role": "EMPLOYEE",
            "department_id": None,
        },
    )
    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"


def test_login_user():
    response = client.post("/auth/login", json={"email": "alice@example.com", "password": "strong-pass-123"})
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_invalid_login():
    response = client.post("/auth/login", json={"email": "alice@example.com", "password": "bad-pass"})
    assert response.status_code == 401
