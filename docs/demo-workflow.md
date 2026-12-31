# End-to-End Demonstration Scenario

This document describes the reproducible demonstration workflow for OpsPilot AI.

## Prerequisites
- Docker and Docker Compose installed and running
- Repository cloned, `.env` created (`cp .env.example .env`, set strong secrets)
- Optional: Ollama running with a local model for AI inference (fallback works without it)

## 1. Start the Platform
```bash
./scripts/up.sh
# or: docker compose up -d --build
```
Verify core services:
```bash
curl -fsS http://localhost:8000/health        # backend
curl -fsS http://localhost:8000/api/v1/ready  # backend + db
curl -fsS http://localhost:8100/health        # ai-engine
curl -fsS http://localhost:8081/health        # sample-app
```
Open UI: http://localhost:5173

## 2. Register and Authenticate
- Navigate to `/register`, create a user (first local user becomes `admin`).
- Login and confirm access to protected dashboard pages.

## 3. Register the Sample Application
- Go to **Applications** and add:
  - Name: `OpsPilot Sample App`
  - Repo URL: (this repository URL)
  - Description: demo workload for deployment/incident simulation

## 4. Trigger CI/CD Workflow (GitHub/GitLab)
- **GitHub Actions**: push to a branch or open PR to run `CI` workflow (`.github/workflows/ci.yml`) for lint/test/build/security/image steps. Manually dispatch `CD (Local Demo / Manual)` for deployment template steps.
- **GitLab CI**: push to GitLab remote to run `.gitlab-ci.yml` stages (manual build/deploy jobs as configured).
- Record pipeline/run in platform via **Pipelines** page (create pipeline, trigger run) or API to reflect status in dashboard.

## 5. Automated Tests and Security Scans
- CI executes backend/ai-engine tests, frontend build, Bandit/Gitleaks/Trivy scans (see workflow configs).
- Locally: `./scripts/test.sh` and `./scripts/security-scan.sh`.
- Ingest scan summaries into Security Center: `POST /api/v1/security/scans/ingest` (authenticated).

## 6. Build and Deploy Sample Application
```bash
docker build -t opspilot-sample-app:demo ./sample-app
docker compose up -d sample-app
# or deploy via workflow/Kubernetes manifests as documented
```
Record deployment in **Deployments** page/API (application, environment, image tag, status).

## 7. Verify Health and Collect Metrics
- Health: `curl http://localhost:8081/health` (expect `{"status":"ok"}`).
- Prometheus targets: http://localhost:9090/targets (backend, ai-engine, sample-app, exporters should be UP when running).
- Grafana: http://localhost:3000 → OpsPilot dashboards (Prometheus/Loki datasources provisioned).
- Frontend Monitoring/Dashboard pages show backend-recorded data and integration status.

## 8. Introduce Controlled Failure
```bash
# enable failure mode on sample app
FAIL_MODE=true docker compose up -d sample-app
# or: docker compose stop sample-app && FAIL_MODE=true docker compose up -d sample-app
curl http://localhost:8081/health  # returns unhealthy payload
```
Alternative: use **Incidents → Simulate Failure** in UI to create a demonstration incident record.

## 9. Detect Failure, Generate Incident, Analyze
- Create incident (manual or via simulation) with logs/context: `connection refused / healthcheck failed` etc.
- In **Incidents**, click **AI Analyze** or use **OpsPilot Copilot** with pasted logs.
- Copilot returns likely cause, evidence, recommendations, and confidence using Ollama (if available) or deterministic fallback. Output is advisory only.

## 10. Restore and Verify Recovery
```bash
FAIL_MODE=false docker compose up -d sample-app
curl http://localhost:8081/health  # expect ok
```
- Mark incident acknowledged/resolved in UI.
- Record successful deployment/rollback history as appropriate.
- Confirm recovery in dashboard/monitoring views.

## Reproducibility Notes
- All steps use local open-source services and documented commands.
- External blockers (Docker Compose unavailable, Ollama not installed, no CI runner) prevent runtime execution of those specific steps but do not invalidate configurations; use documented fallbacks (deterministic AI, local scripts, manual API recording).
- Do not claim cloud/K8s execution unless performed in an environment with required tooling.
