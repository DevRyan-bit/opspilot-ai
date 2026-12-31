#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[test] Backend"
(cd backend && PYTHONPATH=. .venv/bin/python -m pytest app/tests -q)
echo "[test] AI engine"
(cd ai-engine && PYTHONPATH=. .venv/bin/python -m pytest tests -q)
echo "[test] Frontend"
(cd frontend && npm test && npm run build)
echo "[test] Done."
