from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.api.deps import get_current_user, log_activity, require_roles
from app.db.session import get_db
from app.models.models import Deployment, User
from app.schemas.schemas import DeploymentCreate, DeploymentOut

router = APIRouter(prefix="/deployments", tags=["deployments"])


@router.get("", response_model=list[DeploymentOut])
def list_deployments(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    limit = max(1, min(limit, 500))
    return db.execute(select(Deployment).order_by(Deployment.created_at.desc()).limit(limit)).scalars().all()


@router.post("", response_model=DeploymentOut, status_code=201)
def create_deployment(payload: DeploymentCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    dep = Deployment(**payload.model_dump(), status="pending", started_at=datetime.now(timezone.utc))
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
def update_deployment_status(deployment_id: UUID, status_value: str, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    dep = db.get(Deployment, deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found")
    dep.status = status_value
    if status_value in {"success", "failed", "rolled_back"}:
        dep.finished_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(dep)
    log_activity(db, user.id, "deployment.status", "deployment", dep.id, details={"status": status_value}, ip=request.client.host if request.client else None)
    return dep


@router.post("/{deployment_id}/rollback", response_model=DeploymentOut)
def rollback_deployment(deployment_id: UUID, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "developer"))):
    dep = db.get(Deployment, deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found")
    # Safe rollback record: mark rolled_back and create a rollback deployment entry for history
    dep.status = "rolled_back"
    dep.finished_at = datetime.now(timezone.utc)
    rollback = Deployment(
        application_id=dep.application_id,
        pipeline_run_id=dep.pipeline_run_id,
        environment=dep.environment,
        status="success",
        image_tag=dep.image_tag,
        version=f"rollback-of-{dep.id}",
        strategy=dep.strategy,
        details={"rollback_of": str(dep.id), "note": "Rollback recorded; actual runtime rollback executed by deployment target/workflow when configured."},
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
    )
    db.add(rollback)
    db.commit()
    db.refresh(rollback)
    log_activity(db, user.id, "deployment.rollback", "deployment", dep.id, details={"rollback_deployment_id": str(rollback.id)}, ip=request.client.host if request.client else None)
    return rollback
