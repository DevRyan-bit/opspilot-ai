# OpsPilot AI Architecture & Implementation Plan

## 1. Goals and Non-goals
- **Goals**: Working local-first DevOps platform demonstrating CI/CD tracking, monitoring, security scanning, incident management, and AI-assisted diagnostics with Ollama + deterministic fallback. Reproducible demo scenario, documented and testable.
- **Non-goals (v1)**: Multi-tenant SaaS, automatic cloud provisioning without explicit action, fake/live-pretending metrics, mandatory paid AI APIs, executing unauthenticated arbitrary commands.

## 2. System Architecture
```mermaid
flowchart LR
  User[Engineer/Admin] --> FE[React Dashboard]
  FE --> BE[FastAPI Backend]
  BE --> DB[(PostgreSQL)]
  BE --> Redis[(Redis)]
  BE --> AI[AI Engine Service]
  AI --> Ollama[Ollama Local LLM]
  AI --> Rules[Rule-based Fallback]
  BE --> Prom[Prometheus]
  Prom --> AM[Alertmanager]
  Prom --> Grafana[Grafana]
  Prom --> NE[Node Exporter]
  Prom --> Cad[cAdvisor]
  Apps[Sample App / Targets] --> Prom
  Logs[Container/App Logs] --> Promtail --> Loki
  BE --> Loki
  CI[GitHub Actions / GitLab CI] --> Sec[Trivy/Gitleaks/Bandit/Dep Audit]
  CI --> Registry[Local Image Tags]
  CI --> Deploy[Docker/K8s Local Deploy]
  Deploy --> Health[Health Checks]
  Health --> BE
  BE --> Inc[Incident Manager]
```

## 3. Component Responsibilities
- **Frontend**: Auth flows, dashboards, pipeline/deployment views, incidents, security center, OpsPilot Copilot chat, admin/activity logs. Polling/WebSocket-ready API integration; clear labeling for demo vs live data.
- **Backend**: REST API (OpenAPI), JWT/RBAC, persistence, pipeline/deployment/incident/security models, integrations clients (Prometheus/Loki/Alertmanager/CI metadata), audit logging, orchestration triggers (authorized only), migrations/seeds.
- **AI Engine**: `/analyze/logs`, `/analyze/deployment`, `/analyze/security`, `/incident/summary` endpoints; provider interface (`OllamaProvider`, `RuleBasedProvider`); confidence scoring; advisory-only outputs.
- **Monitoring**: Pre-provisioned Prometheus scrape targets, alert rules, Grafana dashboards/datasources, Loki/Promtail log pipeline.
- **Security**: CI-integrated scans producing machine-readable reports ingested/displayed by backend; secure defaults (non-root images, no secret logging).
- **Infra/IaC**: Docker Compose default; Kubernetes manifests for local cluster (Minikube/Kind); Terraform/Ansible examples runnable locally where possible.

## 4. Data Model (initial)
- `users`, `roles`, `user_activity_logs`
- `applications`, `environments`
- `pipelines`, `pipeline_runs`, `pipeline_stages`, `build_logs`
- `deployments`, `deployment_history`, `rollbacks`
- `incidents`, `incident_events`, `incident_comments`
- `security_scans`, `vulnerabilities`
- `health_checks`, `alerts`

## 5. Security & Safety Principles
- No hardcoded credentials; env-based config and `.env.example`.
- Password hashing (Argon2/bcrypt), JWT access/refresh, RBAC (`admin`, `developer`).
- Protected APIs, input validation, no arbitrary command execution from unauthenticated/user-supplied payloads.
- Non-root containers, least privilege, sanitized logs, secrets never exposed.
- AI actions advisory by default; sensitive ops require explicit authorization.

## 6. Phased Implementation Plan

| Phase | Scope | Key Deliverables | Verification |
|---|---|---|---|
| 1 | Architecture & init | Monorepo scaffold, configs, compose skeleton, docs plan | Structure present, docs initialized |
| 2 | Backend core | FastAPI app, DB models/migrations, auth/RBAC, core APIs | Unit/API tests, OpenAPI, app boots |
| 3 | Frontend | Dashboard/UI shell, auth pages, module views, charts/tables | Build passes, UI renders with API |
| 4 | Docker/local infra | Working compose stack, sample app, networking/health | `docker compose up` healthy |
| 5 | CI/CD & deploy | GH Actions/GitLab CI, pipeline tracking, rollback | Pipelines valid, demo workflow runs |
| 6 | Monitoring | Prom/Grafana/Loki/Alertmanager integration & dashboards | Metrics/logs/alerts visible |
| 7 | DevSecOps | Trivy/Gitleaks/Bandit/dep checks, reports ingestion/UI | Scans run, findings displayed |
| 8 | AI assistant | Ollama provider, rule fallback, Copilot APIs/UI | Fallback tests, analysis outputs |
| 9 | Incidents & rollback | Auto-detection, incident lifecycle, simulated failure | E2E incident demo reproducible |
| 10 | Testing/docs/final | Full test suite, docs, screenshots, polish | All DoD checks satisfied |

## 7. Definition of Done (tracked)
- Frontend/backend/db/auth running; compose starts environment.
- Sample app deployable; CI/CD configs valid; security & monitoring integrated.
- Incident generation and AI (or documented fallback) working.
- Tests passing and documentation complete for publication.

## 8. Current Status (Phase 1)
- [x] Workspace inspected (initially empty)
- [x] Monorepo structure created
- [x] Root config files added (`.gitignore`, `.env.example`, `Makefile`, `docker-compose.yml`, `README`)
- [ ] Backend/FastAPI scaffold and dependencies
- [ ] Frontend/Vite scaffold
- [ ] Monitoring/security/IaC baseline configs
- [ ] Initial docs set (architecture, API, deployment, etc.)
- [ ] Verification of scaffold bootstraps
