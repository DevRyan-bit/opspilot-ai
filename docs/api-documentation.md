# OpsPilot AI - API Documentation (Phase 1 Stub)

Base URL (local dev): `http://localhost:8000`
OpenAPI: `/docs` (Swagger UI), `/openapi.json`

## Planned Endpoint Groups
- `GET /health`, `GET /api/v1/ready` - service health/readiness
- `/api/v1/auth/*` - register, login, refresh, logout, me (JWT)
- `/api/v1/auth/oauth/*` - sign in with Google, GitHub, Bitbucket or Microsoft
- `/api/v1/users/*`, `/api/v1/admin/*` - user management, roles, activity logs (RBAC)
- `/api/v1/applications/*` - managed applications/environments
- `/api/v1/pipelines/*`, `/api/v1/deployments/*` - runs, stages, logs, history, rollback
- `/api/v1/incidents/*` - detection, lifecycle, summaries, history
- `/api/v1/security/*` - scans, findings, history, remediation
- `/api/v1/monitoring/*` - metrics queries/proxies, alerts, health checks
- `/api/v1/ai/*` - Copilot analysis endpoints (advisory; Ollama or rule-based fallback)

## Authentication & Authorization
- JWT bearer tokens; passwords hashed with Argon2/bcrypt.
- Roles: `admin`, `developer`. Protected endpoints enforce RBAC.
- No unauthenticated execution of arbitrary commands.

## Error Handling
- Consistent JSON error responses with codes/messages; validation errors via FastAPI/Pydantic.
- Structured logging without secrets.

> Detailed request/response schemas will be generated from OpenAPI and expanded as endpoints are implemented (Phase 2+).
