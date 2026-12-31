from fastapi.testclient import TestClient


def auth_header(client: TestClient, username="admin1", email="admin1@example.com"):
    client.post("/api/v1/auth/register", json={"email": email, "username": username, "password": "Password123!"})
    r = client.post("/api/v1/auth/login", json={"username": username, "password": "Password123!"})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_application_crud(client: TestClient):
    h = auth_header(client)
    r = client.post("/api/v1/applications", json={"name": "Sample", "description": "demo", "repo_url": "http://example/repo.git"}, headers=h)
    assert r.status_code == 201
    app_id = r.json()["id"]

    r = client.get("/api/v1/applications", headers=h)
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.get(f"/api/v1/applications/{app_id}", headers=h)
    assert r.status_code == 200

    r = client.patch(f"/api/v1/applications/{app_id}", json={"status": "inactive"}, headers=h)
    assert r.status_code == 200
    assert r.json()["status"] == "inactive"

    r = client.delete(f"/api/v1/applications/{app_id}", headers=h)
    assert r.status_code == 204


def test_incident_simulation(client: TestClient):
    h = auth_header(client, "user2", "user2@example.com")
    r = client.post("/api/v1/incidents/simulate", headers=h)
    assert r.status_code == 201
    assert r.json()["source"] == "simulation"

    r = client.get("/api/v1/incidents", headers=h)
    assert r.status_code == 200
    assert len(r.json()) >= 1
