# CI/CD Documentation

## Continuous integration
`.github/workflows/ci.yml` runs on pushes to `main`/`master` and on every pull request. Every job must pass.

| Job | Checks |
|---|---|
| python | Ruff (including security rules), pytest, pip-audit, for backend and ai-engine |
| migrations | Migrates an empty PostgreSQL, checks models match, downgrades and upgrades again |
| frontend | ESLint, Vitest, type check and build, npm audit |
| security | Gitleaks on the full history, Trivy on Dockerfiles and Kubernetes manifests |
| images | Builds each image; fails on high or critical vulnerabilities that have a fix |
| e2e | Starts the stack, breaks the sample app, and checks the incident opens and resolves |

`.gitlab-ci.yml` runs the core checks for a GitLab mirror; it has no migration, end-to-end or image-scan job.

Third-party actions are pinned to commits, because a tag can be moved to different code.

## Dependencies
Edit `requirements.in`, then run `./scripts/lock.sh --upgrade` (needs `pip install pip-tools`) to refresh the pinned `requirements.txt` files.

## Continuous delivery
Not implemented yet. `.github/workflows/cd.yml` is a manual template that builds images and starts the sample app on the temporary CI runner. The next step is to push images tagged by commit to a registry, deploy them with Helm, run a smoke test, and roll back if it fails.

`POST /api/v1/deployments/{id}/rollback` finds the previous successful image for the same application and environment and records a pending deployment of it. Whatever performs the rollout reports the result to `/status`.
