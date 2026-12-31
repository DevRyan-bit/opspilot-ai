import asyncio
import json

import httpx
import pytest

from app import main


def respond_with(monkeypatch, handler):
    client = httpx.AsyncClient
    monkeypatch.setattr(main.httpx, "AsyncClient", lambda **_: client(transport=httpx.MockTransport(handler)))


def analyze():
    return asyncio.run(main.analyze_logs(main.AnalyzeRequest(logs="connection refused to db:5432")))


def test_uses_structured_model_answer(monkeypatch):
    answer = {"likely_cause": "db is down", "recommendations": ["restart db"], "confidence": 0.9}
    respond_with(monkeypatch, lambda _: httpx.Response(200, json={"response": json.dumps(answer)}))
    res = analyze()
    assert (res["engine"], res["likely_cause"], res["confidence"]) == ("ollama", "db is down", 0.9)


@pytest.mark.parametrize("response", [
    httpx.Response(404, json={"error": "model not found"}),
    httpx.Response(200, json={"response": "not json"}),
    httpx.Response(200, json={"response": '{"likely_cause": "x", "recommendations": ["y"], "confidence": 7}'}),
])
def test_falls_back_to_rules_on_bad_answers(monkeypatch, response):
    respond_with(monkeypatch, lambda _: response)
    res = analyze()
    assert res["engine"] == "deterministic-fallback"
    assert "connectivity" in res["likely_cause"]
