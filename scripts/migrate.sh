#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[migrate] Running database migrations..."
if docker compose ps --status running --services 2>/dev/null | grep -qx postgres; then
  docker compose run --rm migrate
else
  (cd backend && .venv/bin/python -m app.db.migrate)
fi
echo "[migrate] Done."
