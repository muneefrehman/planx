# PlanX

Web-based calendar and planning platform for education organisations (EU, GDPR-compliant).

## Repository structure

| Folder      | Contents                                     |
| ----------- | -------------------------------------------- |
| `backend/`  | Spring Boot API (Java 25, Maven, PostgreSQL) |
| `frontend/` | React + TypeScript web app (Vite, MUI)       |
| `infra/`    | Deployment & cloud configuration             |
| `docs/`     | Architecture docs and decision records (ADR) |
| `scripts/`  | Helper scripts for local development         |

## Getting started

_Coming soon: local setup instructions._

## Workflow

- `main` is always deployable; never push to it directly.
- Branch per Linear issue: `feature/ARE-42-short-description`, `fix/ARE-57-...`
- Open a pull request → review → squash merge.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org): `feat(calendar): ...`, `fix(auth): ...`
