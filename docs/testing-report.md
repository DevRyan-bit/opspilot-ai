# Testing Documentation

## Test Scope
- **Backend (`backend/app/tests/`)**: FastAPI unit/API tests using pytest + TestClient with in-memory SQLite fixtures.
  - `test_auth.py`: health endpoint, registration/login/me flow, protected route auth enforcement.
  - `test_access.py`, `test_alerts.py`, `test_observability.py`: permissions, validation, rollback, login limits, alert webhook, Prometheus/Loki integration.
  - `test_api.py`: application CRUD, incident simulation/listing.
- **AI Engine (`ai-engine/tests/`)**: rule-based analysis, structured model answers, and fallback when the model fails.
- **Frontend**: Vitest tests for the API client and monitoring page, plus type check and build.
- **Integration/Workflow**: Docker Compose service health checks, CI workflow validation (YAML/config execution in CI runners), and documented end-to-end demo steps.

## Running Tests
```bash
# all (scripted)
./scripts/test.sh
# or
make test

# backend (venv)
cd backend && PYTHONPATH=. .venv/bin/python -m pytest app/tests -q

# ai-engine
cd ai-engine && PYTHONPATH=. .venv/bin/python -m pytest tests -q

# frontend build check
cd frontend && npm run build
```

## Current Verified Results (2026-12-31)
- Backend: 20 passed. AI engine: 9 passed. Frontend: 4 passed; lint, type check and build succeed.
- Migrations: empty database, upgrade from the original schema with data kept, downgrade and re-upgrade, on PostgreSQL 16.
- End to end (`tests/e2e/alert_loop.sh`): incident opened 45 s after the failure with the service's logs and a diagnosis, and resolved 29 s after repair.
- AI diagnosis with `qwen2.5:3b` through a local Ollama: about 12 s.
- Deployment (`tests/e2e/deploy_rollback.sh`): on a kind cluster, an unhealthy release and a missing image were both rolled back automatically, with 0 of 180 API checks failing.

## Known Gaps
- CI workflows have not run on GitHub or GitLab yet.
- No browser tests.

## Quality Gates
All CI jobs must pass; see `docs/ci-cd-documentation.md`.
