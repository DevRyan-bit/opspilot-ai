# Scope and Limitations

## In Scope
- Local-first deployment and demonstration via Docker Compose; optional local Kubernetes (Minikube/Kind).
- Core modules: dashboard, CI/CD tracking/examples, monitoring/observability, DevSecOps scanning, incident management, AI assistant (Ollama + rule-based fallback), auth/RBAC.
- Sample application and reproducible demo workflow including induced failure and recovery.
- Documentation, tests, and verifiable configurations.

## Out of Scope (v1)
- Production-grade multi-cluster/multi-tenant SaaS operations.
- Automatic provisioning of paid cloud resources without explicit user action.
- Mandatory dependency on paid AI APIs (OpenAI/Claude/Gemini).
- Full enterprise IAM/SSO integrations.

## Limitations
- AI recommendations are advisory; confidence and evidence are shown but outputs may be imperfect.
- Some integrations require local services/models to be available; features degrade to documented fallbacks or clearly labeled disconnected states.
- Terraform/Ansible/cloud examples are illustrative and local-runnable by default; cloud execution is opt-in and not claimed unless tested.
- Security scan coverage depends on configured tools and target artifacts; results are not a guarantee of security.
