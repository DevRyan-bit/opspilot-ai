"""Sign in with an external provider.

1. The frontend calls start (or connect, when signed in) and sends the browser to the returned URL.
2. The provider sends the browser to callback, which finds or creates the user and sets a one-minute cookie.
3. The frontend calls complete to exchange that cookie for the usual tokens, so tokens never appear in a URL.
"""
import re
import secrets
from datetime import timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity
from app.api.v1.auth import issue_tokens
from app.core.config import settings
from app.core.logging import get_logger
from app.core.security import create_token, decode_token, get_password_hash
from app.db.session import get_db
from app.models.models import OAuthIdentity, User
from app.schemas.schemas import OAuthProviderOut, OAuthStart, Token
from app.services import oauth
from app.services.oauth import Identity, OAuthError

router = APIRouter(prefix="/auth/oauth", tags=["auth"])
logger = get_logger("opspilot.oauth")

FLOW_COOKIE = "oauth_flow"
TICKET_COOKIE = "oauth_ticket"
COOKIE_PATH = f"{settings.API_V1_PREFIX}/auth/oauth"


def _set_cookie(response: Response, name: str, subject: str, lifetime: timedelta, extra: dict) -> None:
    response.set_cookie(
        name, create_token(subject, name, extra, lifetime), max_age=int(lifetime.total_seconds()), path=COOKIE_PATH,
        httponly=True, samesite="lax", secure=settings.PUBLIC_URL.startswith("https://"),
    )


def _read_cookie(request: Request, name: str) -> dict:
    data = decode_token(request.cookies.get(name, "")) or {}
    return data if data.get("type") == name else {}


def _begin(provider: str, response: Response, connect_user: str) -> OAuthStart:
    if provider not in oauth.enabled_providers():
        raise HTTPException(status_code=404, detail="This sign-in provider is not set up")
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    # Ties the callback to this browser, so nobody can finish a sign-in that someone else started.
    _set_cookie(response, FLOW_COOKIE, connect_user, timedelta(minutes=10), {"provider": provider, "state": state, "verifier": verifier})
    return OAuthStart(url=oauth.authorize_url(provider, state, verifier))


@router.get("/providers", response_model=list[OAuthProviderOut])
def providers():
    return [{"id": key, "name": p.name} for key, p in oauth.enabled_providers().items()]


@router.get("/connected", response_model=list[str])
def connected(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(select(OAuthIdentity.provider).where(OAuthIdentity.user_id == user.id)).scalars().all()


@router.post("/complete", response_model=Token)
def complete(request: Request, response: Response, db: Session = Depends(get_db)):
    ticket = _read_cookie(request, TICKET_COOKIE)
    user = db.get(User, UUID(ticket["sub"])) if ticket else None
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Sign-in expired; try again")
    response.delete_cookie(TICKET_COOKIE, path=COOKIE_PATH)
    return issue_tokens(db, user, request.client.host if request.client else "unknown", ticket["provider"])


@router.post("/{provider}/start", response_model=OAuthStart)
def start(provider: str, response: Response):
    return _begin(provider, response, "")


@router.post("/{provider}/connect", response_model=OAuthStart)
def connect(provider: str, response: Response, user: User = Depends(get_current_user)):
    return _begin(provider, response, str(user.id))


@router.get("/{provider}/callback", include_in_schema=False)
def callback(provider: str, request: Request, code: str = "", state: str = "", error: str = "", db: Session = Depends(get_db)):
    flow = _read_cookie(request, FLOW_COOKIE)
    connecting = flow.get("sub")
    page = "/settings" if connecting else "/login"
    try:
        if provider not in oauth.enabled_providers() or flow.get("provider") != provider or not secrets.compare_digest(flow["state"].encode(), state.encode()):
            raise OAuthError("expired")
        if error or not code:
            raise OAuthError("cancelled" if error == "access_denied" else "provider_error", error)
        identity = oauth.fetch_identity(provider, code, flow["verifier"])
        if connecting:
            _connect(db, provider, identity, db.get(User, UUID(connecting)))
            response = _redirect("/settings")
        else:
            user = _find_or_create(db, provider, identity)
            response = _redirect("/oauth/complete")
            _set_cookie(response, TICKET_COOKIE, str(user.id), timedelta(minutes=1), {"provider": provider})
    except OAuthError as exc:
        logger.warning("oauth.failed", provider=provider, code=exc.code, error=str(exc))
        response = _redirect(f"{page}?oauth_error={exc.code}")
    response.delete_cookie(FLOW_COOKIE, path=COOKIE_PATH)
    return response


def _redirect(path: str) -> RedirectResponse:
    return RedirectResponse(settings.PUBLIC_URL.rstrip("/") + path, status_code=303)


def _find(db: Session, provider: str, identity: Identity) -> OAuthIdentity | None:
    return db.execute(select(OAuthIdentity).where(OAuthIdentity.provider == provider, OAuthIdentity.subject == identity.subject)).scalar_one_or_none()


def _connect(db: Session, provider: str, identity: Identity, user: User | None) -> None:
    if not user or not user.is_active:
        raise OAuthError("expired")
    if existing := _find(db, provider, identity):
        if existing.user_id != user.id:
            raise OAuthError("in_use")
        return
    db.add(OAuthIdentity(user_id=user.id, provider=provider, subject=identity.subject))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise OAuthError("already_connected") from exc
    log_activity(db, user.id, "auth.connect", "user", user.id, details={"provider": provider})


def _find_or_create(db: Session, provider: str, identity: Identity) -> User:
    if existing := _find(db, provider, identity):
        user = db.get(User, existing.user_id)
        if not user.is_active:
            raise OAuthError("inactive")
        return user
    # Never sign in to an existing account because the email matches: registration does not verify addresses, and neither
    # does Microsoft, so that would let one person into another's account. The owner connects it from Settings instead.
    if db.execute(select(User.id).where(func.lower(User.email) == identity.email.lower())).first():
        raise OAuthError("email_exists")
    if not settings.registration_open:
        raise OAuthError("closed")
    user = User(
        email=identity.email,
        username=_free_username(db, identity.username),
        password_hash=get_password_hash(secrets.token_urlsafe(32)),  # unknown to everyone; an admin can set a real one
        role="admin" if db.query(User).count() == 0 else "developer",  # same rule as registration
    )
    try:
        db.add(user)
        db.flush()
        db.add(OAuthIdentity(user_id=user.id, provider=provider, subject=identity.subject))
        db.commit()
    except IntegrityError as exc:  # the same person signed in twice at once
        db.rollback()
        raise OAuthError("expired") from exc
    log_activity(db, user.id, "auth.register", "user", user.id, details={"provider": provider})
    return user


def _free_username(db: Session, wanted: str) -> str:
    base = re.sub(r"[^A-Za-z0-9._-]", "", wanted)[:90]
    if len(base) < 3:
        base = f"user{base}"
    name = base
    while db.execute(select(User.id).where(func.lower(User.username) == name.lower())).first():
        name = f"{base}-{secrets.token_hex(3)}"
    return name
