#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "[setup] OpsPilot AI setup"
if [ ! -f .env ]; then
  cp .env.example .env
  echo "[setup] Created .env from .env.example (review and change secrets)."
else
  echo "[setup] .env already exists; leaving unchanged."
fi

if command -v python3 >/dev/null 2>&1; then
  echo "[setup] Installing backend dependencies..."
  python3 -m venv backend/.venv 2>/dev/null || true
  backend/.venv/bin/pip install --upgrade pip >/dev/null 2>&1 || true
  backend/.venv/bin/pip install -r backend/requirements.txt -r backend/requirements-dev.txt
  echo "[setup] Installing AI engine dependencies..."
  python3 -m venv ai-engine/.venv 2>/dev/null || true
  ai-engine/.venv/bin/pip install --upgrade pip >/dev/null 2>&1 || true
  ai-engine/.venv/bin/pip install -r ai-engine/requirements.txt
else
  echo "[setup] python3 not found; skipping Python dependency install."
fi

if command -v npm >/dev/null 2>&1; then
  echo "[setup] Installing frontend dependencies..."
  (cd frontend && npm install)
else
  echo "[setup] npm not found; skipping frontend dependency install."
fi

echo "[setup] Done. Run ./scripts/validate.sh to check prerequisites."
