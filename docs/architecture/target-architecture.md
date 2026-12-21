# PlanX Target Architecture

## Product architecture
PlanX is a browser-first, multi-tenant SaaS delivered as a modular monolith. The React application communicates with the Spring Boot API over HTTPS. The API owns business rules, authorization, tenant scoping, persistence and access to private file storage.

```text
Browser (React + TypeScript)
        | HTTPS / Bearer JWT
        v
Spring Boot API (modular monolith)
        |-- Authentication adapter (validate Supabase JWT)
        |-- Platform / organization / user modules
        |-- Participant / calendar / coaching modules
        |-- Documentation & template module
        |-- Authorization + tenant context
        |
        +---- PostgreSQL (Supabase hosted initially)
        +---- Private object storage (planned)
        +---- Email provider (planned)
```

## Module boundaries
- `platform`: platform administration and platform-level operators.
- `organization`: tenant lifecycle, company profile and settings.
- `user`: application user profile and company memberships.
- `participant`: participant records, independent of login accounts by default.
- `calendar`: appointments, availability and rooms.
- `coaching`: sessions, attendance, assignments and coaching records.
- `documentation`: template catalogue, versions, editor integration, generation and document records.
- `subscription`: plans and organization subscriptions.
- `notification`: in-app and email notifications.
- `shared`: narrowly scoped cross-cutting infrastructure only.

Keep this as a modular monolith. Do not create microservices unless measurable operational or scaling needs justify them.

## Security boundary
The frontend is untrusted. Every API endpoint must authenticate the caller, resolve active membership, verify the requested organization and authorize the requested action. Tenant IDs supplied by the browser must never be trusted by themselves.

RLS is defense in depth, not a substitute for backend authorization. The database connection strategy must be designed so that the application role and transaction-scoped tenant context work correctly with connection pooling. Do not assume a Supabase service-role key enforces RLS; service-role credentials bypass it and must never be sent to the browser.

## File handling
Document files live in private object storage. PostgreSQL stores metadata, ownership, tenant, storage key, content type, size, checksum, version and audit fields. The backend authorizes every upload, preview and download.
