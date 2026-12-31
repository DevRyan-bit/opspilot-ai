import os
import random
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="OpsPilot Sample App", version="0.1.0")

REQUESTS = Counter("sample_app_requests_total", "Total HTTP requests", ["path", "status"])
LATENCY = Histogram("sample_app_request_latency_seconds", "Request latency", ["path"])

FAIL_MODE = os.getenv("FAIL_MODE", "false").lower() == "true"


@app.get("/health")
def health() -> dict[str, str]:
    REQUESTS.labels(path="/health", status="200").inc()
    if FAIL_MODE:
        return {"status": "unhealthy", "reason": "simulated failure (FAIL_MODE=true)"}
    return {"status": "ok"}


@app.get("/api/hello")
def hello() -> dict[str, str]:
    REQUESTS.labels(path="/api/hello", status="200").inc()
    return {"message": "Hello from OpsPilot sample app"}


@app.get("/api/work")
def work() -> dict[str, float]:
    import time

    start = time.perf_counter()
    duration = random.uniform(0.01, 0.2)
    time.sleep(duration)
    LATENCY.labels(path="/api/work").observe(time.perf_counter() - start)
    REQUESTS.labels(path="/api/work", status="200").inc()
    return {"duration_s": round(duration, 4)}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)
