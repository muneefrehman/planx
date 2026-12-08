# Authentication

> **Status:** Frontend done (sign-in, sign-out, route guards) with a **simulated** backend · Real backend: planned
> **Last updated:** 2026-12-08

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
  → fakeSignInRequest(...)        (simulated: waits 0.8 s)
       password "falsch" → throws "E-Mail oder Passwort ist falsch." → form shows the error
       anything else     → returns { email, name }
  → setUser(user)                  → every component using useAuth() re-renders
  → user saved in sessionStorage   → survives a page reload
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

### 6. Password reset

`requestPasswordReset(email)` is simulated: it waits 0.8 s and succeeds.
The real version will make the backend send an e-mail with a reset link.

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

## Current limitations / TODO (real backend)

| Now (simulated)              | Planned (real)                                                                                                    |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `fakeSignInRequest`          | `POST /api/auth/login` → returns a short-lived **access token**; sets a **refresh token** in an `httpOnly` cookie |
| User saved in sessionStorage | Access token kept **in memory only**; on app start `POST /api/auth/refresh` restores the session from the cookie  |
| No tokens on API calls       | `lib/api-client.ts` adds `Authorization: Bearer <token>` to every request and refreshes automatically on `401`    |
| `fakePasswordResetRequest`   | `POST /api/auth/password-reset` → backend e-mails a one-time link (Mailpit locally)                               |
| `User` = email + name        | Adds `role` (Super Admin, Admin, Staff, Coach) and `organizationId`                                               |
| Same menu for everyone       | Menu and pages filtered by role                                                                                   |

Why `httpOnly` cookie + memory: JavaScript can't read an `httpOnly` cookie, so a malicious
script (XSS) can't steal the long-lived refresh token, and the access token disappears
when the tab closes.
