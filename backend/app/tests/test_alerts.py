import pytest

from app.api.v1 import alerts
from app.core.config import settings
from app.tests.test_api import auth_header

URL = "/api/v1/alerts/webhook"
HEADERS = {"Authorization": "Bearer hook-token"}


@pytest.fixture(autouse=True)
def wiring(monkeypatch, session_factory):
    monkeypatch.setattr(settings, "ALERT_WEBHOOK_TOKEN", "hook-token")
    monkeypatch.setattr(alerts, "SessionLocal", session_factory)
    monkeypatch.setattr(alerts.observability, "recent_logs", lambda service: f"{service}: connection refused")
    monkeypatch.setattr(alerts.ai, "analyze", lambda p: {"engine": "test", "likely_cause": p["logs"], "recommendations": ["fix"], "confidence": 1})


def alert(status="firing"):
    return {"version": "4", "alerts": [{
        "status": status, "fingerprint": "abc", "startsAt": "2026-01-01T00:00:00Z",
        "labels": {"alertname": "ServiceUnhealthy", "severity": "critical", "service": "sample-app"},
        "annotations": {"summary": "sample-app is failing its health check"},
    }]}


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}])
def test_requires_token(client, headers):
    assert client.post(URL, json=alert(), headers=headers).status_code == 401


def test_disabled_when_no_token_configured(client, monkeypatch):
    monkeypatch.setattr(settings, "ALERT_WEBHOOK_TOKEN", "")
    assert client.post(URL, json=alert(), headers={"Authorization": "Bearer "}).status_code == 401


def test_alert_opens_diagnoses_and_resolves_one_incident(client):
    h = auth_header(client)
    client.post("/api/v1/applications", json={"name": "sample-app"}, headers=h)
    assert client.post(URL, json=alert(), headers=HEADERS).json() == {"opened": 1, "resolved": 0}
    assert client.post(URL, json=alert(), headers=HEADERS).json() == {"opened": 0, "resolved": 0}

    [inc] = client.get("/api/v1/incidents", headers=h).json()
    assert (inc["severity"], inc["status"], inc["source"]) == ("critical", "open", "alertmanager")
    assert inc["application_id"]
    assert inc["logs"] == "sample-app: connection refused"
    assert "connection refused" in inc["ai_summary"]

    assert client.post(URL, json=alert("resolved"), headers=HEADERS).json() == {"opened": 0, "resolved": 1}
    assert client.get("/api/v1/incidents", headers=h).json()[0]["status"] == "resolved"
    # The same alert firing again later is a new incident.
    assert client.post(URL, json=alert(), headers=HEADERS).json()["opened"] == 1
