# OpsPilot AI

**OpsPilot AI** is a local-first DevOps automation, deployment, observability, security, and incident-management platform. It integrates a FastAPI backend, React/TypeScript dashboard, CI/CD workflow examples, Prometheus/Grafana/Loki monitoring, DevSecOps scanning, and a local AI assistant (Ollama) with deterministic rule-based fallback.

> Designed as a professional, production-inspired engineering platform and university final-year/portfolio project. No mandatory paid services.

## Features
- **Dashboard**: Applications, deployment success/failure/rate, pipeline activity, incidents, security summaries, and infrastructure integration status (real backend data; demo/disconnected states clearly labeled).
- **Auth & Admin**: Registration/login, JWT access/refresh tokens, Argon2 password hashing, RBAC (admin/developer), user/activity views, protected APIs.
- **CI/CD**: Pipeline/run tracking APIs and UI, GitHub Actions + GitLab CI configs for lint/test/build/scan/deploy/verify stages, rollback recording/hooks.
- **Monitoring & Observability**: Prometheus, Grafana, Alertmanager, Loki, Promtail, Node Exporter, cAdvisor configs; metrics/logs/alerts integration points and provisioned dashboards.
- **DevSecOps**: Trivy, Gitleaks, Bandit, dependency audit integration/configs; scan ingestion and Security Center UI.
- **OpsPilot Copilot**: Contextual log/failure/incident/security analysis via local Ollama when available; deterministic fallback diagnostics always available. Advisory-only recommendations.
- **Incident Management**: Incident lifecycle (open/ack/resolved), severity/source tracking, simulation endpoint/UI, AI-assisted summaries.
- **IaC**: Local-first Docker Compose, Kubernetes manifests, Terraform Docker-provider example, Ansible local checks (no automatic cloud provisioning).

## Architecture
```mermaid
flowchart LR
  User --> FE[React Dashboard]
  FE --> BE[FastAPI]
  BE --> DB[(PostgreSQL)]
  BE --> Redis[(Redis)]
  BE --> AI[AI Engine]
  AI --> Ollama[Ollama Local]
  AI --> Rules[Rule Fallback]
  BE --> Prom[Prometheus] --> Grafana[Grafana]
  Prom --> AM[Alertmanager]
  Promtail --> Loki[Loki] --> Grafana
  CI[GitHub/GitLab CI] --> Sec[Trivy/Gitleaks/Bandit]
  Sample[Sample App] --> Prom
```
See `docs/architecture.md` and `docs/ai-architecture.md` for details.

## Repository Structure
```
opspilot-ai/
├── frontend/                # React + TypeScript + Vite + Tailwind
├── backend/                 # FastAPI, SQLAlchemy, Alembic, tests
├── ai-engine/               # Ollama + deterministic fallback service
├── sample-app/              # Deployable demo app with /health, /metrics, FAIL_MODE
├── monitoring/              # Prometheus, Grafana, Loki, Promtail, Alertmanager
├── infrastructure/          # Terraform, Ansible, Kubernetes manifests
├── security/                # Reports/output location for scans
├── scripts/                 # setup/validate/dev/up/down/test/migrate/clean/security
├── docs/                    # Architecture, API, deployment, security, testing, etc.
├── .github/workflows/       # CI and CD templates
├── .gitlab-ci.yml
├── docker-compose.yml
├── Makefile
└── .env.example
```

## Quick Start
### Prerequisites
- Docker + Docker Compose (recommended for full stack)
- Python 3.12+ and Node.js/npm for local dev
- Optional: Ollama for local AI, Trivy/Gitleaks for local scans, kubectl/Kind/Minikube for K8s

### Setup
```bash
./scripts/validate.sh
./scripts/setup.sh          # or: make setup
cp .env.example .env        # edit secrets/URLs as needed
```

### Run (Docker Compose)
```bash
./scripts/up.sh             # or: make up
# docker compose up -d --build
```
**Services:** Frontend http://localhost:5173 · Backend http://localhost:8000/docs · AI Engine http://localhost:8100/health · Sample App http://localhost:8081/health · Prometheus http://localhost:9090 · Grafana http://localhost:3000 · Alertmanager http://localhost:9093

### Database
```bash
./scripts/migrate.sh        # Alembic (when DB reachable)
make seed                   # idempotent local seed/admin bootstrap
```

## Development Commands
```bash
make setup|validate|dev|up|down|logs|build|test|lint|format|migrate|seed|security|clean
./scripts/test.sh           # backend + ai-engine + frontend build
./scripts/security-scan.sh  # local scans where tools installed
```

## Testing (verified locally)
- **Backend**: 5 pytest cases passed (health, auth register/login/me, protected auth, application CRUD, incident simulation) in `backend/.venv`.
- **AI engine**: 6 pytest cases passed (deterministic analysis patterns, fallback behavior, health endpoint).
- **Frontend**: production build succeeded (`vite build`).
- **Environment validation**: `./scripts/validate.sh` reports available tooling and missing prerequisites.
- **Docker Compose runtime**: not executed in this environment because Docker Compose plugin/`docker-compose` is unavailable (see Limitations). Configs/scripts provided for Docker-enabled environments.

## CI/CD
- GitHub Actions: `.github/workflows/ci.yml`, `.github/workflows/cd.yml`
- GitLab CI: `.gitlab-ci.yml`
- Stages include lint, tests, security scans, image builds, and manual/template deploy & verification hooks. See `docs/ci-cd-documentation.md`.

## Security
- Local secret scanning, vulnerability scanning, and Python SAST supported via Trivy/Gitleaks/Bandit and CI integrations.
- Secure defaults: env-based secrets, non-root containers, RBAC, no unauthenticated arbitrary command execution, no secrets in logs.
- See `docs/security-guide.md`.

## AI (OpsPilot Copilot)
- Local inference via Ollama (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`) with health/model awareness.
- **Deterministic fallback** always available when Ollama is not installed/running or fails.
- Recommendations are advisory; no automatic dangerous operational actions. See `docs/ai-architecture.md`.

## End-to-End Demo
Reproducible workflow (start platform → register → add sample app → CI/CD → scans → deploy → verify/metrics → induce failure → incident + AI diagnosis → recover) documented in `docs/demo-workflow.md`.

## Documentation Index
- `docs/architecture.md`, `docs/ai-architecture.md`, `docs/database-schema.md`
- `docs/installation.md`, `docs/deployment-guide.md`, `docs/infrastructure-documentation.md`
- `docs/api-documentation.md`, `docs/ci-cd-documentation.md`
- `docs/monitoring-guide.md`, `docs/security-guide.md`
- `docs/testing-report.md`, `docs/troubleshooting.md`
- `docs/demo-workflow.md`, `docs/university-project-documentation.md`

## Limitations & External Prerequisites
- Full container stack runtime, Prometheus/Grafana live data collection, and K8s execution require Docker/Compose and/or cluster tooling in the target environment.
- Ollama/model required only for LLM-based analysis; deterministic fallback remains functional.
- Cloud deployment is optional, explicit, and **not claimed as tested** here; no cloud resources are created automatically.
- Some CI jobs are intentionally tolerant (`continue-on-error`/manual) to accommodate scaffold-to-harden progression; tighten enforcement per environment baselines.

## License
MIT — see `LICENSE`.
