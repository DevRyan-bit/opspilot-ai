import logging
import os
import random
import time

from fastapi import FastAPI, Response
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("sample-app")

app = FastAPI(title="OpsPilot Sample App", version="0.1.0")

REQUESTS = Counter("sample_app_requests_total", "Total HTTP requests", ["path", "status"])
LATENCY = Histogram("sample_app_request_latency_seconds", "Request latency", ["path"])

FAIL_MODE = os.getenv("FAIL_MODE", "false").lower() == "true"


@app.get("/health")
def health(response: Response) -> dict[str, str]:
    if FAIL_MODE:
        # A real 503, so container health checks, probes and alerts all see the failure.
        response.status_code = 503
        logger.error("health check failed: connection refused to orders-db:5432 (simulated by FAIL_MODE)")
    REQUESTS.labels(path="/health", status=str(response.status_code or 200)).inc()
    return {"status": "unhealthy", "reason": "simulated failure (FAIL_MODE=true)"} if FAIL_MODE else {"status": "ok"}


@app.get("/api/hello")
def hello() -> dict[str, str]:
    REQUESTS.labels(path="/api/hello", status="200").inc()
    return {"message": "Hello from OpsPilot sample app"}


@app.get("/api/work")
def work() -> dict[str, float]:
    start = time.perf_counter()
    duration = random.uniform(0.01, 0.2)
    time.sleep(duration)
    LATENCY.labels(path="/api/work").observe(time.perf_counter() - start)
    REQUESTS.labels(path="/api/work", status="200").inc()
    return {"duration_s": round(duration, 4)}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)
