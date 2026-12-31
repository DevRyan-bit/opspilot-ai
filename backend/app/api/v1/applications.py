from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity
from app.db.session import get_db
from app.models.models import Application, User
from app.schemas.schemas import ApplicationCreate, ApplicationOut, ApplicationUpdate

router = APIRouter(prefix="/applications", tags=["applications"])


def _get_owned(db: Session, app_id: UUID, user: User) -> Application:
    obj = db.get(Application, app_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    if user.role != "admin" and obj.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Only the owner or an admin can change this application")
    return obj


@router.get("", response_model=list[ApplicationOut])
def list_applications(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.execute(select(Application).order_by(Application.created_at.desc())).scalars().all()


@router.post("", response_model=ApplicationOut, status_code=201)
def create_application(payload: ApplicationCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    app_obj = Application(**payload.model_dump(), owner_id=user.id)
    db.add(app_obj)
    db.commit()
    db.refresh(app_obj)
    log_activity(db, user.id, "application.create", "application", app_obj.id, ip=request.client.host if request.client else None)
    return app_obj


@router.get("/{app_id}", response_model=ApplicationOut)
def get_application(app_id: UUID, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    obj = db.get(Application, app_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    return obj


@router.patch("/{app_id}", response_model=ApplicationOut)
def update_application(app_id: UUID, payload: ApplicationUpdate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = _get_owned(db, app_id, user)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    log_activity(db, user.id, "application.update", "application", obj.id, ip=request.client.host if request.client else None)
    return obj


@router.delete("/{app_id}", status_code=204)
def delete_application(app_id: UUID, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = _get_owned(db, app_id, user)
    db.delete(obj)
    db.commit()
    log_activity(db, user.id, "application.delete", "application", app_id, ip=request.client.host if request.client else None)
    return None
