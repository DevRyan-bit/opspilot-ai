#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[migrate] Running database migrations..."
if [ -x backend/.venv/bin/alembic ]; then
  (cd backend && PYTHONPATH=. .venv/bin/alembic upgrade head)
elif command -v alembic >/dev/null 2>&1; then
  (cd backend && PYTHONPATH=. alembic upgrade head)
else
  echo "Alembic not available. Install backend dependencies (./scripts/setup.sh) or run inside backend container."
  exit 1
fi
echo "[migrate] Done."
