# Monitoring Guide

## From failure to incident
1. Prometheus calls each service's health endpoint through Blackbox Exporter every 10 seconds.
2. After 30 seconds of failures, `ServiceUnhealthy` fires and Alertmanager calls `POST /api/v1/alerts/webhook`, authenticated with `ALERT_WEBHOOK_TOKEN`.
3. The backend opens one incident per alert, attaches the service's last 10 minutes of logs from Loki, and adds an AI diagnosis.
4. When the service recovers, Alertmanager reports it and the incident is resolved.

Try it:
```bash
FAIL_MODE=true docker compose up -d --no-deps sample-app    # incident within about a minute
FAIL_MODE=false docker compose up -d --no-deps sample-app   # resolves itself
```

## Components
| Component | Role | Address |
|---|---|---|
| Prometheus | Metrics and alert rules (`monitoring/prometheus/`) | http://localhost:9090 |
| Alertmanager | Sends alerts to the backend | http://localhost:9093 |
| Grafana | Dashboards; password is `GRAFANA_ADMIN_PASSWORD` in `.env` | http://localhost:3000 |
| Loki | Log storage, kept for 7 days | http://localhost:3100 |
| Alloy | Sends this project's container logs to Loki, labelled `service` | - |
| Blackbox, Node Exporter, cAdvisor | Health probes, host metrics, container metrics | - |

## Alerts
| Alert | Fires when |
|---|---|
| `InstanceDown` | Prometheus cannot reach a service for 1 minute |
| `ServiceUnhealthy` | A health endpoint fails for 30 seconds |
| `HighErrorRate` | More than 5% of requests fail over 5 minutes |
| `DiskAlmostFull` | Less than 5% of the host disk is free |

## Troubleshooting
- **No logs in incidents:** Loki stops accepting logs when the disk is over 97% full. Check `docker compose logs loki`.
- **Is everything connected?** The Monitoring page and `/api/v1/monitoring/health` show the live state of Prometheus, Loki and Alertmanager.
