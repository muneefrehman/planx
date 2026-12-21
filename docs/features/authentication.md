# Authentication

> Status: frontend sign-in flow is currently simulated. Supabase Auth + Spring Security JWT validation is the agreed target, not yet implemented.

## Target flow

1. The user signs in through Supabase Auth.
2. The frontend keeps the short-lived access token in memory and sends it as `Authorization: Bearer <token>` to the PlanX API.
3. Spring Security validates the JWT against the configured Supabase issuer and expected audience.
4. The backend maps the token subject to `users.auth_subject`.
5. The backend loads the user's active memberships and platform-admin grant, then authorizes each operation.

## Responsibilities

- Supabase Auth: passwords, credential verification, email confirmation, password reset and identity lifecycle.
- PlanX database: profile, organization memberships, company roles and platform-admin grants.
- Spring Security: token validation and authentication context.
- PlanX services: authorization and tenant scoping for every business operation.
- React route guards: navigation and user experience only; never a security boundary.

## Implementation requirements

- Configure issuer URI and expected audience through environment variables; never hard-code project secrets.
- Validate signature, issuer, expiration and audience.
- Reject missing, expired, malformed or wrong-issuer tokens.
- Do not store passwords in the PlanX database.
- Do not put a Supabase service-role key in frontend environment variables.
- Add integration tests for valid tokens, invalid tokens, inactive memberships, platform admins and cross-tenant access.
