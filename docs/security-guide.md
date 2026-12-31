# Security Scanning

OpsPilot AI integrates DevSecOps scanning in CI and supports local scans.

## Tools
- **Trivy**: Container image and filesystem vulnerability scanning.
- **Gitleaks**: Secret detection in source/history.
- **Bandit**: Python static security analysis.
- **Dependency audit**: `npm audit` (frontend) and Python dependency review; CI can extend with pip-audit/Safety where configured.

## CI Integration
- `.github/workflows/ci.yml` runs Gitleaks and Trivy filesystem scans (non-blocking in scaffold, to be tightened as baselines are established).
- `.gitlab-ci.yml` includes a security stage template for scan integration.
- Scan results can be ingested into the platform via `POST /api/v1/security/scans/ingest` with summarized counts/findings for dashboard visibility.

## Local Scans
```bash
./scripts/security-scan.sh
# or
make security
```
Reports are written to `security/reports/` (gitignored). Review reports before sharing; do not expose secrets.

## Secure Defaults
- Non-root users in application containers.
- Secrets via environment variables (`.env` not committed).
- No secrets logged by application services.
- RBAC-protected APIs; no unauthenticated arbitrary command execution.
- AI recommendations advisory-only; sensitive operational actions require explicit authorization.

## Remediation Workflow
1. Triage findings by severity (critical/high first).
2. Rotate any exposed secrets immediately (Gitleaks findings).
3. Patch/upgrade vulnerable dependencies and base images.
4. Re-run scans and tests before deployment.
5. Track scan history in Security Center.
