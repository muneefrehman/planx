# 0001 – Build PlanX as a web app instead of a desktop app

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

PlanX was initially planned as an Electron desktop app (JavaFX considered and dropped).

## Decision

PlanX will be a browser-based web app: React + TypeScript frontend, Spring Boot backend, in one monorepo.

## Consequences

- No installers, code signing or auto-updates; deploying a new version updates all users.
- Auth uses a refresh token in an httpOnly cookie + short-lived access token in memory.
- Backend must handle CORS/CSRF; frontend is hosted separately (e.g. S3 + CloudFront, EU region).
- Existing React + MUI components are reused; the Electron wrapper is removed.
