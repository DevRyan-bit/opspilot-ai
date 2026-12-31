from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_activity
from app.db.session import get_db
from app.models.models import SecurityScan, User
from app.schemas.schemas import SecurityScanCreate, SecurityScanIngest, SecurityScanOut

router = APIRouter(prefix="/security", tags=["security"])


@router.get("/scans", response_model=list[SecurityScanOut])
def list_scans(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    limit = max(1, min(limit, 500))
    return db.execute(select(SecurityScan).order_by(SecurityScan.created_at.desc()).limit(limit)).scalars().all()


@router.post("/scans", response_model=SecurityScanOut, status_code=201)
def create_scan(payload: SecurityScanCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    scan = SecurityScan(**payload.model_dump(), status="queued", started_at=datetime.now(UTC))
    db.add(scan)
    db.commit()
    db.refresh(scan)
    log_activity(db, user.id, "security.scan.create", "security_scan", scan.id, details={"tool": scan.tool}, ip=request.client.host if request.client else None)
    return scan


@router.post("/scans/ingest", response_model=SecurityScanOut, status_code=201)
def ingest_scan(payload: SecurityScanIngest, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # Accept CI-generated report payloads and store summarized findings.
    now = datetime.now(UTC)
    scan = SecurityScan(
        application_id=payload.application_id,
        tool=payload.tool,
        target=payload.target,
        status=payload.status,
        summary=payload.summary if isinstance(payload.summary, dict | None) else {"summary": payload.summary},
        findings=payload.findings if isinstance(payload.findings, dict | None) else {"items": payload.findings},
        critical_count=payload.counts.critical,
        high_count=payload.counts.high,
        medium_count=payload.counts.medium,
        low_count=payload.counts.low,
        started_at=now,
        finished_at=now,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    log_activity(db, user.id, "security.scan.ingest", "security_scan", scan.id, details={"tool": scan.tool}, ip=request.client.host if request.client else None)
    return scan
