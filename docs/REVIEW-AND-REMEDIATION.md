# Architecture Review and Remediation Log

Review baseline: `planx-main.zip` supplied on 2026-12-21.

## Changes made in this pass

- Corrected missing commas in the organization, user, membership and subscription SQL migrations.
- Aligned the user profile schema with the agreed Supabase Auth direction: `auth_subject` links the PlanX profile to the Supabase Auth UUID; PlanX no longer models password hashes.
- Separated platform administrators into `platform_admins` rather than mixing a platform-wide flag into company user data.
- Aligned the JPA `User` entity with the updated user migration.
- Corrected the Mailpit SMTP host port mapping to `1025:1025`.
- Added the Spring OAuth2 Resource Server dependency needed for the planned JWT validation implementation.
- Added architecture, security, authentication and documentation-template design notes.
- Added explicit package boundaries for platform, participant, coaching and documentation modules without pretending their features are implemented.
- Rewrote the root README with setup steps, repository map, workflow and database safety warnings.

## Important items not implemented by this pass

These are deliberate implementation gates, not completed features:

1. Supabase JWT decoder/issuer/audience configuration and Spring Security filter-chain behavior.
2. Server-side role and permission checks.
3. Tenant context propagation and cross-tenant authorization tests.
4. PostgreSQL RLS policies and the restricted database connection strategy they depend on.
5. Participant, coaching and documentation business entities, APIs and UI.
6. Private object storage integration and document download authorization.
7. Flyway baseline/reconciliation for the existing Supabase project.

## Verification limitations

- SQL migrations were inspected and the visible syntax omissions were corrected, but a PostgreSQL migration run could not be performed in this environment.
- Docker is not installed in the review environment, so Docker Compose validation and Testcontainers tests could not run.
- Frontend dependency installation timed out. The environment also reported that its Node 22.16.0 runtime is below the React Router package's declared minimum of 22.22.0. The repository `.nvmrc` specifies the project's selected Node version; use that version locally before running the frontend checks.
- Backend Maven verification was not run to completion; therefore this package must not be described as build-verified.

## Database warning

The revised migrations are for a fresh local development database. Do not apply them to the existing Supabase project or any database with existing data. The earlier Supabase schema was created separately and must be reconciled with Flyway using a deliberate baseline/migration plan after taking a backup.
