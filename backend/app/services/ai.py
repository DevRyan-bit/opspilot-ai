import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("opspilot.ai")


def fallback_analysis(kind: str, payload: dict) -> dict:
    text = (payload.get("logs") or payload.get("message") or payload.get("error") or "").lower()
    cause = "Insufficient diagnostic data provided."
    recs = ["Provide logs, pipeline stage, and recent changes for targeted analysis."]
    confidence = 0.3
    if "connection refused" in text or "timeout" in text:
        cause = "Service connectivity failure detected (connection refused/timeout)."
        recs = ["Verify target service/container health and networking.", "Check recent deployments and dependency availability.", "Inspect container logs and restart policies."]
        confidence = 0.72
    elif "oom" in text or "out of memory" in text:
        cause = "Memory exhaustion likely (OOM indicators present)."
        recs = ["Increase memory limits or optimize workload.", "Inspect memory metrics around failure time.", "Check for leaks or unbounded caches."]
        confidence = 0.76
    elif "permission" in text or "denied" in text or "unauthorized" in text:
        cause = "Permission/authentication issue indicated in logs."
        recs = ["Verify credentials, tokens, and RBAC/policy settings.", "Check secret mounts and environment configuration.", "Review recent access control changes."]
        confidence = 0.7
    elif "image" in text and ("not found" in text or "pull" in text):
        cause = "Container image pull/tag resolution failure likely."
        recs = ["Confirm image tag exists and registry access is valid.", "Check CI build/push stage outputs.", "Validate deployment manifest image reference."]
        confidence = 0.74
    elif "syntax" in text or "traceback" in text or "exception" in text:
        cause = "Application/runtime error detected in logs."
        recs = ["Identify failing stack trace and recent code changes.", "Reproduce in test environment and add regression test.", "Roll back if impacting availability, then patch."]
        confidence = 0.68
    return {
        "engine": "deterministic-fallback",
        "kind": kind,
        "summary": cause,
        "likely_cause": cause,
        "recommendations": recs,
        "confidence": confidence,
        "evidence": [line for line in (payload.get("logs") or "").splitlines()[:5] if line.strip()],
        "advisory_only": True,
        "model": None,
    }


def analyze(payload: dict) -> dict:
    """Ask the AI engine; if it is unreachable, use the built-in rules so an answer is always returned."""
    try:
        r = httpx.post(f"{settings.AI_ENGINE_URL}/analyze/logs", json=payload, timeout=settings.AI_ENGINE_TIMEOUT)
        r.raise_for_status()
        return {"advisory_only": True, **r.json()}
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning("ai_engine.unavailable", error=str(exc))
        return fallback_analysis(payload.get("kind", "logs"), payload)


def format_summary(result: dict) -> str:
    return (
        f"[{result.get('engine')}] confidence={result.get('confidence')}\n"
        f"{result.get('likely_cause') or result.get('summary')}\n"
        f"Recommendations: {'; '.join(result.get('recommendations') or [])}"
    )
