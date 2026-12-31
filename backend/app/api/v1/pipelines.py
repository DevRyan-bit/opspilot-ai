from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.api.deps import get_current_user, log_activity
from app.db.session import get_db
from app.models.models import Pipeline, PipelineRun, User
from app.schemas.schemas import PipelineCreate, PipelineOut, PipelineRunCreate, PipelineRunOut

router = APIRouter(prefix="/pipelines", tags=["pipelines"])


@router.get("", response_model=list[PipelineOut])
def list_pipelines(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.execute(select(Pipeline).order_by(Pipeline.created_at.desc())).scalars().all()


@router.post("", response_model=PipelineOut, status_code=201)
def create_pipeline(payload: PipelineCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = Pipeline(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    log_activity(db, user.id, "pipeline.create", "pipeline", obj.id, ip=request.client.host if request.client else None)
    return obj


@router.get("/runs", response_model=list[PipelineRunOut])
def list_runs(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    limit = max(1, min(limit, 500))
    return db.execute(select(PipelineRun).order_by(PipelineRun.created_at.desc()).limit(limit)).scalars().all()


@router.post("/runs", response_model=PipelineRunOut, status_code=201)
def create_run(payload: PipelineRunCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = PipelineRun(**payload.model_dump(), status="pending", started_at=datetime.now(timezone.utc))
    db.add(run)
    db.commit()
    db.refresh(run)
    log_activity(db, user.id, "pipeline.run.create", "pipeline_run", run.id, ip=request.client.host if request.client else None)
    return run


@router.get("/runs/{run_id}", response_model=PipelineRunOut)
def get_run(run_id: UUID, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    run = db.get(PipelineRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Pipeline run not found")
    return run


@router.post("/runs/{run_id}/status", response_model=PipelineRunOut)
def update_run_status(run_id: UUID, status_value: str, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = db.get(PipelineRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Pipeline run not found")
    run.status = status_value
    if status_value in {"success", "failed", "cancelled"}:
        run.finished_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(run)
    log_activity(db, user.id, "pipeline.run.status", "pipeline_run", run.id, details={"status": status_value}, ip=request.client.host if request.client else None)
    return run
