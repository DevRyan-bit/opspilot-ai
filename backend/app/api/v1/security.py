from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.api.deps import get_current_user, log_activity
from app.db.session import get_db
from app.models.models import SecurityScan, User
from app.schemas.schemas import SecurityScanCreate, SecurityScanOut

router = APIRouter(prefix="/security", tags=["security"])


@router.get("/scans", response_model=list[SecurityScanOut])
def list_scans(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    limit = max(1, min(limit, 500))
    return db.execute(select(SecurityScan).order_by(SecurityScan.created_at.desc()).limit(limit)).scalars().all()


@router.post("/scans", response_model=SecurityScanOut, status_code=201)
def create_scan(payload: SecurityScanCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    scan = SecurityScan(**payload.model_dump(), status="queued", started_at=datetime.now(timezone.utc))
    db.add(scan)
    db.commit()
    db.refresh(scan)
    log_activity(db, user.id, "security.scan.create", "security_scan", scan.id, details={"tool": scan.tool}, ip=request.client.host if request.client else None)
    return scan


@router.post("/scans/ingest", response_model=SecurityScanOut, status_code=201)
def ingest_scan(payload: dict, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # Accept CI-generated report payloads and store summarized findings.
    tool = payload.get("tool", "unknown")
    summary = payload.get("summary") or {}
    findings = payload.get("findings") or {}
    counts = payload.get("counts") or {}
    scan = SecurityScan(
        application_id=payload.get("application_id"),
        tool=tool,
        target=payload.get("target"),
        status=payload.get("status", "completed"),
        summary=summary if isinstance(summary, dict) else {"summary": summary},
        findings=findings if isinstance(findings, dict) else {"items": findings},
        critical_count=int(counts.get("critical", 0)),
        high_count=int(counts.get("high", 0)),
        medium_count=int(counts.get("medium", 0)),
        low_count=int(counts.get("low", 0)),
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    log_activity(db, user.id, "security.scan.ingest", "security_scan", scan.id, details={"tool": tool}, ip=request.client.host if request.client else None)
    return scan
