import hmac
from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.core.metrics import INCIDENTS_OPENED
from app.db.session import SessionLocal, get_db
from app.models.models import Application, Incident
from app.schemas.schemas import Alert, AlertWebhook
from app.services import ai, observability

logger = get_logger("opspilot.alerts")
router = APIRouter(prefix="/alerts", tags=["alerts"])

SEVERITY = {"critical": "critical", "high": "high", "warning": "medium", "medium": "medium", "info": "low", "low": "low"}


def require_webhook_token(authorization: str = Header(default="")) -> None:
    expected = settings.ALERT_WEBHOOK_TOKEN
    if not expected or not hmac.compare_digest(authorization.encode(), f"Bearer {expected}".encode()):
        raise HTTPException(status_code=401, detail="Invalid webhook token")


def diagnose_incident(incident_id: UUID, service: str) -> None:
    """Attach the service's real logs to the incident, then an AI diagnosis of them."""
    with SessionLocal() as db:
        inc = db.get(Incident, incident_id)
        if not inc:
            return
        logs = observability.recent_logs(service)
        inc.logs = logs or None
        db.commit()
        result = ai.analyze({
            "kind": "incident",
            "logs": logs[-6000:],
            "message": f"{inc.title}. {inc.description or ''}",
            "context": {"service": service, "severity": inc.severity},
        })
        inc.ai_summary = ai.format_summary(result)
        db.commit()
        logger.info("incident.diagnosed", incident_id=str(incident_id), service=service, engine=result.get("engine"))


def _open_incident(db: Session, alert: Alert, service: str) -> Incident | None:
    name = alert.labels.get("alertname", "Alert")
    title = alert.annotations.get("summary") or f"{name}: {service or 'unknown service'}"
    app = db.scalars(select(Application).where(Application.name == service).limit(1)).first() if service else None
    inc = Incident(
        application_id=app.id if app else None,
        title=title[:300],
        description=alert.annotations.get("description"),
        severity=SEVERITY.get(alert.labels.get("severity", "").lower(), "medium"),
        source="alertmanager",
        external_id=alert.fingerprint,
        category=name[:100],
    )
    db.add(inc)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()  # A repeat or concurrent delivery: the incident is already open.
        return None
    return inc


@router.post("/webhook", dependencies=[Depends(require_webhook_token)])
def alertmanager_webhook(payload: AlertWebhook, tasks: BackgroundTasks, db: Session = Depends(get_db)):
    opened = resolved = 0
    for alert in payload.alerts:
        service = alert.labels.get("service") or alert.labels.get("job", "")
        if alert.status == "firing":
            inc = _open_incident(db, alert, service)
            if inc:
                opened += 1
                INCIDENTS_OPENED.labels(inc.severity).inc()
                logger.info("incident.opened", incident_id=str(inc.id), service=service)
                tasks.add_task(diagnose_incident, inc.id, service)
        else:
            query = select(Incident).where(Incident.external_id == alert.fingerprint, Incident.status != "resolved")
            for inc in db.scalars(query):
                inc.status = "resolved"
                inc.resolved_at = datetime.now(UTC)
                resolved += 1
            db.commit()
    return {"opened": opened, "resolved": resolved}
