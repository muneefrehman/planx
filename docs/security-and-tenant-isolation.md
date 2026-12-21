# Security and Tenant Isolation

> Status: design requirements; not yet implemented or certified.

## Required request flow
1. Validate the Supabase-issued JWT (signature, issuer, expiry and audience).
2. Resolve `sub` to `users.auth_subject`.
3. Resolve the active organization membership or platform-admin grant.
4. Verify that the requested resource belongs to that organization.
5. Verify the action against the caller's role/permissions.
6. Execute the operation with tenant context applied.

## Non-negotiable rules
- Never trust an organization ID merely because the browser sent it.
- Never rely on frontend route guards for authorization.
- Never expose Supabase service-role credentials to the browser.
- Keep private documents private; use short-lived authorized access or backend streaming.
- Log security-relevant changes without logging document contents, tokens or passwords.
- Test cross-tenant read, write, update, delete, export and search attempts.

## RLS implementation gate
RLS policies are not included yet because the runtime connection/role strategy must first be agreed. A normal table-owner connection can bypass RLS; Supabase service-role credentials bypass RLS by design. Decide whether the backend will use a restricted database role and transaction-local tenant context, then implement policies and integration tests.

## Release gate
Do not load real participant or coaching data until JWT validation, server-side authorization, tenant isolation, RLS strategy, private storage permissions, backups and data-retention controls have been implemented and tested.
