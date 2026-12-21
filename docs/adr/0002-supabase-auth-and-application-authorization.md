# ADR 0002: Supabase Auth and application authorization

- Status: Accepted as the intended direction; implementation pending
- Date: 2026-12-21

## Context
PlanX is multi-tenant. Authentication credentials should be managed by the identity provider, while PlanX remains responsible for company membership, roles, permissions, and access to business data.

## Decision
- Supabase Auth authenticates users and manages passwords, email confirmation, and password reset.
- The frontend obtains the provider-issued access token and sends it as a Bearer token to the PlanX API.
- Spring Security validates the JWT signature, issuer, expiry, and expected audience using the project's Supabase configuration.
- The backend resolves the token subject to `users.auth_subject`, then loads active organization memberships and platform-admin status.
- Company roles are stored in PlanX memberships; platform administrators are represented separately in `platform_admins`.
- Frontend route guards are for user experience only. All authorization is enforced by the backend.

## Consequences
- PlanX does not store password hashes or issue its own login/refresh tokens.
- The backend needs Spring Security OAuth2 Resource Server support and environment-specific issuer configuration before protected API endpoints are enabled.
- A missing/invalid token must never grant access.
- Tenant isolation and RLS remain separate work items and must be tested before real customer data is used.
