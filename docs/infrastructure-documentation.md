# Infrastructure Documentation

## Local-First Design
OpsPilot AI defaults to local execution with Docker Compose and open-source tooling. No cloud resources are created automatically.

## Docker Compose
- Primary orchestration: `docker-compose.yml`
- Services: postgres, redis, backend, frontend, ai-engine, sample-app, prometheus, alertmanager, grafana, loki, alloy, blackbox, node-exporter, cAdvisor
- Features: healthchecks, persistent volumes, service dependencies, env-based configuration

## Kubernetes (Optional, Local)
- Manifests: `infrastructure/kubernetes/base.yaml` (namespace, deployments, services)
- Guide: `infrastructure/kubernetes/README.md`
- Targets: Minikube/Kind for local demonstration. Helm chart scaffolding under `infrastructure/kubernetes/helm/`.

## Terraform (Local Example)
- `infrastructure/terraform/main.tf`: Docker provider example to run sample app container locally (no cloud).
- See `infrastructure/terraform/README.md` for init/apply/destroy steps.

## Ansible (Local Example)
- `infrastructure/ansible/playbook.yml`: localhost prerequisite checks; non-destructive by default.
- See `infrastructure/ansible/README.md`.

## Networking & Security Defaults
- Containers run as non-root users where applicable.
- Secrets provided via environment variables (`.env` excluded from git).
- Exposed ports limited to documented local services.

## Production-Like Considerations (future/hardening)
- TLS termination, secret managers, network policies, resource quotas, backup/restore, and hardened base images.
- Any cloud deployment must be explicitly configured, authorized, and tested before being claimed.
