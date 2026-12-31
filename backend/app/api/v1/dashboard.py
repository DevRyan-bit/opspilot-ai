from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, select

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.models import Application, Deployment, Incident, PipelineRun, SecurityScan, User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    total_apps = db.scalar(select(func.count()).select_from(Application)) or 0
    success = db.scalar(select(func.count()).select_from(Deployment).where(Deployment.status == "success")) or 0
    failed = db.scalar(select(func.count()).select_from(Deployment).where(Deployment.status == "failed")) or 0
    total = success + failed
    active_incidents = db.scalar(select(func.count()).select_from(Incident).where(Incident.status.in_(["open", "acknowledged"]))) or 0
    pipeline_total = db.scalar(select(func.count()).select_from(PipelineRun)) or 0
    pipeline_success = db.scalar(select(func.count()).select_from(PipelineRun).where(PipelineRun.status == "success")) or 0
    scans = db.execute(select(SecurityScan).order_by(SecurityScan.created_at.desc()).limit(5)).scalars().all()
    recent = db.execute(select(Deployment).order_by(Deployment.created_at.desc()).limit(10)).scalars().all()

    return {
        "kpis": {
            "total_applications": total_apps,
            "successful_deployments": success,
            "failed_deployments": failed,
            "deployment_success_rate": round((success / total) * 100, 2) if total else None,
            "active_incidents": active_incidents,
            "pipeline_executions": pipeline_total,
            "pipeline_success": pipeline_success,
        },
        "infrastructure_health": {
            "status": "unknown",
            "connected": False,
            "message": "Connect Prometheus/Grafana stack for live infrastructure metrics.",
        },
        "security_scan_summaries": [
            {"tool": s.tool, "status": s.status, "critical": s.critical_count, "high": s.high_count, "medium": s.medium_count}
            for s in scans
        ],
        "recent_deployment_activity": [
            {"id": str(d.id), "status": d.status, "environment": d.environment, "image_tag": d.image_tag, "created_at": d.created_at.isoformat() if d.created_at else None}
            for d in recent
        ],
        "data_source": "backend_database",
    }
