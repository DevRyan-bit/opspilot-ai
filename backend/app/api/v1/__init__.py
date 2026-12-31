from fastapi import APIRouter

from app.api.v1 import ai, alerts, applications, auth, dashboard, deployments, incidents, monitoring, oauth, pipelines, security, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(oauth.router)
api_router.include_router(alerts.router)
api_router.include_router(users.router)
api_router.include_router(applications.router)
api_router.include_router(pipelines.router)
api_router.include_router(deployments.router)
api_router.include_router(incidents.router)
api_router.include_router(security.router)
api_router.include_router(monitoring.router)
api_router.include_router(ai.router)
api_router.include_router(dashboard.router)
