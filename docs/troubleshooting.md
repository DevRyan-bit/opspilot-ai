# Troubleshooting Guide

## Common Issues

### Backend cannot connect to database
- **Symptoms**: `/api/v1/ready` returns degraded, startup logs show DB connection errors.
- **Checks**: `docker compose ps postgres`, verify `DATABASE_URL` in `.env`, ensure Postgres healthy.
- **Fix**: `docker compose up -d postgres`, wait for healthcheck, then restart backend. Run `./scripts/migrate.sh`.

### Authentication fails / 401 errors
- **Checks**: ensure user registered, correct password, token not expired, `SECRET_KEY` consistent across restarts for issued tokens.
- **Fix**: re-login to obtain fresh tokens; verify `Authorization: Bearer <token>` header.

### Frontend cannot reach API
- **Checks**: `VITE_API_BASE_URL` in `.env`, backend running on port 8000, CORS origins include frontend URL.
- **Fix**: update `.env`, restart frontend dev server/build; confirm `http://localhost:8000/docs` reachable.

### Docker Compose not found
- **Symptoms**: `docker compose` / `docker-compose` command unavailable.
- **Fix**: install Docker Engine + Compose plugin for your OS. In restricted environments, run services locally (Python/Node) with external Postgres/Redis if available; use `./scripts/validate.sh`.

### Ollama/AI unavailable
- **Symptoms**: Copilot responses indicate fallback engine.
- **Expected behavior**: system remains functional with deterministic rule-based diagnostics.
- **Fix (optional)**: install/start Ollama, pull model (`ollama pull qwen2.5:3b`), set `OLLAMA_BASE_URL`/`OLLAMA_MODEL`, restart ai-engine.

### Prometheus/Grafana show no data
- **Checks**: targets up in Prometheus (`/targets`), services exposing `/metrics`, correct scrape configs and networking.
- **Fix**: ensure compose stack running, verify container names/ports match `monitoring/prometheus/prometheus.yml`.

### Security tools missing locally
- **Symptoms**: `./scripts/security-scan.sh` skips tools.
- **Fix**: install Trivy/Gitleaks/Bandit as available for your platform; CI workflows run scans in CI environments. Bandit is included in backend dev deps (`backend/.venv/bin/bandit`).

### Port conflicts
- **Fix**: stop conflicting services or adjust port mappings in `docker-compose.yml` and corresponding env/URLs.

## Logs
```bash
docker compose logs -f backend
docker compose logs -f ai-engine
docker compose logs -f sample-app
```
Application logs use structured logging; do not log secrets.

## Reset (safe)
- `./scripts/clean.sh` removes caches/build artifacts only (no volumes/.env deleted).
- To reset containers: `docker compose down` (preserves volumes). Use `docker compose down -v` only if you intentionally want to delete data volumes.
