from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity
from app.db.session import get_db
from app.models.models import Deployment, User
from app.schemas.schemas import DeploymentCreate, DeploymentOut, DeploymentStatus

router = APIRouter(prefix="/deployments", tags=["deployments"])


@router.get("", response_model=list[DeploymentOut])
def list_deployments(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    limit = max(1, min(limit, 500))
    return db.execute(select(Deployment).order_by(Deployment.created_at.desc()).limit(limit)).scalars().all()


@router.post("", response_model=DeploymentOut, status_code=201)
def create_deployment(payload: DeploymentCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    dep = Deployment(**payload.model_dump(), status="pending", started_at=datetime.now(UTC))
    db.add(dep)
    db.commit()
    db.refresh(dep)
    log_activity(db, user.id, "deployment.create", "deployment", dep.id, ip=request.client.host if request.client else None)
    return dep


@router.get("/{deployment_id}", response_model=DeploymentOut)
def get_deployment(deployment_id: UUID, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    dep = db.get(Deployment, deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return dep


@router.post("/{deployment_id}/status", response_model=DeploymentOut)
def update_deployment_status(deployment_id: UUID, status_value: DeploymentStatus, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    dep = db.get(Deployment, deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found")
    dep.status = status_value
    if status_value in {"success", "failed", "rolled_back"}:
        dep.finished_at = datetime.now(UTC)
    db.commit()
    db.refresh(dep)
    log_activity(db, user.id, "deployment.status", "deployment", dep.id, details={"status": status_value}, ip=request.client.host if request.client else None)
    return dep


@router.post("/{deployment_id}/rollback", response_model=DeploymentOut)
def rollback_deployment(deployment_id: UUID, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    dep = db.get(Deployment, deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found")
    if dep.status == "rolled_back":
        raise HTTPException(status_code=409, detail="Deployment is already rolled back")
    previous = db.scalars(
        select(Deployment)
        .where(
            Deployment.application_id == dep.application_id,
            Deployment.environment == dep.environment,
            Deployment.status == "success",
            Deployment.created_at < dep.created_at,
            Deployment.image_tag.is_not(None),
            Deployment.image_tag != dep.image_tag,
        )
        .order_by(Deployment.created_at.desc())
        .limit(1)
    ).first()
    if not previous:
        raise HTTPException(status_code=409, detail="No earlier successful deployment with a different image to roll back to")
    # Recorded as pending: whatever performs the rollout reports the outcome through /status.
    now = datetime.now(UTC)
    dep.status = "rolled_back"
    dep.finished_at = now
    rollback = Deployment(
        application_id=dep.application_id,
        environment=dep.environment,
        status="pending",
        image_tag=previous.image_tag,
        version=previous.version,
        strategy=dep.strategy,
        details={"rollback_of": str(dep.id), "restores": str(previous.id)},
        started_at=now,
    )
    db.add(rollback)
    db.commit()
    db.refresh(rollback)
    log_activity(db, user.id, "deployment.rollback", "deployment", dep.id, details={"rollback_deployment_id": str(rollback.id)}, ip=request.client.host if request.client else None)
    return rollback
