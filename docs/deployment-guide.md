# Deployment Guide

## Prerequisites
- Docker and Docker Compose plugin (or `docker-compose`)
- Git
- Optional: Node.js/npm and Python 3.14 for local (non-container) dev
- Optional: Ollama for local LLM inference (AI fallback works without it)
- Optional: kubectl + Minikube/Kind for local Kubernetes

## Quick Start (Docker Compose)
```bash
git clone <repo-url> opspilot-ai
cd opspilot-ai
./scripts/ensure-env.sh
# edit .env and change SECRET_KEY and database passwords

docker compose up -d --build
# or: ./scripts/up.sh
```

## Service URLs
- Frontend: http://localhost:5173
- Backend API / OpenAPI: http://localhost:8000/docs
- AI Engine: http://localhost:8100/health
- Sample App: http://localhost:8081/health
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000
- Alertmanager: http://localhost:9093

## Database Initialization
- Backend attempts `create_all` on startup for dev convenience.
- Alembic is configured for migrations:
```bash
./scripts/migrate.sh
# or: cd backend && PYTHONPATH=. .venv/bin/alembic upgrade head
```
- Seed demo/admin data (idempotent):
```bash
cd backend && PYTHONPATH=. .venv/bin/python -m app.db.seed
# or: make seed
```

## Local Kubernetes (Optional)
```bash
# create cluster (example)
kind create cluster --name opspilot
kubectl apply -f infrastructure/kubernetes/namespace.yaml
kubectl apply -f infrastructure/kubernetes/
```
Manifests in `infrastructure/kubernetes/` provide baseline deployments/services for local clusters. Adjust image names/tags and secrets for your environment. Cloud deployment is not automatic and not claimed unless explicitly tested.

## Rollback
- **Docker Compose**: redeploy previous known-good image tag and restart service, then verify `/health`.
- **Kubernetes**: `kubectl rollout undo deployment/<name> -n opspilot` or Helm rollback if using chart.
- Platform records rollback events via API for audit/history.

## Health Verification
```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/api/v1/ready
curl -fsS http://localhost:8081/health
```

## Notes
- Default configuration is for local development/demonstration. Harden secrets, TLS, network policies, and access controls before any non-local exposure.
- Do not create cloud resources automatically; IaC examples are provided for explicit, user-controlled use.
