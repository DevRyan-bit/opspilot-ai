"""OAuth sign-in with Google, GitHub, Bitbucket and Microsoft (authorization code flow)."""
import base64
import hashlib
from dataclasses import dataclass, field
from urllib.parse import urlencode

import httpx
from pydantic import EmailStr, TypeAdapter, ValidationError

from app.core.config import settings


class OAuthError(Exception):
    """`code` is sent to the frontend, which has a message for each one."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(detail or code)
        self.code = code


@dataclass(frozen=True)
class Identity:
    subject: str
    email: str
    username: str


@dataclass(frozen=True)
class Provider:
    name: str
    authorize_url: str
    token_url: str
    scope: str = ""
    pkce: bool = True
    params: dict[str, str] = field(default_factory=dict)


PROVIDERS = {
    "google": Provider(
        "Google", "https://accounts.google.com/o/oauth2/v2/auth", "https://oauth2.googleapis.com/token",
        "openid email profile", params={"prompt": "select_account"},
    ),
    "github": Provider(
        "GitHub", "https://github.com/login/oauth/authorize", "https://github.com/login/oauth/access_token", "read:user user:email",
    ),
    # Bitbucket takes its scopes from the OAuth consumer, and does not document PKCE.
    "bitbucket": Provider(
        "Bitbucket", "https://bitbucket.org/site/oauth2/authorize", "https://bitbucket.org/site/oauth2/access_token", pkce=False,
    ),
    "microsoft": Provider(
        "Microsoft", "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize",
        "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
        "openid email profile", params={"prompt": "select_account"},
    ),
}


def credentials(key: str) -> tuple[str, str]:
    prefix = f"OAUTH_{key.upper()}_CLIENT_"
    return getattr(settings, prefix + "ID"), getattr(settings, prefix + "SECRET")


def enabled_providers() -> dict[str, Provider]:
    return {key: provider for key, provider in PROVIDERS.items() if all(credentials(key))}


def callback_url(key: str) -> str:
    return f"{settings.PUBLIC_URL.rstrip('/')}{settings.API_V1_PREFIX}/auth/oauth/{key}/callback"


def authorize_url(key: str, state: str, verifier: str) -> str:
    provider = PROVIDERS[key]
    params = {"client_id": credentials(key)[0], "redirect_uri": callback_url(key), "response_type": "code", "state": state, **provider.params}
    if provider.scope:
        params["scope"] = provider.scope
    if provider.pkce:
        digest = hashlib.sha256(verifier.encode()).digest()
        params |= {"code_challenge": base64.urlsafe_b64encode(digest).rstrip(b"=").decode(), "code_challenge_method": "S256"}
    return f"{provider.authorize_url.format(tenant=settings.OAUTH_MICROSOFT_TENANT)}?{urlencode(params)}"


def fetch_identity(key: str, code: str, verifier: str) -> Identity:
    """Exchange the code from the callback and look up who signed in."""
    try:
        with httpx.Client(timeout=15) as client:
            token = _exchange_code(client, key, code, verifier)
            client.headers["Authorization"] = f"Bearer {token}"
            subject, email, username = _PROFILES[key](client)
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise OAuthError("provider_error", f"{type(exc).__name__}: {exc}") from exc
    try:
        email = TypeAdapter(EmailStr).validate_python(email)
    except ValidationError as exc:
        raise OAuthError("no_email") from exc
    return Identity(subject, email, username or email.split("@")[0])


def _exchange_code(client: httpx.Client, key: str, code: str, verifier: str) -> str:
    provider = PROVIDERS[key]
    client_id, secret = credentials(key)
    data = {"grant_type": "authorization_code", "code": code, "redirect_uri": callback_url(key)}
    auth = None
    if key == "bitbucket":
        auth = (client_id, secret)
    else:
        data |= {"client_id": client_id, "client_secret": secret}
    if provider.pkce:
        data["code_verifier"] = verifier
    url = provider.token_url.format(tenant=settings.OAUTH_MICROSOFT_TENANT)
    body = client.post(url, data=data, auth=auth, headers={"Accept": "application/json"}).json()
    if not body.get("access_token"):  # GitHub reports errors with status 200
        raise OAuthError("provider_error", f"token request refused: {body.get('error')} {body.get('error_description', '')}")
    return body["access_token"]


def _get(client: httpx.Client, url: str):
    response = client.get(url)
    response.raise_for_status()
    return response.json()


def _google(client: httpx.Client) -> tuple[str, str | None, str | None]:
    me = _get(client, "https://openidconnect.googleapis.com/v1/userinfo")
    return me["sub"], me.get("email") if me.get("email_verified") in (True, "true") else None, None


def _github(client: httpx.Client) -> tuple[str, str | None, str | None]:
    me = _get(client, "https://api.github.com/user")
    emails = _get(client, "https://api.github.com/user/emails")
    # The numeric ID is permanent; a login can be renamed and then taken by someone else.
    return str(me["id"]), next((e["email"] for e in emails if e["primary"] and e["verified"]), None), me["login"]


def _bitbucket(client: httpx.Client) -> tuple[str, str | None, str | None]:
    me = _get(client, "https://api.bitbucket.org/2.0/user")
    emails = _get(client, "https://api.bitbucket.org/2.0/user/emails")["values"]
    return me["uuid"], next((e["email"] for e in emails if e["is_primary"] and e["is_confirmed"]), None), me.get("nickname")


def _microsoft(client: httpx.Client) -> tuple[str, str | None, str | None]:
    # Microsoft does not guarantee this address was verified. It is only a contact detail: accounts are matched by `sub`.
    me = _get(client, "https://graph.microsoft.com/oidc/userinfo")
    return me["sub"], me.get("email"), None


_PROFILES = {"google": _google, "github": _github, "bitbucket": _bitbucket, "microsoft": _microsoft}
