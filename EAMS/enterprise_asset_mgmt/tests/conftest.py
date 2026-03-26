import os
import sys
from pathlib import Path

import mongomock
import pytest
from fastapi.testclient import TestClient

os.environ["TESTING"] = "true"
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.core.security import create_access_token, hash_password
from app.database.session import get_db
from app.main import app


@pytest.fixture()
def client():
    mock_client = mongomock.MongoClient()
    mock_db = mock_client["eams_test_db"]

    def override_get_db():
        return mock_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        test_client.mock_db = mock_db
        yield test_client

    app.dependency_overrides.clear()


def create_user(db, role: str, email: str, department_id: str | None = None):
    user = {
        "name": role.lower(),
        "email": email,
        "password": hash_password("Password123!"),
        "role": role,
        "department_id": department_id,
        "is_deleted": False,
    }
    inserted = db.users.insert_one(user)
    user["id"] = str(inserted.inserted_id)
    return user


def auth_headers(user_id: str, role: str):
    token = create_access_token(subject=user_id, role=role)
    return {"Authorization": f"Bearer {token}"}
