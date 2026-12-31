#!/usr/bin/env bash
# Deploys to a temporary kind cluster, then ships two bad releases and checks each is rolled back with no downtime or data loss.
# Needs kind, kubectl, helm and images tagged $IMAGE_TAG (default "local": docker compose build).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
SOURCE_TAG=${IMAGE_TAG:-local}
CLUSTER=opspilot-e2e
KUBECONFIG=$(mktemp); export KUBECONFIG # never touches your own cluster settings
work=$(mktemp -d)
export OPSPILOT_URL=http://127.0.0.1:18080 OPSPILOT_USERNAME=deployer OPSPILOT_PASSWORD=e2e-Password-1
API=$OPSPILOT_URL/api/v1
SERVICES="backend frontend ai-engine sample-app"

cleanup() {
  local code=$?
  [ -z "${watcher:-}" ] || kill "$watcher" 2>/dev/null || true
  if [ "$code" -ne 0 ]; then
    kubectl get pods,events -n opspilot 2>/dev/null | tail -40
    kubectl logs -n opspilot deploy/opspilot-backend --all-containers --tail 30 2>/dev/null || true
  fi
  [ -n "${KEEP:-}" ] || kind delete cluster --name "$CLUSTER" >/dev/null 2>&1
  for s in $SERVICES; do docker rmi "opspilot-$s:v1" "opspilot-$s:v2" >/dev/null 2>&1 || true; done
  rm -rf "$KUBECONFIG" "$work"
  exit "$code"
}
trap cleanup EXIT
fail() { echo "FAILED: $1" >&2; exit 1; }
live_tag() { kubectl get deploy opspilot-backend -n opspilot -o jsonpath='{.spec.template.spec.containers[0].image}'; }
deploy() { local tag=$1; shift; IMAGE_TAG=$tag ./scripts/deploy.sh --set frontend.service.type=NodePort --set frontend.service.nodePort=30080 "$@"; }

kind create cluster --name "$CLUSTER" --config tests/e2e/kind.yaml --wait 90s --quiet
images=(postgres:16-alpine redis:8.8-alpine)
for i in "${images[@]}"; do docker image inspect "$i" >/dev/null 2>&1 || docker pull -q "$i"; done
for s in $SERVICES; do for t in v1 v2; do docker tag "opspilot-$s:$SOURCE_TAG" "opspilot-$s:$t"; images+=("opspilot-$s:$t"); done; done
# Not "kind load docker-image": with Docker 29 it fails on images whose other platforms were not downloaded.
docker save --platform "linux/$(docker version --format '{{.Server.Arch}}')" -o "$work/images.tar" "${images[@]}"
kind load image-archive --name "$CLUSTER" "$work/images.tar"
rm "$work/images.tar"
echo "ok: cluster ready"

echo "--- release v1"
OPSPILOT_URL= deploy v1
code=$(curl -sS -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' \
  -d '{"email":"stranger@example.com","username":"stranger","password":"stranger-1"}' "$API/auth/register")
[ "$code" = 403 ] || fail "a stranger could register on a new production install (status $code)"
kubectl exec -n opspilot deploy/opspilot-backend -- \
  env SEED_ADMIN_USERNAME="$OPSPILOT_USERNAME" SEED_ADMIN_PASSWORD="$OPSPILOT_PASSWORD" python -m app.db.seed >/dev/null
echo "ok: strangers cannot register; admin created"
deploy v1 >/dev/null # again, now recorded in OpsPilot
echo "ok: v1 live and recorded"

(while sleep 0.5; do curl -fsS -m 5 -o /dev/null "$API/ready" 2>/dev/null && echo ok || echo down; done > "$work/uptime") & watcher=$!

echo "--- bad release: unhealthy service"
if TIMEOUT=40s deploy v2 --set sampleApp.failMode=true; then fail "an unhealthy release was accepted"; fi
[ "$(live_tag)" = opspilot-backend:v1 ] || fail "expected v1 after rollback, found $(live_tag)"
echo "ok: rolled back to v1"

echo "--- bad release: image does not exist"
if TIMEOUT=30s deploy missing >/dev/null; then fail "a missing image was accepted"; fi
[ "$(live_tag)" = opspilot-backend:v1 ] || fail "expected v1 after rollback, found $(live_tag)"
echo "ok: rolled back to v1"

kill "$watcher"; watcher=
down=$(grep -c down "$work/uptime" || true)
echo "API checks during both bad releases: $(wc -l < "$work/uptime"), failed: $down"
[ "$down" -eq 0 ] || fail "the API was unavailable during a bad release"

python3 - <<'PY'
import os, sys
sys.path.insert(0, "scripts")
from record_deployment import call
token = call("POST", "/auth/login", {"username": os.environ["OPSPILOT_USERNAME"], "password": os.environ["OPSPILOT_PASSWORD"]})["access_token"]
history = [(d["image_tag"], d["status"]) for d in reversed(call("GET", "/deployments", token=token))]
expected = [("v1", "success"), ("v2", "rolled_back"), ("v1", "success"), ("missing", "rolled_back"), ("v1", "success")]
print("history:", history)
assert history == expected, f"expected {expected}"
PY
echo "ok: account and history kept, every outcome recorded"

pg() { kubectl exec -n opspilot opspilot-postgres-0 -c backup -- sh -c "$1"; }
pg 'rm -f /backups/*.dump' # the first one may predate the data above
for _ in $(seq 45); do pg 'ls /backups/*.dump' >/dev/null 2>&1 && break; sleep 2; done
restored=$(pg 'createdb restored && pg_restore -d restored /backups/*.dump && psql -d restored -tAc "select (select count(*) from users), (select count(*) from deployments)"')
[ "$restored" = "1|5" ] || fail "restored backup has '$restored', expected 1 user and 5 deployments"
echo "ok: backup taken and restored"
echo "PASS"
