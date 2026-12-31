# CI/CD Documentation

## Workflows
- **GitHub Actions**: `.github/workflows/ci.yml`, `.github/workflows/cd.yml`
- **GitLab CI**: `.gitlab-ci.yml`

## CI Pipeline Stages/Jobs
1. **Lint/Format checks**: Ruff (backend/ai-engine), ESLint (frontend) where configured.
2. **Tests**: Backend pytest, frontend build/test steps, AI engine tests (progressively enforced).
3. **Security**: Gitleaks secret scan, Trivy filesystem scan, Bandit for Python; dependency audit steps.
4. **Build**: Docker image builds for backend, frontend, ai-engine, sample-app; image tagging via workflow inputs/variables.
5. **Deploy (template/manual)**: Local docker-compose or Kubernetes-local targets with explicit triggers.
6. **Verify**: Post-deploy health checks (HTTP `/health` endpoints) and rollback hooks.

## Sample Application Lifecycle
`sample-app/` provides a deployable FastAPI service with `/health`, `/metrics`, and a controlled failure mode (`FAIL_MODE=true`) for incident demonstration. CI builds its image (`opspilot-sample-app:<tag>`) and deployment workflows can target Docker Compose or local Kubernetes.

## Pipeline Status Integration
- Platform records pipeline definitions and runs via `/api/v1/pipelines` and `/api/v1/pipelines/runs`.
- CI systems can post run/stage updates to backend APIs (authenticated) to reflect status/log references in the dashboard.

## Secrets and Environment
- Store registry credentials, tokens, and environment secrets in GitHub/GitLab secret stores (never in repo).
- Document required secrets in `.env.example` and workflow comments; use least privilege.
- No secrets are printed in logs.

## Rollback
- Deployment history and rollback records are maintained by backend (`/api/v1/deployments/{id}/rollback`).
- Runtime rollback execution depends on target:
  - **Docker Compose**: redeploy previous image tag and verify health.
  - **Kubernetes**: `kubectl rollout undo` / Helm rollback to previous revision.
- Workflows include rollback hooks/placeholders to be wired to target environments with explicit authorization.

## Running Locally
```bash
# simulate CI steps locally
make lint
make test
./scripts/security-scan.sh
docker build -t opspilot-sample-app:local ./sample-app
```
