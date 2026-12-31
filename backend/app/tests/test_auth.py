from fastapi.testclient import TestClient


def test_health(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_register_login_me(client: TestClient):
    r = client.post("/api/v1/auth/register", json={"email": "u1@example.com", "username": "user1", "password": "Password123!"})
    assert r.status_code == 201
    data = r.json()
    assert data["username"] == "user1"

    r = client.post("/api/v1/auth/login", json={"username": "user1", "password": "Password123!"})
    assert r.status_code == 200
    tokens = r.json()
    assert "access_token" in tokens

    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert r.status_code == 200
    assert r.json()["username"] == "user1"


def test_protected_requires_auth(client: TestClient):
    r = client.get("/api/v1/applications")
    assert r.status_code == 401
