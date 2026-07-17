from __future__ import annotations

from fastapi.testclient import TestClient


def get_token(client: TestClient, username: str = "admin", password: str = "admin123") -> str:
    response = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth_header(client: TestClient) -> dict[str, str]:
    return {"Authorization": f"Bearer {get_token(client)}"}


def test_default_admin_can_login(client: TestClient) -> None:
    token = get_token(client)
    assert isinstance(token, str) and len(token) > 0


def test_login_with_wrong_password_is_unauthorized(client: TestClient) -> None:
    response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "wrong"},
    )
    assert response.status_code == 401


def test_register_and_login_new_user(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={"username": "alice", "password": "s3cret", "full_name": "Alice"},
    )
    assert response.status_code == 201, response.text
    assert response.json()["username"] == "alice"

    token = get_token(client, "alice", "s3cret")
    assert isinstance(token, str) and len(token) > 0


def test_register_duplicate_username_conflict(client: TestClient) -> None:
    client.post("/auth/register", json={"username": "bob", "password": "pw"})
    response = client.post("/auth/register", json={"username": "bob", "password": "pw"})
    assert response.status_code == 409


def test_me_requires_authentication(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401

    response = client.get("/auth/me", headers=auth_header(client))
    assert response.status_code == 200
    assert response.json()["username"] == "admin"
