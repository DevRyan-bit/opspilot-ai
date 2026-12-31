#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ok=0; warn=0
check(){ if command -v "$1" >/dev/null 2>&1; then echo "[OK] $2: $(command -v "$1")"; ok=$((ok+1)); else echo "[MISSING] $2 ($1) - $3"; warn=$((warn+1)); fi; }
echo "OpsPilot AI environment validation"
check python3 "Python 3" "required for backend/ai-engine/scripts"
check node "Node.js" "required for frontend"
check npm "npm" "required for frontend"
check docker "Docker" "required for containerized stack"
if docker compose version >/dev/null 2>&1; then echo "[OK] Docker Compose plugin"; ok=$((ok+1));
elif command -v docker-compose >/dev/null 2>&1; then echo "[OK] docker-compose"; ok=$((ok+1));
else echo "[MISSING] Docker Compose - required for 'make up' local stack"; warn=$((warn+1)); fi
check git "git" "recommended for CI/CD workflows"
if command -v ollama >/dev/null 2>&1; then echo "[OK] Ollama (local AI)"; ok=$((ok+1)); else echo "[OPTIONAL] Ollama not found - AI engine will use deterministic fallback"; fi
check trivy "Trivy" "optional local security scanning"
check gitleaks "Gitleaks" "optional local secret scanning"
echo "---"
echo "Required files:"
for f in .env.example docker-compose.yml backend/requirements.txt frontend/package.json; do
  [ -f "$f" ] && echo "[OK] $f" || echo "[MISSING] $f"
done
[ -f .env ] || echo "[INFO] .env not found; run ./scripts/setup.sh or cp .env.example .env"
echo "---"
echo "Summary: $ok checks passed, $warn missing/recommended items."
exit 0
