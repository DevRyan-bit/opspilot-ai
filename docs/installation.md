# Installation Guide

## 1. Clone and Prepare
```bash
git clone <repository-url> opspilot-ai
cd opspilot-ai
cp .env.example .env
```
Edit `.env` to set strong values for `SECRET_KEY`, database credentials, and any environment-specific URLs.

## 2. Validate Environment
```bash
./scripts/validate.sh
```
Required for full containerized stack: Docker + Docker Compose. Optional: Ollama (local AI), Trivy/Gitleaks (local scans), kubectl/Minikube/Kind (local K8s).

## 3. Install Dependencies (local dev)
```bash
./scripts/setup.sh
# or
make setup
```
This creates Python venvs for backend/ai-engine and installs frontend npm packages when available.

## 4. Start Platform
### Docker Compose (recommended)
```bash
./scripts/up.sh
# or
make up
```
### Local development processes
```bash
./scripts/dev.sh
# then in separate terminals:
cd backend && PYTHONPATH=. .venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
cd ai-engine && PYTHONPATH=. .venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8100
cd frontend && npm run dev
```

## 5. Initialize Database
```bash
./scripts/migrate.sh   # Alembic migrations (when DB reachable)
make seed              # optional demo/admin seed
```

## 6. Verify
```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/api/v1/ready
curl -fsS http://localhost:5173 >/dev/null && echo frontend-ok
```
Open `http://localhost:5173`, register/login (first user becomes admin in local bootstrap), and explore modules.

## 7. Run Tests
```bash
./scripts/test.sh
# or
make test
```
See `docs/testing-report.md` for verified results and environment notes.
