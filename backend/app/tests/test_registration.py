import pytest

from app.core.config import Settings, settings
from app.models.models import User
from app.tests.test_oauth import provider, register, sign_in  # noqa: F401 - provider is a fixture

ANA = {"email": "ana@example.com", "username": "ana", "password": "password-123"}


@pytest.fixture()
def closed(monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_REGISTRATION", False)


def test_closed_by_default_only_in_production():
    key = "k" * 40
    assert Settings(_env_file=None, APP_ENV="development").registration_open
    assert not Settings(_env_file=None, APP_ENV="production", SECRET_KEY=key).registration_open
    assert Settings(_env_file=None, APP_ENV="production", SECRET_KEY=key, ALLOW_REGISTRATION="true").registration_open


def test_stranger_cannot_claim_a_new_install(client, db, closed, provider):  # noqa: F811
    assert client.get("/api/v1/auth/registration").json() == {"open": False}
    assert client.post("/api/v1/auth/register", json=ANA).status_code == 403
    assert sign_in(client, "github")[0].endswith("oauth_error=closed")
    assert db.query(User).count() == 0


def test_admin_adds_user_who_connects_a_provider(client, monkeypatch, provider):  # noqa: F811
    admin = register(client, "boss@example.com", "boss")
    monkeypatch.setattr(settings, "ALLOW_REGISTRATION", False)
    assert client.post("/api/v1/users", json=ANA, headers=admin).json()["role"] == "developer"
    assert client.post("/api/v1/users", json=ANA, headers=admin).status_code == 400
    token = client.post("/api/v1/auth/login", json=ANA).json()["access_token"]
    ana = {"Authorization": f"Bearer {token}"}
    assert client.post("/api/v1/users", json={**ANA, "role": "admin"}, headers=ana).status_code == 403
    sign_in(client, "github", ana, "connect")
    assert sign_in(client, "github")[0].endswith("/oauth/complete")
