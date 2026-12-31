# Testing Documentation

## Test Scope
- **Backend (`backend/app/tests/`)**: FastAPI unit/API tests using pytest + TestClient with in-memory SQLite fixtures.
  - `test_auth.py`: health endpoint, registration/login/me flow, protected route auth enforcement.
  - `test_api.py`: application CRUD, incident simulation/listing.
- **AI Engine (`ai-engine/tests/`)**: placeholder/basic tests (expand with fallback analysis tests).
- **Frontend**: TypeScript build verification (`npm run build`); component/integration tests can be added with Vitest/React Testing Library as dependencies and configs evolve.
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

## Current Verified Results (local environment)
- Backend: `5 passed` (auth, protected routes, application CRUD, incident simulation) in project venv.
- Frontend: production build succeeded (`vite build`).
- Python syntax checks passed for backend/ai-engine/sample-app modules.
- Docker Compose runtime validation: **blocked in this environment** (Docker Compose plugin/`docker-compose` not available). Compose file and service configs are provided for environments with Docker Compose.

## Known Gaps / Next Improvements
- Expand backend coverage (RBAC admin-only endpoints, pipelines/deployments/security/monitoring APIs, DB migration tests on PostgreSQL).
- Add AI fallback unit tests and HTTP contract tests.
- Add frontend automated tests and E2E (Playwright/Cypress) for critical flows.
- Execute full containerized integration tests in CI runners with Docker available.

## Quality Gates
- CI workflows include lint, test, and security stages; enforcement levels should be tightened (remove `allow_failure`/`|| true`) once baseline issues are resolved and environments are stable.
