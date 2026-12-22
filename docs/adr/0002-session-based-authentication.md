# 0002 – Session-based authentication inside the application

- **Status:** Accepted
- **Date:** 2026-12-16
- **Deciders:** PlanX development team

## Context

PlanX needs login for Admins, Staff, Coaches and Super Admins.

- Users can belong to several organizations and choose one after login.
- Customers are education organizations in Germany (AZAV, GDPR). User data must stay under our control and in the EU.
- There is one backend (Spring Boot modular monolith) and one web frontend (React). A native mobile app may follow later.
- When an admin disables a user or removes a membership, this must take effect immediately.

## Decision

1. **Everything runs inside our backend.** No external identity provider (Auth0, Okta, Supabase Auth, Firebase, a separate Keycloak). We use established libraries that run in-process (Spring Security, Spring Session) and write no cryptography ourselves.
2. **Server-side sessions** stored in PostgreSQL (Spring Session JDBC) instead of JWTs.
   - The session ID travels in the cookie `PLANX_SESSION` (`HttpOnly`, `Secure`, `SameSite=Lax`).
   - The session ID is renewed on login and on organization change (prevents session fixation).
   - Idle timeout 60 minutes, absolute lifetime 12 hours.
3. **CSRF protection** with Spring Security's cookie-based token (`XSRF-TOKEN` cookie, `X-XSRF-TOKEN` header, sent automatically by axios).
4. **Password hashing with Argon2id** (Spring Security `Argon2PasswordEncoder`, BouncyCastle). Hashes with outdated parameters are upgraded on the next successful login.
5. **Brute-force protection:** account locked for 15 minutes after 5 failed logins, plus a request rate limit. Login errors are always generic and don't reveal whether an email exists.
6. **Organization context in the session:** the selected organization and role are stored in the session, never taken from the request.
7. **Invitation only:** no self-registration. Admins invite users; invitation and password-reset links use random single-use tokens of which only the hash is stored.
8. **API contract:** controllers only accept and return DTOs (Java records, Bean Validation), mapped with MapStruct. Errors use `ProblemDetail` (RFC 9457).

## Alternatives considered

| Option | Why not |
|---|---|
| External identity provider (Auth0, Okta, Supabase Auth, …) | User data and logins outside our control; extra cost; harder GDPR position; dependency on a third party |
| Self-hosted Keycloak | A second server to run, secure and update; too much for a team of two before the MVP |
| JWT access token + refresh token | Tokens stay valid after disabling a user until they expire; access token readable by JavaScript; a signing secret that must never leak; more custom code (rotation, reuse detection). Its main advantage, stateless use by many services, doesn't apply to one monolith |
| Writing our own hashing / session handling | High risk of subtle security bugs |

## Consequences

**Positive**
- Logout, disabling a user and role changes take effect immediately (delete the user's sessions).
- No token is readable by JavaScript, so XSS can't steal the session.
- No signing secret to manage.
- Multiple devices work: each login has its own session.

**Negative / requirements**
- In production, frontend and API must be served from the same site (e.g. `app.planx.de` and `app.planx.de/api`), so the cookie is sent.
- CSRF protection is required for every state-changing request.
- Every request reads the session from the database. That's fine at our scale; it can be cached later if needed.

## Future: native mobile app

The same server-side sessions will be used. The app sends the session ID in an `X-Auth-Token` header instead of a cookie and keeps it in iOS Keychain / Android Keystore. Login logic stays in `AuthService`, independent of the transport, so only a small resolver class has to be added. OAuth2 (Spring Authorization Server, also in-process) would only be needed if third parties build their own clients.
