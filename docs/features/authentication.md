# Authentication

> **Status:** Done: login, organization selection, password reset · Invitations: see [invitations.md](invitations.md) · **Last updated:** 2026-12-30

## Purpose

Users sign in with e-mail and password, stay signed in while they use the app,
can sign out, and can request a password reset. Pages after sign-in are only
shown to signed-in users.

## Where the code lives

| Part        | Location                                                                       | What it does                                               |
| ----------- | ------------------------------------------------------------------------------ | ---------------------------------------------------------- |
| Types       | `features/auth/types.ts`                                                       | `User` and `AuthContextValue` (what the auth state offers) |
| Context     | `features/auth/context/authContext.ts`                                         | The "channel" the auth state travels through               |
| Provider    | `features/auth/context/AuthProvider.tsx`                                       | Holds the state and the sign-in/out logic                  |
| Hook        | `features/auth/hooks/useAuth.ts`                                               | How components read the auth state                         |
| Guard       | `features/auth/components/RequireAuth.tsx`                                     | Protects pages that need a signed-in user                  |
| Public API  | `features/auth/index.ts`                                                       | The only file other code imports from                      |
| Guest guard | `features/auth/components/RedirectIfSignedIn.tsx`                              | Sends signed-in users away from guest-only pages (sign-in) |
| Sign-in UI  | `features/auth/components/SignIn.tsx`, `SignInField.tsx`, `ForgotPassword.tsx` | Sign-in form and "forgot password" dialog                  |
| Login rules  | `backend/src/main/java/com/planx/auth/service/AuthService.java` | Password check, lockout, rate limit, organization choice                  |
| Login API  | `auth/web/AuthController.java`, `auth/web/AuthExceptionHandler.java` | Endpoints, session handling, German error messages                  |
| Request/response DTOs  | `auth/web/*Request.java`, `*Response.java`, `auth/mapper/AuthWebMapper.java` | JSON in and out (MapStruct)                  |
| Security setup  | `auth/config/SecurityConfig.java`, `SessionCookieConfiguration.java`, `AbsoluteSessionTimeoutFilter.java`, `PasswordConfig.java` | Open URLs, CSRF, cookie, 12 h limit, Argon2id                  |
| Logged-in user  | `shared/security/PlanxPrincipal.java`, `CurrentUser.java` | What the session stores; access from any module                  |
| User and organization data  | `user/UserAccounts.java`, `organization/Organizations.java` | Public module APIs used by `auth`                 |
| Database  | `V2026_12_16_1000__auth_create_spring_session.sql`, `V2026_12_16_1010__user_add_login_lockout.sql`| Session tables, lockout columns                 |
| Local test users  | `backend/src/main/resources/db/local-data/R__local_test_users.sql` | Only with profile `local`                  |
| API client  | `frontend/src/lib/api-client.ts` | Sends the session cookie and the CSRF header with every request                  |
| Error messages  | `frontend/src/lib/api-errors.ts` | Turns backend `ProblemDetail` errors into German text                  |
| Auth API calls  | `features/auth/api/authApi.ts` | `fetchSession`, `login`, `selectOrganization`, `logout` + types                  |
| Loading screen  | `features/auth/components/AuthLoading.tsx` | Spinner while the app checks the session on start                  |
| Organization picker  | `features/auth/components/SelectOrganization.tsx`, `pages/SelectOrganizationPage.tsx` | `/organisation-waehlen`, after login and for switching                  |
| Role names  | `features/auth/roleLabels.ts` | German role labels                  |
| One-time links  | `auth/service/OneTimeTokenService.java`, `auth/domain/OneTimeToken.java`| Creates, checks and uses up the tokens in e-mail links                  |
| Password reset  | `auth/service/PasswordResetService.java`, `PasswordResetMailer.java`, `auth/web/PasswordResetController.java`| Rules, sending in the background, API                  |
| Password rules  | `auth/service/PasswordPolicy.java`, `resources/common-passwords.txt`| Length and easy-to-guess passwords                  |
| Link validity  | `auth/config/LinkProperties.java`, `planx.auth.links` in `application.yml`| 30 minutes (reset), 7 days (invitation)                  |
| Reset page  | `features/auth/components/ResetPassword.tsx`, `NewPasswordForm.tsx` (also used for invitations), `pages/ResetPasswordPage.tsx`| `/passwort-zuruecksetzen`                  |
| Tests  | `OneTimeTokenSchemaTests`, `OneTimeTokenServiceTests`, `PasswordPolicyTests`, `PasswordResetApiTests`| Links, rules, API                  |
| Token from a link  | `lib/useLinkToken.ts`| Reads the token and removes it from the address bar                  |


Outside the feature, always import from `@/features/auth`:

```ts
import { useAuth, AuthProvider, RequireAuth, type User } from "@/features/auth";
```

## How it works

### 1. The idea: one shared auth state

Many components need to know who is signed in (header, profile menu, guarded pages…).
Instead of passing the user down through every component ("prop drilling"),
React **Context** makes one value available to every component below a provider.

- `AuthProvider` **owns** the state: `user` (or `null` when nobody is signed in)
  and the functions `signIn`, `signOut`, `requestPasswordReset`.
- `useAuth()` is how any component **reads** it:
  ```tsx
  const { user, signOut } = useAuth();
  ```
- `AuthProvider` wraps the whole router (`app/router.tsx`), so every page can use `useAuth()`.
- `useAuth()` throws a clear error if used outside `AuthProvider`, so a wiring mistake
  shows up immediately instead of failing silently.

### 2. App start

```
App loads
  → AuthProvider runs loadUser()
  → reads "planx-user" from sessionStorage
      found     → user = saved user  (still signed in after a reload)
      not found → user = null        (signed out)
```

### 3. Sign in

```
User submits the sign-in form
  → signIn(email, password)
  → setUser(user)                  → every component using useAuth() re-renders
```

### 4. Sign out

`signOut()` sets `user` to `null` and removes it from sessionStorage.
Everything using `useAuth()` updates; guarded pages send the user to sign-in.

### 5. Protecting pages (route guards)

Two guards in `app/router.tsx` decide who may see which page:

```
/sign-in   → RedirectIfSignedIn → SignInPage
/ (and all app pages) → RequireAuth → AppLayout → page
```

- **`RequireAuth`**: nobody signed in → redirect to `/sign-in` and remember the wanted page
  (`state.from`).
- **`RedirectIfSignedIn`**: already signed in → redirect to the remembered page (default `/`).

So after signing in, the user lands on the page they originally opened.
New pages inside the app are automatically protected because they are children of `RequireAuth`.

### 6. Frontend ↔ backend

The frontend never decides who is logged in; it asks the backend.

```
App start ──► GET /api/auth/me ──► 200: logged in   │ 401: sign-in page
                (spinner meanwhile: AuthLoading)

Sign in ──► GET /api/auth/csrf (only if no XSRF-TOKEN cookie yet)
        ──► POST /api/auth/login
             ├─ one organization      → app
             └─ several organizations → /organisation-waehlen → POST /select-organization → app
```

- **Session state** lives in the TanStack Query cache (key `['auth', 'session']`) and is filled from the backend's `SessionResponse`. Nothing about the user is stored in `localStorage` or `sessionStorage`.
- **Cookies:** `PLANX_SESSION` is HttpOnly, so JavaScript can't read it. axios sends it automatically (`withCredentials`).
- **CSRF:** axios copies the `XSRF-TOKEN` cookie into the `X-XSRF-TOKEN` header on every request to our own origin.
- **Any 401** from any API call logs the user out in the app (interceptor in `AuthProvider`). This covers expired sessions and disabled users.
- **Login, logout and organization switch clear the whole query cache**, so no data from the previous user or organization stays on screen.
- **Errors:** the backend's German `detail` text is shown directly (`errorMessage()` in `lib/api-errors.ts`).

**Route guards:**

| Guard | Rule |
|---|---|
| `RequireAuth` | Loading → spinner · not logged in → `/sign-in` · organization needed → `/organisation-waehlen` (the wanted page is kept in `state.from`) |
| `RedirectIfSignedIn` | Loading → spinner · logged in → the wanted page or `/` |

**In other features:** use `useAuth()` for `user`, `organization` (with `role`) and `organizations`. API calls go through `apiClient`, and errors through `errorMessage(error, 'Fallback text')`.

### 7. Password reset

```
"Passwort vergessen?" → POST /request → always 202
                                └─ in the background: active user? → create link → send e-mail

Link in the e-mail → /passwort-zuruecksetzen#token=... → POST /check
                                                          ├─ 204: show the form
                                                          └─ 410: "Link ungültig"

New password → POST /confirm → password saved, link used up, lock cleared, all sessions ended
```

| Endpoint (`/api/auth/password-reset`) | Body | Answer |
|---|---|---|
| `POST /request` | `email` | `202`, or `429` after 10 requests per IP in 15 minutes |
| `POST /check` | `token` | `204` or `410` |
| `POST /confirm` | `token`, `password` | `204`, `400` (weak password) or `410` |

### Security rules

- **The answer never reveals whether an account exists.** The user is looked up in the background, so the response time doesn't reveal it either.
- **Only the SHA-256 hash of a token is stored.** The token itself exists only in the e-mail.
- **The token comes after `#`**, so browsers never send it to a server as part of the address. The page also removes it from the address bar.
- **A link works once, for 30 minutes.** A new link cancels the old one. A database lock stops two requests from using the same link.
- **At most 3 e-mails per address in 15 minutes.** Further requests still get `202`, but nothing is sent.
- **All or nothing:** if saving fails, the old password and the link stay valid.
- **All sessions end** after a reset, on every device.

### Password rules

At least 12 and at most 128 characters, at least 5 different characters, and not in `common-passwords.txt`. There are no forced special characters and no regular changes. The frontend only checks the minimum length for quick feedback; the backend decides.

## Key decisions

- **Context + hook** instead of a state library: auth state is small and changes rarely.
- **Split into small files** (`authContext.ts`, `AuthProvider.tsx`, `useAuth.ts`):
  Vite's fast refresh only works when a `.tsx` file exports nothing but components.
  Mixing the provider and the hook in one file broke this (ESLint rule
  `react-refresh/only-export-components`).
- **`sessionStorage`** (not `localStorage`) for the simulation: cleared when the tab is
  closed, so nobody stays "signed in" by accident.

## ⚠️ Security note

The frontend check is **for the user experience only, not security.** Anyone can edit
sessionStorage in the browser's dev tools and "sign in" as anyone. This is fine for
the simulation. Real protection is always done by the **backend**: every API request
is checked there, and the frontend only decides what to _show_.

## Backend login (real)

Decision and reasons: [ADR 0002](../adr/0002-session-based-authentication.md). Everything runs inside our backend, with no external login provider.

### Endpoints

| Endpoint | Login needed | Result |
|---|---|---|
| `GET /api/auth/csrf` | No | `204`, sets the `XSRF-TOKEN` cookie |
| `POST /api/auth/login` `{email, password}` | No (CSRF yes) | `200` + `SessionResponse`, new `PLANX_SESSION` cookie |
| `POST /api/auth/select-organization` `{organizationId}` | Yes | `200` + `SessionResponse`, new session ID |
| `GET /api/auth/me` | Yes | `200` + `SessionResponse`, or `401` |
| `POST /api/auth/logout` | Yes | `204`, session deleted |

`SessionResponse` = `user` (id, email, fullName, superAdmin), `currentOrganization` (or `null`), `organizations` (all the user may choose), `organizationSelectionRequired`.

### Login flow

```
Browser                         Backend
  │ GET /api/auth/csrf  ───────►  XSRF-TOKEN cookie
  │ POST /api/auth/login ──────►  1. rate limit per IP (10/min)
  │  (X-XSRF-TOKEN header)        2. user exists? locked? password? active?
  │                               3. active memberships in active organizations
  │                               4. one → selected · several → picker · none → refused
  │                               5. new session, principal stored in Postgres
  │ ◄──────────────────────────── PLANX_SESSION cookie + SessionResponse
  │ (several orgs) POST /select-organization → new session ID, org + role in session
```

### Security rules

- **Session cookie** `PLANX_SESSION`: `HttpOnly`, `SameSite=Lax`, `Secure` outside `local`. It's built in `SessionCookieConfiguration`, because Spring Boot ignores `server.servlet.session.cookie.*` in tests and WAR deployments. `AuthApiTests` checks the cookie.
- **Session lifetime:** 60 min idle, 12 h absolute. Sessions are stored in Postgres (Spring Session JDBC), so they survive a restart and can be deleted per user.
- **New session ID** on login and on organization change (prevents session fixation).
- **CSRF** for every POST, including login (prevents login CSRF).
- **Passwords:** Argon2id. Outdated hashes are renewed on the next successful login.
- **Lockout:** 5 wrong passwords → 15 minutes locked. The password isn't even checked while locked.
- **Generic errors:** unknown email, wrong password and disabled account all give the same `401`. An unknown email takes as long as a wrong password.
- **The organization always comes from the session** (`CurrentUser.organizationId()`), never from the request.

### Error responses (`ProblemDetail`, German)

| Status | When |
|---|---|
| 400 | Invalid input; `errors` contains one message per field |
| 401 | Wrong login, or not logged in |
| 403 | No active organization, or not your organization |
| 423 | Account locked |
| 429 | Too many attempts from one IP |

### Local test users (profile `local` only)

`admin@planx.test` (one organization), `coach@planx.test` (two organizations → picker), `superadmin@planx.test`. The password is in the comment of `R__local_test_users.sql`. Changing the file resets the users on the next start.

### How to use it in other modules

- **Any endpoint under `/api/**`** needs a login automatically. Open URLs are listed in `SecurityConfig`, and everything else is denied.
- **The current user and organization:** `CurrentUser.get()`, `CurrentUser.organizationId()`. Always filter data by `organizationId()`.
- **Roles:** `@PreAuthorize("hasRole('ADMIN')")` on a method. Roles are `ADMIN`, `STAFF`, `COACH` and `SUPER_ADMIN`.
- **Tests with a logged-in user:** log in via MockMvc as in `AuthApiTests` (`loginRequest` + `sameSessionAs`).

## Current limitations / TODO (real backend)

| Now (simulated)              | Planned (real)                                                                                                    |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `User` = email + name        | Adds `role` (Super Admin, Admin, Staff, Coach) and `organizationId`                                               |
| Same menu for everyone       | Menu and pages filtered by role                                                                                   |

- Password reset and user invitations → step 12.
- Disabling a user ends their sessions only at the next `/me`; deleting all their sessions immediately comes with user management.
- `CurrentUser.organizationId()` without a selected organization gives a 500; needs a clear 403 once other modules use it.
- The rate limit is kept in memory per server. Behind a proxy, the real client IP (`X-Forwarded-For`, trusted proxy only) must be configured.
- The error handler only covers `AuthController`; a shared handler for all modules comes with the next API.
- "Meine Geräte" (list and end own sessions) is possible later.

Why `httpOnly` cookie + memory: JavaScript can't read an `httpOnly` cookie, so a malicious
script (XSS) can't steal the long-lived refresh token, and the access token disappears
when the tab closes.
