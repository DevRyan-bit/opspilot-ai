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

## Database
Migrations run before the backend starts. `make seed` creates an admin and prints its password.

## Kubernetes
The Helm chart in `infrastructure/helm/opspilot` runs the whole application with PostgreSQL and Redis. Secrets are generated on first install and kept. The monitoring stack is not in the chart; to use one already in your cluster, set `PROMETHEUS_URL`, `LOKI_URL` and `ALERTMANAGER_URL` under `backendEnv`.

Try it locally (needs `kind`, `kubectl` and `helm`):
```bash
docker compose build
kind create cluster --name opspilot
docker save --platform linux/amd64 -o images.tar opspilot-{backend,frontend,ai-engine,sample-app}:local   # linux/arm64 on ARM
kind load image-archive --name opspilot images.tar && rm images.tar
IMAGE_TAG=local ./scripts/deploy.sh
kubectl port-forward -n opspilot svc/opspilot-frontend 8080:80   # http://localhost:8080
```

`scripts/deploy.sh` installs the release, waits for every pod to be ready, and runs a smoke test inside the cluster. If anything fails it returns to the last good release and exits with an error, so the pipeline fails too.

`./tests/e2e/deploy_rollback.sh` proves this in a temporary cluster.

## First admin and new users
In production nobody can register, so a stranger cannot claim a new install. Create the first admin, whose password is printed once:
```bash
kubectl exec -n opspilot deploy/opspilot-backend -- python -m app.db.seed
```
Add everyone else on the **Users** page. They can then connect Google, GitHub and so on in **Settings**. To let anyone register, set `ALLOW_REGISTRATION: "true"` under `backendEnv`.

## Public address with Cloudflare Tunnel
Needs a domain that is active in your Cloudflare account, and a tunnel created there.
```bash
read -rs TOKEN   # paste the tunnel token; it stays out of your shell history
kubectl create secret generic cloudflare-tunnel -n opspilot --from-literal=token="$TOKEN"
```
Deploy with `--set tunnel.enabled=true --set backendEnv.PUBLIC_URL=https://<hostname>`. Then, in Cloudflare, open the tunnel and add a *Published application* route from that hostname to `http://opspilot-frontend.opspilot.svc.cluster.local:80`.

## Public address without a domain
A Cloudflare Worker can publish the Docker Compose stack on a free `workers.dev` address. The site is online only while that computer and its tunnel are running.

1. In `.env`, set `APP_ENV=production`, `APP_DEBUG=false`, and `PUBLIC_URL` and `BACKEND_CORS_ORIGINS` to the Worker's `https://` address. Then run `docker compose up -d --build`.
2. Run a Cloudflare Tunnel on the same computer. It needs no routes.
3. Under *Workers VPC*, create an HTTP service for that tunnel with host `127.0.0.1` and HTTP port `5173`.
4. Deploy `infrastructure/cloudflare/worker.js` with that service bound as `APP`.

## Backups
PostgreSQL is dumped once a day to a separate volume, and the newest 7 are kept. This protects against mistakes and bad migrations, **not** against losing the server, so copy them elsewhere regularly:
```bash
kubectl cp -c backup opspilot/opspilot-postgres-0:/backups ./backups
```
To restore, stop the backend, load a dump, and start it again:
```bash
kubectl scale -n opspilot deploy/opspilot-backend --replicas=0
kubectl exec -n opspilot opspilot-postgres-0 -c backup -- ls /backups
kubectl exec -n opspilot opspilot-postgres-0 -c backup -- pg_restore --clean --if-exists -d opspilot /backups/<file>.dump
kubectl scale -n opspilot deploy/opspilot-backend --replicas=1
```

## Automatic deployment from GitHub
When CI passes on the main branch, `cd.yml` publishes images to GitHub Container Registry, tagged with the commit. To also deploy them:

1. Let the cluster pull the images. Create a token with only `read:packages`, then:
   ```bash
   kubectl create namespace opspilot
   kubectl create secret docker-registry ghcr -n opspilot --docker-server=ghcr.io --docker-username=<you> --docker-password=<token>
   ```
2. In the repository settings, create an environment named `staging` with a secret `KUBECONFIG`. Use a service account limited to the `opspilot` namespace, not your admin access.
3. Set the repository variable `DEPLOY_ENABLED` to `true`.
4. Optional: to record deployments in OpsPilot, set the variable `OPSPILOT_URL` and the secrets `OPSPILOT_USERNAME` and `OPSPILOT_PASSWORD`.

The cluster's API must be reachable from GitHub's runners. Do not use a self-hosted runner with a public repository: a pull request from a stranger could run code on it.

## Rollback
- **Kubernetes:** automatic when a deployment fails. By hand: `helm history opspilot -n opspilot`, then `helm rollback opspilot <revision> -n opspilot --wait`.
- **Docker Compose:** set `IMAGE_TAG` to an earlier tag and run `docker compose up -d --no-build`.

A rollback does not undo database migrations. Keep each migration compatible with the previous release: add columns first, and remove old ones a release later.

## Health Verification
```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/api/v1/ready
curl -fsS http://localhost:8081/health
```

## Notes
- Default configuration is for local development/demonstration. Harden secrets, TLS, network policies, and access controls before any non-local exposure.
- Do not create cloud resources automatically; IaC examples are provided for explicit, user-controlled use.
