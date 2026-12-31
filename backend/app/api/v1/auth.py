from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.api.deps import get_current_user, log_activity
from app.core.security import create_token, decode_token, get_password_hash, verify_password
from app.db.session import get_db
from app.models.models import User
from app.schemas.schemas import LoginRequest, RefreshRequest, RegisterRequest, Token, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    existing = db.execute(select(User).where((User.email == payload.email) | (User.username == payload.username))).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="User with email or username already exists")
    # First user becomes admin for bootstrap convenience in local setup
    user_count = db.query(User).count()
    role = "admin" if user_count == 0 else "developer"
    user = User(email=payload.email, username=payload.username, password_hash=get_password_hash(payload.password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    log_activity(db, user.id, "auth.register", "user", user.id, ip=request.client.host if request.client else None)
    return user


@router.post("/login", response_model=Token)
def login_json(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.username == payload.username)).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    access = create_token(str(user.id), "access", extra={"role": user.role})
    refresh = create_token(str(user.id), "refresh", extra={"role": user.role})
    log_activity(db, user.id, "auth.login", "user", user.id, ip=request.client.host if request.client else None)
    return Token(access_token=access, refresh_token=refresh)


@router.post("/token", response_model=Token)
def login_form(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.username == form_data.username)).scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    access = create_token(str(user.id), "access", extra={"role": user.role})
    refresh = create_token(str(user.id), "refresh", extra={"role": user.role})
    return Token(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=Token)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    data = decode_token(payload.refresh_token)
    if not data or data.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    user = db.get(User, data.get("sub"))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User inactive or not found")
    access = create_token(str(user.id), "access", extra={"role": user.role})
    new_refresh = create_token(str(user.id), "refresh", extra={"role": user.role})
    return Token(access_token=access, refresh_token=new_refresh)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
