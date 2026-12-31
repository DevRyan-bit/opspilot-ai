# OpsPilot AI

**OpsPilot AI** is a local-first DevOps automation, deployment, observability, security, and incident-management platform. It integrates a FastAPI backend, React/TypeScript dashboard, CI/CD workflow examples, Prometheus/Grafana/Loki monitoring, DevSecOps scanning, and a local AI assistant (Ollama) with deterministic rule-based fallback.

> Designed as a professional, production-inspired engineering platform and university final-year/portfolio project. No mandatory paid services.

## Features
- **Dashboard**: Applications, deployment success/failure/rate, pipeline activity, incidents, security summaries, and infrastructure integration status (real backend data; demo/disconnected states clearly labeled).
- **Auth & Admin**: Registration/login, optional sign-in with Google, GitHub, Bitbucket and Microsoft (`docs/social-login.md`), JWT access/refresh tokens, Argon2 password hashing, RBAC (admin/developer), user/activity views, protected APIs.
- **CI/CD**: Pipeline/run tracking APIs and UI, GitHub Actions + GitLab CI configs for lint/test/build/scan/deploy/verify stages, deployment and rollback records. CI checks block on failure.
- **Monitoring & Observability**: Prometheus, Blackbox Exporter, Grafana, Alertmanager, Loki, Alloy, Node Exporter and cAdvisor. The UI shows live service health from Prometheus.
- **DevSecOps**: Trivy, Gitleaks, Bandit, dependency audit integration/configs; scan ingestion and Security Center UI.
- **OpsPilot Copilot**: Contextual log/failure/incident/security analysis via local Ollama when available; deterministic fallback diagnostics always available. Advisory-only recommendations.
- **Incident Management**: Incident lifecycle (open/ack/resolved), severity/source tracking, opened and resolved automatically by alerts, with the failing service's logs and an AI diagnosis attached.
- **IaC**: Local-first Docker Compose, Helm chart for Kubernetes, Terraform Docker-provider example, Ansible local checks (no automatic cloud provisioning).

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
  BE --> Loki
  BE --> Prom[Prometheus] --> Grafana[Grafana]
  Prom --> AM[Alertmanager] -- webhook --> BE
  Alloy --> Loki[Loki] --> Grafana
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
├── monitoring/              # Prometheus, Grafana, Loki, Alloy, Alertmanager
├── infrastructure/          # Helm chart, Terraform, Ansible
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
- Python 3.14 and Node.js 24 for local dev
- Optional: Ollama for local AI, Trivy/Gitleaks for local scans, kubectl/Kind/Minikube for K8s

### Setup
```bash
./scripts/validate.sh
./scripts/setup.sh          # or: make setup; creates .env with random secrets
```

### Run (Docker Compose)
```bash
./scripts/up.sh             # or: make up
# docker compose up -d --build
```
**Services:** Frontend http://localhost:5173 · Backend http://localhost:8000/docs · AI Engine http://localhost:8100/health · Sample App http://localhost:8081/health · Prometheus http://localhost:9090 · Grafana http://localhost:3000 · Alertmanager http://localhost:9093

### Database
Migrations run automatically before the backend starts. `make seed` creates an admin and prints its password.

## Development Commands
```bash
make setup|validate|dev|up|down|logs|build|test|lint|format|migrate|seed|security|clean
./scripts/test.sh           # backend + ai-engine + frontend build
./scripts/security-scan.sh  # local scans where tools installed
```

## Testing
```bash
./scripts/test.sh             # backend, AI engine and frontend tests, frontend build
./tests/e2e/alert_loop.sh       # full stack: break a service, check the incident, repair it
./tests/e2e/deploy_rollback.sh  # temporary Kubernetes cluster: ship bad releases, check they roll back
```
The end-to-end tests create their own environments and delete them afterwards. Before `alert_loop.sh`, run `./scripts/down.sh` ; both use the same ports.

## CI/CD
`.github/workflows/ci.yml` runs on pushes to the main branch and on pull requests: lint, tests, migrations against PostgreSQL, dependency audit, secret and configuration scans, image builds with vulnerability scans, and the end-to-end test. Any failure fails the build. `.gitlab-ci.yml` runs the core checks on GitLab.

`cd.yml` publishes images tagged by commit, then deploys them with Helm, smoke tests the release and rolls back if it fails. Deployment starts once you connect a cluster: see `docs/deployment-guide.md`.

## Security
- Failed logins are rate limited; only an owner or admin can change an application; ports are published on localhost only.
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

## Limitations
- Deployment is tested on temporary kind clusters only, not on a cloud cluster.
- The Helm chart does not include the monitoring stack, and runs one PostgreSQL instance. Daily backups stay on the same server unless you copy them away.
- The deployments page records deployments; `scripts/deploy.sh` runs them.
- AI diagnosis with a model needs Ollama; otherwise built-in rules answer.
- Alloy reads the Docker socket and cAdvisor runs privileged. Use this stack on a development machine only.

## License
MIT — see `LICENSE`.
# opspilot-ai
