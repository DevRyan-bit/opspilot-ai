# Monitoring Guide

## Stack Components
- **Prometheus** (`monitoring/prometheus/prometheus.yml`): scrapes backend (`/metrics`), ai-engine (`/metrics` if exposed), node-exporter, cAdvisor, sample-app.
- **Grafana** (`monitoring/grafana/`): provisioned Prometheus and Loki datasources; dashboard provisioning from `monitoring/grafana/dashboards/`.
- **Loki** (`monitoring/loki/loki-config.yml`) + **Promtail** (`monitoring/promtail/promtail-config.yml`): log aggregation from Docker container logs and system logs.
- **Alertmanager** (`monitoring/alertmanager/alertmanager.yml`): receives alerts from Prometheus rules (`monitoring/prometheus/alerts.yml`).

## Access (local Docker Compose)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (default admin/admin per compose env; change for non-local use)
- Alertmanager: http://localhost:9093
- Loki API: http://localhost:3100

## Metrics Collected
- Target availability (`up`) and basic alerting.
- Node/system metrics via Node Exporter.
- Container metrics via cAdvisor.
- Application metrics via Prometheus client endpoints (backend `/metrics`, sample-app `/metrics`).
- HTTP request/latency/error instrumentation can be extended in backend middleware (scaffolded endpoint available).

## Dashboards
- Provisioned dashboard JSON: `monitoring/grafana/dashboards/opspilot-overview.json` (overview panels for availability and service health; extend with PromQL for CPU/memory/latency as data flows).

## Alerts
- `InstanceDown`: fires when a scrape target is down for >2m.
- `HighContainerMemory`: demo threshold alert for sustained container memory usage.
- Tune thresholds and receivers in `alerts.yml` and `alertmanager.yml` for your environment.

## Frontend Integration
- Monitoring page displays backend-recorded operational summaries and integration status via `/api/v1/monitoring/summary` and `/api/v1/monitoring/health`.
- When the Compose observability stack is running, use Grafana for real-time infrastructure visualizations and Loki for log search.

## Verification
```bash
docker compose up -d prometheus grafana loki promtail alertmanager node-exporter cadvisor backend sample-app
curl http://localhost:9090/-/healthy
curl http://localhost:3000/api/health
```
Confirm targets in Prometheus UI (`Status > Targets`) and dashboards in Grafana (`OpsPilot` folder).
