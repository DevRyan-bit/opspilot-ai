from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity
from app.core.config import settings
from app.core.ratelimit import login_limiter
from app.core.security import DUMMY_HASH, create_token, decode_token, get_password_hash, verify_password
from app.db.session import get_db
from app.models.models import User
from app.schemas.schemas import LoginRequest, RefreshRequest, RegisterRequest, RegistrationOut, Token, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])
ALREADY_EXISTS = "User with email or username already exists"


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    if not settings.registration_open:
        raise HTTPException(status_code=403, detail="Registration is closed; ask an administrator for an account")
    role = "admin" if db.query(User).count() == 0 else "developer"  # the first user sets up a local install
    user = create_user(db, payload, role)
    log_activity(db, user.id, "auth.register", "user", user.id, ip=request.client.host if request.client else None)
    return user


@router.get("/registration", response_model=RegistrationOut)
def registration():
    return {"open": settings.registration_open}


def create_user(db: Session, payload: RegisterRequest, role: str) -> User:
    # The email and the username can each belong to a different user, so there may be two matches.
    if db.execute(select(User.id).where((User.email == payload.email) | (User.username == payload.username))).first():
        raise HTTPException(status_code=400, detail=ALREADY_EXISTS)
    user = User(email=payload.email, username=payload.username, password_hash=get_password_hash(payload.password), role=role)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:  # the same details were registered a moment ago, e.g. by a double click
        db.rollback()
        raise HTTPException(status_code=400, detail=ALREADY_EXISTS) from exc
    db.refresh(user)
    return user


def _login(db: Session, request: Request, username: str, password: str) -> Token:
    ip = request.client.host if request.client else "unknown"
    key = f"{ip}:{username.lower()}"
    if login_limiter.blocked(key):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many failed logins; try again later")
    user = db.execute(select(User).where(User.username == username)).scalar_one_or_none()
    if not verify_password(password, user.password_hash if user else DUMMY_HASH) or not user:
        login_limiter.record_failure(key)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    login_limiter.reset(key)
    return issue_tokens(db, user, ip)


def issue_tokens(db: Session, user: User, ip: str, provider: str | None = None) -> Token:
    user.last_login_at = datetime.now(UTC)
    db.commit()
    log_activity(db, user.id, "auth.login", "user", user.id, details={"provider": provider} if provider else None, ip=ip)
    return Token(
        access_token=create_token(str(user.id), "access", extra={"role": user.role}),
        refresh_token=create_token(str(user.id), "refresh", extra={"role": user.role}),
    )


@router.post("/login", response_model=Token)
def login_json(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    return _login(db, request, payload.username, payload.password)


@router.post("/token", response_model=Token)
def login_form(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return _login(db, request, form_data.username, form_data.password)


@router.post("/refresh", response_model=Token)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    data = decode_token(payload.refresh_token)
    if not data or data.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    try:
        user = db.get(User, UUID(str(data.get("sub"))))
    except ValueError:
        user = None
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User inactive or not found")
    access = create_token(str(user.id), "access", extra={"role": user.role})
    new_refresh = create_token(str(user.id), "refresh", extra={"role": user.role})
    return Token(access_token=access, refresh_token=new_refresh)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
