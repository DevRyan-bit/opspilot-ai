import pytest
import asyncio
from app.main import deterministic_analysis, AnalyzeRequest, health, analyze_logs


def test_deterministic_analysis_connection_refused():
    res = deterministic_analysis(AnalyzeRequest(kind="logs", logs="ERROR: connection refused to database:5432"))
    assert res["engine"] == "deterministic-fallback"
    assert res["confidence"] >= 0.5
    assert "connectivity" in res["likely_cause"].lower() or "connection" in res["likely_cause"].lower()
    assert res["advisory_only"] is True


def test_deterministic_analysis_oom():
    res = deterministic_analysis(AnalyzeRequest(kind="logs", logs="container killed: OOMKilled out of memory"))
    assert "memory" in res["likely_cause"].lower()


def test_deterministic_analysis_default():
    res = deterministic_analysis(AnalyzeRequest(kind="logs", logs=""))
    assert res["engine"] == "deterministic-fallback"
    assert res["recommendations"]


def test_analyze_logs_fallback():
    # With no Ollama reachable and fallback enabled by default, should return deterministic result
    res = asyncio.run(analyze_logs(AnalyzeRequest(kind="logs", logs="ImagePullBackOff: image not found")))
    assert res.get("advisory_only") is True
    assert res.get("engine") in {"deterministic-fallback", "ollama"}


def test_health_endpoint():
    res = asyncio.run(health())
    assert res["status"] == "ok"
    assert "fallback_enabled" in res
