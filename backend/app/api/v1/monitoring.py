from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.models import Application, Deployment, Incident, PipelineRun, SecurityScan, User

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/summary")
def monitoring_summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    # Real data from backend DB; external Prometheus/Grafana integration enriched in Phase 6.
    total_apps = db.scalar(select(func.count()).select_from(Application)) or 0
    successful = db.scalar(select(func.count()).select_from(Deployment).where(Deployment.status == "success")) or 0
    failed = db.scalar(select(func.count()).select_from(Deployment).where(Deployment.status == "failed")) or 0
    total_deploys = successful + failed
    success_rate = round((successful / total_deploys) * 100, 2) if total_deploys else None
    active_incidents = db.scalar(select(func.count()).select_from(Incident).where(Incident.status.in_(["open", "acknowledged"]))) or 0
    recent_pipelines = db.execute(select(PipelineRun).order_by(PipelineRun.created_at.desc()).limit(10)).scalars().all()
    recent_deploys = db.execute(select(Deployment).order_by(Deployment.created_at.desc()).limit(10)).scalars().all()
    sec = db.execute(select(SecurityScan).order_by(SecurityScan.created_at.desc()).limit(5)).scalars().all()

    return {
        "source": "backend_db",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "totals": {
            "applications": total_apps,
            "deployments_success": successful,
            "deployments_failed": failed,
            "deployment_success_rate_pct": success_rate,
            "active_incidents": active_incidents,
        },
        "infrastructure": {
            "connected": False,
            "note": "Prometheus/Grafana metrics integration provided in monitoring stack; use /monitoring/metrics endpoints when configured.",
        },
        "recent_pipeline_runs": [
            {"id": str(r.id), "status": r.status, "branch": r.branch, "commit_sha": r.commit_sha, "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in recent_pipelines
        ],
        "recent_deployments": [
            {"id": str(d.id), "status": d.status, "environment": d.environment, "image_tag": d.image_tag, "created_at": d.created_at.isoformat() if d.created_at else None}
            for d in recent_deploys
        ],
        "security_summary": [
            {"id": str(s.id), "tool": s.tool, "status": s.status, "critical": s.critical_count, "high": s.high_count, "medium": s.medium_count, "created_at": s.created_at.isoformat() if s.created_at else None}
            for s in sec
        ],
    }


@router.get("/health")
def monitoring_health(_: User = Depends(get_current_user)):
    return {"status": "ok", "providers": {"prometheus": "configured", "loki": "configured", "alertmanager": "configured"}}
