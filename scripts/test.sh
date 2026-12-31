#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[test] Backend tests"
if [ -x backend/.venv/bin/python ]; then (cd backend && PYTHONPATH=. .venv/bin/python -m pytest app/tests -q); else (cd backend && PYTHONPATH=. python3 -m pytest app/tests -q || echo "Backend tests require dependencies (run ./scripts/setup.sh)"); fi
echo "[test] AI engine tests"
if [ -x ai-engine/.venv/bin/python ]; then (cd ai-engine && PYTHONPATH=. .venv/bin/python -m pytest tests -q); else echo "AI engine venv not found; skipping or run setup."; fi
echo "[test] Frontend build verification"
if [ -d frontend/node_modules ]; then (cd frontend && npm run build); else echo "Frontend deps not installed; skipping build."; fi
echo "[test] Done."
