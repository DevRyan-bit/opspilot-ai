import pytest

from app.api.v1 import auth
from app.core.config import Settings
from app.core.ratelimit import FailureLimiter
from app.tests.test_api import auth_header


@pytest.fixture()
def users(client):
    return auth_header(client), auth_header(client, "dev1", "dev1@example.com"), auth_header(client, "dev2", "dev2@example.com")


def test_only_owner_or_admin_changes_application(client, users):
    admin, owner, other = users
    url = "/api/v1/applications/" + client.post("/api/v1/applications", json={"name": "a"}, headers=owner).json()["id"]
    assert client.patch(url, json={"name": "b"}, headers=other).status_code == 403
    assert client.delete(url, headers=other).status_code == 403
    assert client.patch(url, json={"name": "b"}, headers=owner).status_code == 200
    assert client.delete(url, headers=admin).status_code == 204


def test_developers_cannot_list_users(client, users):
    admin, dev, _ = users
    assert client.get("/api/v1/users", headers=dev).status_code == 403
    assert client.get("/api/v1/users", headers=admin).status_code == 200


def test_rejects_invalid_values(client, users):
    admin, dev, _ = users
    dep = client.post("/api/v1/deployments", json={}, headers=dev).json()["id"]
    assert client.post(f"/api/v1/deployments/{dep}/status?status_value=banana", headers=dev).status_code == 422
    assert client.post("/api/v1/security/scans/ingest", json={"tool": "trivy", "counts": {"high": "abc"}}, headers=dev).status_code == 422
    me = client.get("/api/v1/auth/me", headers=dev).json()["id"]
    assert client.patch(f"/api/v1/users/{me}", json={"role": "root"}, headers=admin).status_code == 422


def test_rollback_restores_previous_image(client, users):
    dev = users[1]

    def deploy(tag):
        dep = client.post("/api/v1/deployments", json={"image_tag": tag}, headers=dev).json()["id"]
        client.post(f"/api/v1/deployments/{dep}/status?status_value=success", headers=dev)
        return dep

    first = deploy("app:v1")
    assert client.post(f"/api/v1/deployments/{first}/rollback", headers=dev).status_code == 409
    second = deploy("app:v2")
    rollback = client.post(f"/api/v1/deployments/{second}/rollback", headers=dev).json()
    assert (rollback["image_tag"], rollback["status"]) == ("app:v1", "pending")
    assert client.post(f"/api/v1/deployments/{second}/rollback", headers=dev).status_code == 409


def test_login_blocked_after_repeated_failures(client, users, monkeypatch):
    monkeypatch.setattr(auth, "login_limiter", FailureLimiter("redis://127.0.0.1:1/0", limit=3, window=60))

    def login(password):
        return client.post("/api/v1/auth/login", json={"username": "dev1", "password": password}).status_code

    assert [login("wrong") for _ in range(4)] == [401, 401, 401, 429]
    assert login("Password123!") == 429


def test_refresh_returns_working_token(client, users):
    tokens = client.post("/api/v1/auth/login", json={"username": "dev1", "password": "Password123!"}).json()
    new = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).json()
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new['access_token']}"}).status_code == 200
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["access_token"]}).status_code == 401


def test_production_refuses_default_secret():
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(APP_ENV="production", SECRET_KEY="change-me-in-production")
