import re
import time

import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("opspilot.observability")
TIMEOUT = 2.0


def provider_status() -> dict[str, str]:
    checks = {
        "prometheus": f"{settings.PROMETHEUS_URL}/-/ready",
        "loki": f"{settings.LOKI_URL}/ready",
        "alertmanager": f"{settings.ALERTMANAGER_URL}/-/ready",
    }
    result = {}
    for name, url in checks.items():
        try:
            result[name] = "up" if httpx.get(url, timeout=TIMEOUT).status_code == 200 else "down"
        except httpx.HTTPError:
            result[name] = "down"
    return result


def _query(expr: str) -> list[dict]:
    r = httpx.get(f"{settings.PROMETHEUS_URL}/api/v1/query", params={"query": expr}, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["data"]["result"]


def infrastructure_health() -> dict:
    """Live service health from Prometheus: HTTP probes for app services, scrape state for the rest."""
    try:
        probes = {s["metric"].get("service", "unknown"): s["value"][1] == "1" for s in _query("probe_success")}
        scrapes = {s["metric"].get("job", "unknown"): s["value"][1] == "1" for s in _query('up{job!="blackbox"}')}
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        logger.warning("prometheus.unavailable", error=str(exc))
        return {"status": "unknown", "connected": False, "message": "Prometheus is not reachable.", "services": []}
    services = {name: up and probes.get(name, True) for name, up in {**probes, **scrapes}.items()}
    down = sorted(name for name, up in services.items() if not up)
    if not services:
        status, message = "unknown", "Prometheus has no targets yet."
    elif down:
        status, message = "failing", f"Unhealthy: {', '.join(down)}"
    else:
        status, message = "ok", f"All {len(services)} monitored services are healthy."
    return {
        "status": status,
        "connected": True,
        "message": message,
        "services": [{"name": name, "up": up} for name, up in sorted(services.items())],
    }


def recent_logs(service: str, minutes: int = 10, limit: int = 100) -> str:
    """Latest log lines of one service from Loki, oldest first. Empty if there are none or Loki is down."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", service):
        return ""
    try:
        r = httpx.get(
            f"{settings.LOKI_URL}/loki/api/v1/query_range",
            params={
                "query": f'{{service="{service}"}}',
                "start": str(time.time_ns() - minutes * 60 * 10**9),
                "limit": str(limit),
                "direction": "backward",
            },
            timeout=5.0,
        )
        r.raise_for_status()
        entries = [entry for stream in r.json()["data"]["result"] for entry in stream["values"]]
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        logger.warning("loki.unavailable", error=str(exc))
        return ""
    return "\n".join(line.rstrip() for _, line in sorted(entries, key=lambda e: int(e[0])))
