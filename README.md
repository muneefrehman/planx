# PlanX

Web-based calendar and planning platform for education organisations (EU, GDPR-compliant).

## Repository structure

| Folder      | Contents                                     |
| ----------- | -------------------------------------------- |
| `backend/`  | Spring Boot API (Java 21, Maven, PostgreSQL) |
| `frontend/` | React + TypeScript web app (Vite, MUI)       |
| `infra/`    | Deployment & cloud configuration             |
| `docs/`     | Architecture docs and decision records (ADR) |
| `scripts/`  | Helper scripts for local development         |

## Getting started

### Prerequisites

- JDK 21 (Temurin), Docker (Docker Desktop or OrbStack), Node.js LTS

### Backend

```bash
docker compose up -d                  # Postgres + Mailpit
cd backend && ./mvnw spring-boot:run  # http://localhost:8080
```

- To use Supabase instead of local Postgres: copy `backend/.env.example` to `backend/.env` and fill in the values.
- Emails sent locally: http://localhost:8025
- Run all tests (Docker must be running): `./mvnw verify`

### Frontend

```bash
cd frontend
cp .env.example .env    # first time only
npm install             # first time / after dependency changes
npm run dev             # http://localhost:5173
```

Checks: `npm run lint`, `npm run typecheck`, `npm run format:check`, `npm run build`

## Workflow

- `main` is always deployable; never push to it directly.
- Branch per Linear issue: `feature/ARE-42-short-description`, `fix/ARE-57-...`
- Open a pull request → review → squash merge.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org): `feat(calendar): ...`, `fix(auth): ...`
- Every PR is checked automatically (backend tests, frontend lint/typecheck/build): see [docs/ci.md](docs/ci.md).
- Database design and conventions: [docs/database.md](docs/database.md)

## ADRs

- [0001 - Build PlanX as a web app instead of a desktop app](docs/adr/0001-web-app-instead-of-desktop.md)
- [0002 - Session-based authentication inside the application](docs/adr/0002-session-based-authentication.md)
