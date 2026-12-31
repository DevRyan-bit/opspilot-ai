from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity
from app.db.session import get_db
from app.models.models import Incident, User
from app.schemas.schemas import IncidentCreate, IncidentOut, IncidentUpdate

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentOut])
def list_incidents(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    limit = max(1, min(limit, 500))
    return db.execute(select(Incident).order_by(Incident.detected_at.desc()).limit(limit)).scalars().all()


@router.post("", response_model=IncidentOut, status_code=201)
def create_incident(payload: IncidentCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    inc = Incident(**payload.model_dump())
    db.add(inc)
    db.commit()
    db.refresh(inc)
    log_activity(db, user.id, "incident.create", "incident", inc.id, ip=request.client.host if request.client else None)
    return inc


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: UUID, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    inc = db.get(Incident, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return inc


@router.patch("/{incident_id}", response_model=IncidentOut)
def update_incident(incident_id: UUID, payload: IncidentUpdate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    inc = db.get(Incident, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    data = payload.model_dump(exclude_unset=True)
    status_val = data.get("status")
    for k, v in data.items():
        if v is None and k in {"title", "severity", "status"}:
            continue
        setattr(inc, k, v)
    now = datetime.now(UTC)
    if status_val == "acknowledged" and not inc.acknowledged_at:
        inc.acknowledged_at = now
    if status_val == "resolved" and not inc.resolved_at:
        inc.resolved_at = now
    db.commit()
    db.refresh(inc)
    log_activity(db, user.id, "incident.update", "incident", inc.id, details={"status": inc.status}, ip=request.client.host if request.client else None)
    return inc


@router.post("/simulate", response_model=IncidentOut, status_code=201)
def simulate_failure(request: Request, application_id: UUID | None = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    inc = Incident(
        application_id=application_id,
        title="Simulated service health-check failure",
        description="Controlled failure simulation triggered for demonstration.",
        severity="high",
        status="open",
        source="simulation",
        category="availability",
        logs="ERROR healthcheck failed: connection refused on /health; container restarted; upstream timeout observed.",
    )
    db.add(inc)
    db.commit()
    db.refresh(inc)
    log_activity(db, user.id, "incident.simulate", "incident", inc.id, ip=request.client.host if request.client else None)
    return inc
