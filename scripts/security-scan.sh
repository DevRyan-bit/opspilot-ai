#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p security/reports
echo "[security] Running local security scans where tools are available..."

if command -v gitleaks >/dev/null 2>&1; then
  echo "[security] Gitleaks..."
  gitleaks detect --source . --no-git -f json -r security/reports/gitleaks.json || echo "[security] Gitleaks found issues or exited non-zero."
else
  echo "[security] gitleaks not installed; skipping."
fi

if command -v trivy >/dev/null 2>&1; then
  echo "[security] Trivy filesystem scan..."
  trivy fs --format json --output security/reports/trivy-fs.json . || echo "[security] Trivy reported findings or error."
else
  echo "[security] trivy not installed; skipping."
fi

if command -v bandit >/dev/null 2>&1; then
  echo "[security] Bandit (backend)..."
  bandit -r backend/app -f json -o security/reports/bandit-backend.json || echo "[security] Bandit reported findings."
else
  echo "[security] bandit not installed; try backend/.venv/bin/bandit if available."
  if [ -x backend/.venv/bin/bandit ]; then backend/.venv/bin/bandit -r backend/app -f json -o security/reports/bandit-backend.json || true; fi
fi

echo "[security] Dependency audit (best effort)..."
if [ -x backend/.venv/bin/pip ]; then backend/.venv/bin/pip list --format=json > security/reports/python-packages.json 2>/dev/null || true; fi
if command -v npm >/dev/null 2>&1 && [ -d frontend/node_modules ]; then (cd frontend && npm audit --json > ../security/reports/npm-audit.json 2>/dev/null || true); fi

echo "[security] Reports written to security/reports/ (review before sharing; may contain sensitive paths)."
