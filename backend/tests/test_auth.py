from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register_and_login_flow() -> None:
    register_response = client.post(
        "/auth/register",
        json={"username": "testuser", "email": "test@example.com", "password": "testpass123", "role": "librarian"},
    )
    assert register_response.status_code == 201
    assert register_response.json()["username"] == "testuser"

    login_response = client.post(
        "/auth/login",
        json={"username": "testuser", "password": "testpass123"},
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert "access_token" in tokens
    assert tokens["token_type"] == "bearer"

    protected_response = client.get(
        "/api/v1/members",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert protected_response.status_code == 200
