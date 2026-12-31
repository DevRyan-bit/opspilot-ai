from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from app.core.config import settings
from app.models.models import OAuthIdentity, User
from app.services import oauth

BASE = "/api/v1/auth/oauth"
RESPONSES = {
    "https://openidconnect.googleapis.com/v1/userinfo": {"sub": "g-1", "email": "ana@example.com", "email_verified": True},
    "https://api.github.com/user": {"id": 42, "login": "ana-dev"},
    "https://api.github.com/user/emails": [
        {"email": "old@example.com", "primary": False, "verified": True},
        {"email": "ana@example.com", "primary": True, "verified": True},
    ],
    "https://api.bitbucket.org/2.0/user": {"uuid": "{b-1}", "nickname": "ana b"},
    "https://api.bitbucket.org/2.0/user/emails": {"values": [{"email": "ana@example.com", "is_primary": True, "is_confirmed": True}]},
    "https://graph.microsoft.com/oidc/userinfo": {"sub": "m-1", "email": "ana@example.com"},
}


@pytest.fixture()
def provider(client, monkeypatch):
    """Fake providers. Returns the mutable profile responses and the token requests received."""
    responses, token_requests = dict(RESPONSES), []
    for key in oauth.PROVIDERS:
        monkeypatch.setattr(settings, f"OAUTH_{key.upper()}_CLIENT_ID", f"{key}-id")
        monkeypatch.setattr(settings, f"OAUTH_{key.upper()}_CLIENT_SECRET", f"{key}-secret")

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            token_requests.append(request)
            if b"code=bad" in request.content:
                return httpx.Response(200, json={"error": "bad_verification_code"})
            return httpx.Response(200, json={"access_token": "provider-token"})
        assert request.headers["authorization"] == "Bearer provider-token"
        return httpx.Response(200, json=responses[str(request.url)])

    real = httpx.Client
    monkeypatch.setattr(oauth.httpx, "Client", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    return responses, token_requests


def sign_in(client, key, headers=None, action="start", **override):
    url = client.post(f"{BASE}/{key}/{action}", headers=headers).json()["url"]
    query = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
    params = {"code": "good", "state": query["state"], **override}
    return client.get(f"{BASE}/{key}/callback", params=params, follow_redirects=False).headers["location"], query


def me(client):
    token = client.post(f"{BASE}/complete").json()["access_token"]
    return client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}).json()


def register(client, email="ana@example.com", username="existing"):
    body = {"email": email, "username": username, "password": "password-123"}
    client.post("/api/v1/auth/register", json=body)
    return {"Authorization": f"Bearer {client.post('/api/v1/auth/login', json=body).json()['access_token']}"}


@pytest.mark.parametrize(("key", "username"), [("google", "ana"), ("github", "ana-dev"), ("bitbucket", "anab"), ("microsoft", "ana")])
def test_creates_account_then_signs_in_to_it_again(client, db, provider, key, username):
    register(client, "first@example.com", "first")
    location, query = sign_in(client, key)
    assert location == "http://localhost:5173/oauth/complete"
    assert query["redirect_uri"] == f"http://localhost:5173/api/v1/auth/oauth/{key}/callback"
    first = me(client)
    assert (first["email"], first["username"], first["role"]) == ("ana@example.com", username, "developer")
    sign_in(client, key)
    assert me(client)["id"] == first["id"]
    assert db.query(User).count() == 2
    assert ("code_challenge" in query) == (b"code_verifier" in provider[1][0].content) == (key != "bitbucket")


def test_matching_email_never_opens_existing_account(client, db, provider):
    register(client, "Ana@example.com")
    assert sign_in(client, "microsoft")[0].endswith("/login?oauth_error=email_exists")
    assert client.post(f"{BASE}/complete").status_code == 401
    assert db.query(OAuthIdentity).count() == 0


def test_connect_from_settings_then_sign_in(client, provider):
    headers = register(client)
    assert sign_in(client, "github", headers, "connect")[0].endswith("/settings")
    assert client.get(f"{BASE}/connected", headers=headers).json() == ["github"]
    client.cookies.clear()
    sign_in(client, "github")
    assert me(client)["username"] == "existing"


def test_connect_refuses_identity_of_another_user(client, provider):
    sign_in(client, "github")
    headers = register(client, "other@example.com", "other")
    assert sign_in(client, "github", headers, "connect")[0].endswith("/settings?oauth_error=in_use")
    assert client.get(f"{BASE}/connected", headers=headers).json() == []
    assert client.post(f"{BASE}/github/connect").status_code == 401


def test_rejects_callback_from_another_browser_or_provider(client, provider):
    assert sign_in(client, "google", state="forged")[0].endswith("oauth_error=expired")
    state = sign_in(client, "google")[1]["state"]  # its cookie is gone after one use
    for key in ("google", "github"):
        assert client.get(f"{BASE}/{key}/callback", params={"code": "good", "state": state}, follow_redirects=False).headers["location"].endswith("=expired")
    client.post(f"{BASE}/google/start")
    assert client.get(f"{BASE}/github/callback", params={"code": "good", "state": "é"}, follow_redirects=False).headers["location"].endswith("=expired")


def test_reports_cancelled_failed_and_unverified(client, db, provider):
    assert sign_in(client, "google", code="", error="access_denied")[0].endswith("=cancelled")
    assert sign_in(client, "github", code="bad")[0].endswith("=provider_error")
    provider[0]["https://openidconnect.googleapis.com/v1/userinfo"] = {"sub": "g-1", "email": "ana@example.com", "email_verified": False}
    assert sign_in(client, "google")[0].endswith("=no_email")
    provider[0]["https://api.github.com/user/emails"] = []
    assert sign_in(client, "github")[0].endswith("=no_email")
    assert db.query(User).count() == 0


def test_inactive_user_cannot_sign_in(client, db, provider):
    sign_in(client, "google")
    db.query(User).update({"is_active": False})
    db.commit()
    assert client.post(f"{BASE}/complete").status_code == 401
    assert sign_in(client, "google")[0].endswith("=inactive")


def test_cookies_are_not_access_tokens(client, provider):
    response = client.post(f"{BASE}/google/start")
    assert "HttpOnly" in response.headers["set-cookie"]
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {client.cookies['oauth_flow']}"}).status_code == 401


def test_only_configured_providers_are_offered(client, monkeypatch):
    assert client.get(f"{BASE}/providers").json() == []
    assert client.post(f"{BASE}/google/start").status_code == 404
    monkeypatch.setattr(settings, "OAUTH_GITHUB_CLIENT_ID", "id")
    monkeypatch.setattr(settings, "OAUTH_GITHUB_CLIENT_SECRET", "secret")
    assert client.get(f"{BASE}/providers").json() == [{"id": "github", "name": "GitHub"}]
