# Kubernetes (Local) Deployment

Baseline manifests for running OpsPilot components on a local cluster (Minikube/Kind).

## Prerequisites
- `kubectl`
- Local cluster: `kind create cluster --name opspilot` or `minikube start`
- Images built/loaded locally (e.g. `kind load docker-image opspilot-backend:latest opspilot-sample-app:latest`)

## Apply
```bash
kubectl apply -f infrastructure/kubernetes/base.yaml
kubectl get pods -n opspilot
kubectl port-forward -n opspilot svc/opspilot-backend 8000:8000
kubectl port-forward -n opspilot svc/opspilot-sample-app 8081:8081
```

## Notes
- Manifests are illustrative/local-first. Configure Secrets/ConfigMaps, persistent storage, ingress, and image registries for your environment.
- For Helm-based deployment, extend `infrastructure/kubernetes/helm/` (chart scaffold placeholder).
- Cloud provisioning is not performed automatically; no cloud resources are created without explicit action.
