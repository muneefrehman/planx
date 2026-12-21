# PlanX

PlanX is a browser-first, multi-tenant SaaS platform for coaching organizations.

## Repository

- `frontend/` - React + TypeScript + Vite + Material UI application.
- `backend/` - Java + Spring Boot modular monolith.
- `docs/` - architecture, product decisions, feature specifications and references.
- `infra/` - infrastructure configuration.

## Calendar decision

PlanX has its own calendar, appointment database and scheduling engine. The interface borrows familiar calendar interaction patterns, but there is no Google Calendar connection, OAuth flow, API dependency or synchronization.

The current calendar UI uses browser `localStorage` so the calendar and appointment generator can be tested without a backend. This is prototype-only storage. Do not enter real participant information. Production data must be stored in PostgreSQL through the Java API with tenant-aware authorization.

The supplied Python scheduling source is preserved in `docs/reference/python-scheduler/`. The current browser generator is a simple preview stub, not a port of that algorithm. See `docs/features/calendar.md` and `docs/features/coaching-appointment-generator.md` before treating scheduling output as valid.

## Run the frontend

Requirements: use the Node version specified in `.nvmrc` (or a compatible Node release satisfying the package engine requirements).

```bash
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite.

## Important

- Keep `.env` files and credentials out of Git.
- Use fictional data during prototype testing.
- Do not connect this project to the existing Supabase database until its schema has been reconciled with Flyway migrations.
