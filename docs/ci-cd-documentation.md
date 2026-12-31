# CI/CD Documentation

## Continuous integration
`.github/workflows/ci.yml` runs on pushes to `main`/`master` and on every pull request. Every job must pass.

| Job | Checks |
|---|---|
| python | Ruff (including security rules), pytest, pip-audit, for backend and ai-engine |
| migrations | Migrates an empty PostgreSQL, checks models match, downgrades and upgrades again |
| frontend | ESLint, Vitest, type check and build, npm audit |
| security | Gitleaks on the full history, Trivy on Dockerfiles and the Helm chart |
| images | Builds each image; fails on high or critical vulnerabilities that have a fix |
| e2e | Starts the stack, breaks the sample app, and checks the incident opens and resolves |
| deploy-test | Deploys to a temporary cluster, ships two bad releases, and checks both are rolled back without downtime |

`.gitlab-ci.yml` runs the core checks for a GitLab mirror; it has no migration, end-to-end or image-scan job.

Third-party actions are pinned to commits, because a tag can be moved to different code.

## Dependencies
Edit `requirements.in`, then run `./scripts/lock.sh --upgrade` (needs `pip install pip-tools`) to refresh the pinned `requirements.txt` files.

## Continuous delivery
`.github/workflows/cd.yml` starts after CI passes on the main branch. It publishes images to GitHub Container Registry tagged with the commit, then runs `scripts/deploy.sh`: Helm upgrade, smoke test, and automatic rollback on failure. The deploy job is off until you connect a cluster; see `docs/deployment-guide.md`.

If `OPSPILOT_URL` is set, `scripts/record_deployment.py` records each deployment, failure and rollback in the platform.
