from fastapi.testclient import TestClient

from app.db.seed import seed_initial_data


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


def test_register_with_details_of_two_existing_users(client: TestClient):
    def register(name, email):
        return client.post("/api/v1/auth/register", json={"email": f"{email}@example.com", "username": name, "password": "password-123"})

    assert register("first", "first").status_code == register("second", "second").status_code == 201
    response = register("second", "first")
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_seeded_admin_can_sign_in(client: TestClient, db, monkeypatch):
    monkeypatch.setenv("SEED_ADMIN_PASSWORD", "password-123")
    seed_initial_data(db)
    seed_initial_data(db)
    token = client.post("/api/v1/auth/login", json={"username": "admin", "password": "password-123"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/auth/me", headers=headers).json()["role"] == "admin"
    assert len(client.get("/api/v1/users", headers=headers).json()) == 1
