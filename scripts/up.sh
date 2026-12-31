#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[ -f .env ] || { cp .env.example .env; echo "Created .env from template; review secrets before production-like use."; }
if docker compose version >/dev/null 2>&1; then DC="docker compose"; elif command -v docker-compose >/dev/null 2>&1; then DC="docker-compose"; else echo "Docker Compose not installed. Install Docker Compose plugin or docker-compose."; exit 1; fi
echo "[up] Starting OpsPilot AI stack..."
$DC up -d --build
echo "[up] Services: frontend http://localhost:5173 backend http://localhost:8000/docs grafana http://localhost:3000 prometheus http://localhost:9090"
