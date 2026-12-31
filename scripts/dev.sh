#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
./scripts/ensure-env.sh
echo "[dev] Starting infrastructure dependencies (postgres, redis, monitoring)..."
if docker compose version >/dev/null 2>&1; then DC="docker compose"; elif command -v docker-compose >/dev/null 2>&1; then DC="docker-compose"; else echo "Docker Compose not available."; exit 1; fi
$DC up -d postgres redis prometheus grafana loki alloy blackbox alertmanager node-exporter cadvisor
echo "[dev] Start backend:  cd backend && DATABASE_URL=\"\$(grep ^DATABASE_URL= ../.env | cut -d= -f2- | sed s/@postgres:/@localhost:/)\" PYTHONPATH=. .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
echo "[dev] Start frontend: cd frontend && npm run dev"
echo "[dev] Start AI engine: cd ai-engine && PYTHONPATH=. .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8100"
