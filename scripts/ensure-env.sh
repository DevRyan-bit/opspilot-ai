#!/usr/bin/env bash
# Create .env with random secrets, or add settings that an older .env is missing. Never changes existing values.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
random() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }

if [ ! -f .env ]; then
  cp .env.example .env
  chmod 600 .env 2>/dev/null || true
  db_password="$(random)"
  sed -i \
    -e "s|^SECRET_KEY=.*|SECRET_KEY=$(random)|" \
    -e "s|^ALERT_WEBHOOK_TOKEN=.*|ALERT_WEBHOOK_TOKEN=$(random)|" \
    -e "s|^GRAFANA_ADMIN_PASSWORD=.*|GRAFANA_ADMIN_PASSWORD=$(random)|" \
    -e "s|change-me-postgres-password|${db_password}|g" .env
  echo "[env] Created .env with random secrets."
fi
if ! grep -q '^ALERT_WEBHOOK_TOKEN=.' .env; then
  sed -i '/^ALERT_WEBHOOK_TOKEN=/d' .env
  printf '\nALERT_WEBHOOK_TOKEN=%s\n' "$(random)" >> .env
  echo "[env] Added ALERT_WEBHOOK_TOKEN to .env."
fi
if ! grep -q '^OAUTH_' .env; then
  { echo; sed -n '/^# Social login/,/^OAUTH_MICROSOFT_TENANT/p' .env.example; } >> .env
  echo "[env] Added empty social login settings to .env."
fi
if grep -q '^SECRET_KEY=change-me' .env; then
  echo "[env] WARNING: SECRET_KEY in .env is still the example value; anyone could forge logins." >&2
fi
