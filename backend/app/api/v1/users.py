from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity, require_roles
from app.api.v1.auth import create_user
from app.core.security import get_password_hash
from app.db.session import get_db
from app.models.models import User, UserActivityLog
from app.schemas.schemas import ActivityLogOut, UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_roles("admin"))):
    return db.execute(select(User).order_by(User.created_at.desc())).scalars().all()


@router.post("", response_model=UserOut, status_code=201)
def add_user(payload: UserCreate, request: Request, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    user = create_user(db, payload, payload.role)
    log_activity(db, admin.id, "user.create", "user", user.id, details={"role": user.role}, ip=request.client.host if request.client else None)
    return user


@router.patch("/{user_id}", response_model=UserOut)
def update_user(user_id: UUID, payload: UserUpdate, request: Request, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    data = payload.model_dump(exclude_unset=True)
    password = data.pop("password", None)
    if password:
        user.password_hash = get_password_hash(password)
    for k, v in data.items():
        if v is not None:
            setattr(user, k, v)
    db.commit()
    db.refresh(user)
    log_activity(db, admin.id, "user.update", "user", user.id, details={"fields": list(payload.model_dump(exclude_unset=True).keys())}, ip=request.client.host if request.client else None)
    return user


@router.get("/activity", response_model=list[ActivityLogOut])
def list_activity(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(require_roles("admin"))):
    limit = max(1, min(limit, 500))
    return db.execute(select(UserActivityLog).order_by(UserActivityLog.created_at.desc()).limit(limit)).scalars().all()
