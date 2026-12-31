import httpx

from app.services import observability


def test_infrastructure_health_combines_probes_and_scrapes(monkeypatch):
    def fake_get(url, params=None, timeout=None):
        if params["query"] == "probe_success":
            result = [{"metric": {"service": "sample-app"}, "value": [0, "0"]}, {"metric": {"service": "frontend"}, "value": [0, "1"]}]
        else:
            result = [{"metric": {"job": "sample-app"}, "value": [0, "1"]}]
        return httpx.Response(200, json={"data": {"result": result}}, request=httpx.Request("GET", url))

    monkeypatch.setattr(observability.httpx, "get", fake_get)
    health = observability.infrastructure_health()
    assert health["status"] == "failing"
    assert health["services"] == [{"name": "frontend", "up": True}, {"name": "sample-app", "up": False}]


def test_infrastructure_health_without_prometheus(monkeypatch):
    def refuse(*_, **__):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(observability.httpx, "get", refuse)
    assert observability.infrastructure_health()["connected"] is False


def test_log_query_rejects_injection():
    assert observability.recent_logs('x"} or {a="b') == ""


def test_metrics_use_route_templates(client):
    client.get("/api/v1/applications/not-a-uuid")
    body = client.get("/metrics").text
    assert 'applications/{app_id}"' in body
    assert "not-a-uuid" not in body
