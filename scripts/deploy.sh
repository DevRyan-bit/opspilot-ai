#!/usr/bin/env bash
# Deploy an image tag with Helm and smoke test it. If either fails, return to the last good release and exit 1.
#
#   IMAGE_TAG=<sha> [IMAGE_REGISTRY=ghcr.io/you] [NAMESPACE=opspilot] [ENVIRONMENT=staging] ./scripts/deploy.sh [helm options]
#
# To also record the result in OpsPilot, set OPSPILOT_URL, OPSPILOT_USERNAME and OPSPILOT_PASSWORD.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
: "${IMAGE_TAG:?set IMAGE_TAG to the image tag to deploy}"
RELEASE=${RELEASE:-opspilot}
NAMESPACE=${NAMESPACE:-opspilot}
TIMEOUT=${TIMEOUT:-5m}
CHART=infrastructure/helm/opspilot

record() { # A recording problem must never change the outcome of a deployment.
  [ -n "${OPSPILOT_URL:-}" ] || return 0
  python3 scripts/record_deployment.py "$@" || echo "[deploy] warning: could not record '$1' in OpsPilot" >&2
}
last_good() {
  helm history "$RELEASE" -n "$NAMESPACE" -o json 2>/dev/null |
    python3 -c 'import json,sys; print(max((r["revision"] for r in json.load(sys.stdin) if r["status"] == "deployed"), default=""))' 2>/dev/null || true
}

previous=$(last_good)
deployment=$(record start "$IMAGE_TAG" "${ENVIRONMENT:-staging}")

echo "[deploy] $RELEASE -> $IMAGE_TAG (current good revision: ${previous:-none})"
if helm upgrade --install "$RELEASE" "$CHART" -n "$NAMESPACE" --create-namespace --wait --timeout "$TIMEOUT" \
     --set-string image.tag="$IMAGE_TAG" --set-string image.registry="${IMAGE_REGISTRY:-}" "$@" >/dev/null &&
   helm test "$RELEASE" -n "$NAMESPACE" --timeout 2m --logs; then
  [ -z "$deployment" ] || record success "$deployment"
  echo "[deploy] $IMAGE_TAG is live."
  exit 0
fi

echo "[deploy] $IMAGE_TAG FAILED. Pods that are not ready:" >&2
kubectl get pods -n "$NAMESPACE" --no-headers | awk '{ split($2, r, "/"); if ($3 != "Completed" && r[1] != r[2]) print "  " $0 }' >&2 || true
[ -z "$deployment" ] || record failed "$deployment"
if [ -z "$previous" ]; then
  echo "[deploy] There is no earlier good release to return to." >&2
  exit 1
fi
echo "[deploy] Rolling back to revision $previous" >&2
helm rollback "$RELEASE" "$previous" -n "$NAMESPACE" --wait --timeout "$TIMEOUT" >/dev/null
helm test "$RELEASE" -n "$NAMESPACE" --timeout 2m --logs
[ -z "$deployment" ] || record rollback "$deployment"
echo "[deploy] Rolled back; the previous release is serving again." >&2
exit 1
