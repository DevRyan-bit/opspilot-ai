# University Project Documentation

## Project Title
**OpsPilot AI — Intelligent DevOps Automation, Deployment and Infrastructure Reliability Platform**

## Abstract
See `docs/project-abstract.md`.

## Problem Statement
See `docs/problem-statement.md`.

## Objectives
See `docs/objectives.md`.

## Scope and Limitations
See `docs/scope-and-limitations.md`.

## System Architecture
- Overview and Mermaid diagram: `docs/architecture.md`
- AI design: `docs/ai-architecture.md`
- Infrastructure: `docs/infrastructure-documentation.md`

## Technology Stack and Justification
| Area | Technology | Rationale |
|---|---|---|
| Frontend | React, TypeScript, Vite, Tailwind, Recharts | Modern, typed, component-based UI with efficient build tooling and clear data visualization |
| Backend | FastAPI, SQLAlchemy, PostgreSQL | High-performance Python APIs, strong ORM/migrations, reliable relational storage |
| Auth/Security | JWT, Argon2, RBAC | Stateless auth, secure password hashing, least-privilege access control |
| Containers | Docker, Docker Compose | Reproducible local environments and service orchestration |
| Orchestration/IaC | Kubernetes (local), Terraform, Ansible | Industry-relevant deployment and infrastructure automation patterns |
| CI/CD | GitHub Actions, GitLab CI | Widely used automation pipelines for build/test/scan/deploy |
| Observability | Prometheus, Grafana, Loki, Promtail, Alertmanager, Node Exporter, cAdvisor | Open-source metrics, dashboards, logs, and alerting |
| DevSecOps | Trivy, Gitleaks, Bandit, dependency audits | Layered vulnerability and secret detection |
| AI | Ollama (local) + deterministic fallback | Privacy-preserving local inference with guaranteed availability via rules |

## Database Design
- Initial schema and entities: `docs/database-schema.md`
- Alembic migration: `backend/alembic/versions/0001_initial.py`

## API Documentation
- Endpoint groups and auth model: `docs/api-documentation.md`
- Interactive OpenAPI (runtime): `http://localhost:8000/docs`

## CI/CD, Monitoring, and Security
- CI/CD: `docs/ci-cd-documentation.md`
- Monitoring: `docs/monitoring-guide.md`
- Security: `docs/security-guide.md`

## Testing
- Strategy and verified results: `docs/testing-report.md`

## Deployment and Demonstration
- Installation: `docs/installation.md`
- Deployment: `docs/deployment-guide.md`
- End-to-end demo: `docs/demo-workflow.md`
- Troubleshooting: `docs/troubleshooting.md`

## Engineering Decisions (Summary)
- **Local-first, no paid dependencies**: ensures reproducibility and zero mandatory cost.
- **Deterministic AI fallback**: maintains core diagnostic functionality without Ollama/model availability.
- **Advisory AI**: prevents unsafe automatic operational actions; requires explicit authorization for sensitive changes.
- **Modular monorepo**: clear separation of frontend, backend, AI, infra, monitoring, and security concerns.
- **Security by default**: env-based secrets, non-root containers, RBAC, no arbitrary command execution from untrusted input.

## Screenshots (capture instructions)
Capture genuine screenshots from a running environment:
1. Login/Register page (`/login`, `/register`)
2. Dashboard with KPIs/charts
3. Applications, Deployments, Pipelines pages
4. Monitoring and Grafana dashboard (http://localhost:3000)
5. Incidents (including simulated failure and AI summary)
6. Security Center scan history
7. OpsPilot Copilot analysis output
Store under `docs/screenshots/` and reference in README when available.

## Future Improvements
- WebSocket/SSE for real-time pipeline and incident updates
- Deeper Prometheus query integration and richer Grafana dashboards
- Full RBAC policy management UI and audit export
- Authenticated CI callbacks/webhooks with signature verification
- Enhanced E2E tests (Playwright) and performance/load testing
- Multi-environment deployment strategies (blue/green, canary) with automated verification
- Pluggable secret managers and SSO/OIDC integration
