# Continuous Integration (CI)

> **Last updated:** 2026-12-15

Every pull request and every push to `main` is checked automatically by GitHub Actions.

## Workflows

| Workflow | File                             | Runs when…                        | Checks                                                                         |
| -------- | -------------------------------- | --------------------------------- | ------------------------------------------------------------------------------ |
| Backend  | `.github/workflows/backend.yml`  | `backend/**` changes              | `./mvnw -B verify`: all tests, `ModularityTests`, Testcontainers (Postgres 17) |
| Frontend | `.github/workflows/frontend.yml` | `frontend/**` or `.nvmrc` changes | `npm ci`, format check, lint, typecheck, build                                 |

A PR that only changes `docs/` runs no checks.
A new push to the same branch cancels the older, still-running check.

## Rules

- **Only merge when CI is green.** A red check means: fix it on the branch, push again.
- To see why a check failed: PR → _Checks_ tab → click the failed step to read its log.
- Run the same checks locally before pushing:
  - Backend: `cd backend && ./mvnw verify` (Docker must be running)
  - Frontend: `cd frontend && npm run format:check && npm run lint && npm run typecheck && npm run build`

## Dependency updates (Dependabot)

`.github/dependabot.yml` opens update PRs every Monday (Maven, npm) and monthly (GitHub Actions),
max. 5 per ecosystem, with related libraries grouped (Spring, MUI, React).

- Patch/minor updates with green CI: review the PR briefly and merge.
- Major updates: read the changelog first; treat as normal work (Linear issue).

## PR template

`.github/PULL_REQUEST_TEMPLATE.md` adds a checklist to every PR (CI green, tested, docs
updated, new migration instead of edited one, no secrets).

## Limitations

- On a free personal GitHub account, private repositories cannot **enforce** "CI must pass before
  merging" (branch protection needs GitHub Pro / an organization plan). Until then this is a team rule.
- GitHub Free includes 2,000 Actions minutes per month for private repositories; our runs take a
  few minutes each, which is well within the limit.
