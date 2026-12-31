import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.logging import get_logger
from app.models.models import User
from app.services import ai

logger = get_logger("opspilot.ai")
router = APIRouter(prefix="/ai", tags=["ai"])


class AnalyzeRequest(BaseModel):
    kind: str = Field(default="logs", max_length=50)
    logs: str | None = Field(default=None, max_length=100_000)
    question: str | None = Field(default=None, max_length=10_000)
    error: str | None = Field(default=None, max_length=100_000)
    message: str | None = Field(default=None, max_length=100_000)
    context: dict | None = None


@router.post("/analyze")
def analyze(payload: AnalyzeRequest, _: User = Depends(get_current_user)):
    return ai.analyze(payload.model_dump(exclude_none=True))


@router.get("/status")
async def ai_status(_: User = Depends(get_current_user)):
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{settings.AI_ENGINE_URL}/health")
            if r.status_code == 200:
                return {"available": True, "engine": r.json()}
    except (httpx.HTTPError, ValueError):
        logger.info("ai_engine.status_unavailable")
    return {"available": False, "engine": "deterministic-fallback", "note": "AI engine/Ollama unavailable; backend fallback active."}
