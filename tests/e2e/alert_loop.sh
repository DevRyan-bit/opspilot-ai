#!/usr/bin/env bash
# Breaks the sample app and checks that an incident opens with real logs and a diagnosis, then resolves on recovery.
# Runs as its own Compose project with its own volumes. Stop the main stack first: both use the same ports.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
export COMPOSE_PROJECT_NAME=opspilot-e2e
API=http://127.0.0.1:5173/api/v1 # through the frontend's proxy, as a browser would

if [ -n "$(docker ps -q --filter label=com.docker.compose.project=opspilot-ai)" ]; then
  echo "Stop the main stack first: ./scripts/down.sh" >&2; exit 1
fi
./scripts/ensure-env.sh

cleanup() {
  local code=$?
  if [ "$code" -ne 0 ]; then
    docker compose ps -a
    docker compose logs --tail 25 backend migrate alertmanager prometheus alloy loki
  fi
  [ -n "${KEEP:-}" ] || docker compose down -v --remove-orphans >/dev/null 2>&1
  exit "$code"
}
trap cleanup EXIT

field() { python3 -c 'import json,sys; print(eval(sys.argv[1], {"d": json.load(sys.stdin)}))' "$1"; }
wait_for() { # description, timeout in seconds, command
  local end=$((SECONDS + $2)) start=$SECONDS
  until eval "$3" >/dev/null 2>&1; do
    [ "$SECONDS" -lt "$end" ] || { echo "FAILED: $1 (waited $2s)" >&2; return 1; }
    sleep 2
  done
  echo "ok: $1 ($((SECONDS - start))s)"
}
get() { curl -fsS -H "Authorization: Bearer $TOKEN" "$API$1"; }
incident() { get /incidents | field "next(i for i in d if i['source']=='alertmanager' and 'sample-app' in i['title'])$1"; }

FAIL_MODE=false docker compose up -d ${BUILD:---build} --quiet-pull
wait_for "API ready through the frontend" 90 "curl -fsS $API/ready"

creds='{"email":"e2e@example.com","username":"e2e","password":"e2e-Password-1"}'
curl -fsS -o /dev/null -H 'Content-Type: application/json' -d "$creds" "$API/auth/register"
TOKEN=$(curl -fsS -H 'Content-Type: application/json' -d "$creds" "$API/auth/login" | field "d['access_token']")
wait_for "all services healthy in Prometheus" 90 \
  "[ \"\$(get /monitoring/summary | field \"d['infrastructure']['status']\")\" = ok ]"
wait_for "Prometheus, Loki and Alertmanager reachable" 60 "[ \"\$(get /monitoring/health | field \"d['status']\")\" = ok ]"

wait_for "Grafana ready" 90 "curl -fsS http://127.0.0.1:3000/api/health"
echo "--- breaking sample-app"
FAIL_MODE=true docker compose up -d --no-deps sample-app
wait_for "incident opened from alert" 120 "incident \"['id']\""
wait_for "incident has the service's own logs" 30 "incident \"['logs']\" | grep 'health check failed'"
wait_for "incident has a diagnosis" 90 "incident \"['ai_summary']\" | grep Recommendations"
incident "['ai_summary']"

echo "--- repairing sample-app"
FAIL_MODE=false docker compose up -d --no-deps sample-app
wait_for "incident resolved automatically" 150 "[ \"\$(incident \"['status']\")\" = resolved ]"
echo "PASS"
