# Database Schema (Initial Design)

Implemented via SQLAlchemy models and Alembic migrations in `backend/` (Phase 2).

## Core Entities
- **users**: id, email, username, password_hash, role, is_active, created_at, last_login_at
- **oauth_identities**: id, user_id, provider, subject (the provider's permanent account ID), created_at
- **user_activity_logs**: id, user_id, action, resource_type, resource_id, metadata, ip, created_at
- **applications**: id, name, repo_url, description, owner_id, created_at
- **environments**: id, application_id, name (dev/test/prod-local), config, created_at
- **pipelines**: id, application_id, provider (github/gitlab), config_ref, created_at
- **pipeline_runs**: id, pipeline_id, trigger, status, commit_sha, branch, started_at, finished_at
- **pipeline_stages**: id, run_id, name, status, logs_ref, started_at, finished_at
- **deployments**: id, application_id, environment_id, run_id, image_tag, status, strategy, started_at, finished_at
- **deployment_history / rollbacks**: id, deployment_id, from_version, to_version, reason, actor_id, created_at
- **incidents**: id, application_id, severity, status, title, description, source, detected_at, resolved_at
- **incident_events**: id, incident_id, type, payload, created_at
- **security_scans**: id, application_id, tool, target, status, started_at, finished_at, report_path
- **vulnerabilities**: id, scan_id, severity, cve, package, version, fixed_version, description, remediation
- **health_checks**: id, application_id, type, endpoint, status, last_checked_at, details
- **alerts**: id, source (alertmanager/prometheus), fingerprint, status, labels, annotations, starts_at, ends_at

## Notes
- Timestamps stored in UTC. Sensitive fields never logged. Indexes on foreign keys, status, timestamps for dashboard queries.
- Demo/seed data will be explicitly labeled in UI and records where applicable.
