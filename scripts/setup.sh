#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "[setup] OpsPilot AI setup"
./scripts/ensure-env.sh

if command -v python3 >/dev/null 2>&1; then
  echo "[setup] Installing backend dependencies..."
  python3 -m venv --clear backend/.venv
  backend/.venv/bin/python -m pip install -r backend/requirements.txt -r backend/requirements-dev.txt
  echo "[setup] Installing AI engine dependencies..."
  python3 -m venv --clear ai-engine/.venv
  ai-engine/.venv/bin/python -m pip install -r ai-engine/requirements.txt -r ai-engine/requirements-dev.txt
else
  echo "[setup] python3 not found; skipping Python dependency install."
fi

if command -v npm >/dev/null 2>&1; then
  echo "[setup] Installing frontend dependencies..."
  (cd frontend && npm ci)
else
  echo "[setup] npm not found; skipping frontend dependency install."
fi

echo "[setup] Done. Run ./scripts/validate.sh to check prerequisites."
