#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[clean] Removing local caches/build artifacts (no user data volumes deleted)..."
find . -type d -name "__pycache__" -prune -exec rm -rf {} + 2>/dev/null || true
find . -type d -name ".pytest_cache" -prune -exec rm -rf {} + 2>/dev/null || true
find . -type d -name ".ruff_cache" -prune -exec rm -rf {} + 2>/dev/null || true
find . -type d -name "*.egg-info" -prune -exec rm -rf {} + 2>/dev/null || true
rm -rf frontend/dist frontend/.vite ai-engine/.pytest_cache backend/.pytest_cache 2>/dev/null || true
echo "[clean] Done. Docker volumes and .env were not removed."
