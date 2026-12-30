# App layout (frame, navigation, routing)

> **Status:** Done (frontend) · **Last updated:** 2026-12-08

## Purpose

Every page a signed-in user sees shares the same frame: a side menu on desktop,
a top/bottom bar on phones, and a header. Only the content in the middle changes.
The layout lives in one place so the frame is never duplicated per page.

## Where the code lives

| Part                                | Location                                                                    |
| ----------------------------------- | --------------------------------------------------------------------------- |
| All URLs                            | `frontend/src/app/paths.ts`                                                 |
| Routes (+ page titles)              | `frontend/src/app/router.tsx`                                               |
| Frame                               | `frontend/src/components/layout/AppLayout.tsx`                              |
| Page title from the route           | `components/layout/usePageTitle.ts`                                         |
| Menu entries (+ URL ↔ menu helpers) | `components/layout/navItems.tsx`                                            |
| Side menu (desktop)                 | `components/layout/SideMenu.tsx` + `MenuContent.tsx`                        |
| Mobile navigation                   | `components/layout/MobileNav.tsx`                                           |
| Header                              | `components/layout/Header.tsx`                                              |
| Profile menu                        | `components/layout/ProfileMenu.tsx` (Profil, Einstellungen, Info, Abmelden) |
| Placeholder for unbuilt pages       | `components/PlaceholderPage.tsx`                                            |
| Error page                          | `pages/ErrorPage.tsx`                                                       |

The layout is in `components/` (not in a feature) because every feature uses it.

## Pages and routes

| Opened from                              | URL           | Page             | Title (header + tab) | Status                   |
| ---------------------------------------- | ------------- | ---------------- | -------------------- | ------------------------ |
| Menu: Dashboard                          | `/`           | `DashboardPage`  | Dashboard            | UI with sample data      |
| Menu: Kalender                           | `/calendar`   | `CalendarPage`   | Kalender             | Placeholder              |
| Menu: Massnahmen                         | `/massnahmen` | `MassnahmenPage` | Massnahmen           | Placeholder              |
| Menu: Teilnehmer                         | `/teilnehmer` | `TeilnehmerPage` | Teilnehmer           | Placeholder              |
| Menu: Dokumente                          | `/dokumente`  | `DokumentePage`  | Dokumente            | Placeholder              |
| Menu: Prüfung                            | `/pruefung`   | `PruefungPage`   | Prüfung              | Placeholder              |
| Menu: Upload                             | `/upload`     | `UploadPage`     | Upload               | Placeholder              |
| Menu + profile menu: Einstellungen       | `/settings`   | `SettingsPage`   | Einstellungen        | Placeholder              |
| Header "i" button, profile menu (phones) | `/info`       | `InfoPage`       | Info                 | Placeholder              |
| Profile menu: Profil                     | `/profile`    | `ProfilePage`    | Profil               | Placeholder              |
| Menu: Organisationen (Super Admin only)                     | `/organisationen`    | `OrganisationenPage`    | Organisationen               | Done              |
| (not signed in)                          | `/sign-in`    | `SignInPage`     | (set by the page)    | Done (simulated backend) |
| (anything else)                          | `*`           | `NotFoundPage`   | (none)               | Done                     |

Titles are set per route in `router.tsx` with `handle: { title: '…' }`.

## How it works

### Nested routes

```
router.tsx
└── AuthProvider                          → every page can ask "who is signed in?" (errors: ErrorPage)
    ├── RedirectIfSignedIn                → guest-only pages
    │   └── /sign-in                      → SignInPage
    ├── RequireAuth                       → everything below needs a signed-in user
    │   ├── /organisation-waehlen         → SelectOrganizationPage (full screen, no app frame)
    │   ├── /einladungen                  → ReceivedInvitationsPage (full screen, no app frame)
    │   └── AppLayout                     → side menu + header
    │       └── ErrorPage (errorElement)  → if a page crashes, the menu stays usable
    │           ├── /                     → DashboardPage
    │           ├── /calendar             → CalendarPage
    │           ├── /massnahmen           → MassnahmenPage
    │           ├── /teilnehmer           → TeilnehmerPage
    │           ├── /dokumente            → DokumentePage
    │           ├── /pruefung             → PruefungPage
    │           ├── /upload               → UploadPage
    │           ├── /settings             → SettingsPage
    │           ├── /info                 → InfoPage
    │           ├── /profile              → ProfilePage
    │           ├── RequireAdmin          → only for Admins of the current organization
    │           │   └── /benutzer         → BenutzerPage
    │           └── RequireSuperAdmin     → only for the PlanX team
    │               └── /organisationen   → OrganisationenPage
    ├── /passwort-zuruecksetzen           → ResetPasswordPage (signed in or not, no app frame)
    ├── /einladung-annehmen               → AcceptInvitationPage (signed in or not, no app frame)
    └── *                                 → NotFoundPage
```

`<Outlet />` (from React Router) is a placeholder inside `AppLayout`.
React Router puts the page that matches the URL there.
Changing pages only swaps the content of the `<Outlet />`; the frame stays and is not re-drawn.

### Menu highlight follows the URL

`AppLayout` asks `getNavIdForPath(location.pathname)` which menu item belongs to the
current URL and passes it as `selected` to `SideMenu` and `MobileNav`, so both always
highlight the same item. Clicking an item calls `navigate(getPathForNavId(id))`.

Because the highlight comes from the URL (not from component state), it is correct after
a reload, with the browser's back/forward buttons, and when a link is opened directly.
Sub-pages (e.g. `/teilnehmer/123`) highlight their parent item. Pages that are not in the
side menu (`/info`, `/profile`) highlight nothing.

`superAdminItems` in `navItems.tsx` are only shown to Super Admins. The desktop menu (`MenuContent.tsx`)
and the phone menu (`MobileNav.tsx`) each render their own list, so a new group of entries must be added to both.

### Page titles

Each page route carries its title in `router.tsx`:
`{ path: paths.calendar, element: <CalendarPage />, handle: { title: 'Kalender' } }`.

`usePageTitle()` reads the title of the deepest matching route. It is used in two places:

- **`Header`** shows it as the big heading (`<h1>`). A `title` prop can override it for
  special cases; normally nothing is passed.
- **`AppLayout`** sets the browser tab title: ``<title>{`${pageTitle} · PlanX`}</title>``.

Pages inside the frame therefore render **no heading and no `<title>`** of their own.
React requires a single `<title>` at a time; two crashed the app with
`Failed to execute 'insertBefore' on 'Node'`. That is also why `ErrorPage` has no `<title>`.
Pages outside the frame (sign-in) set their own `<title>`. The title must be **one** string:
``{`${title} · PlanX`}``, not `{title} · PlanX`.

### Error pages

- A page crashes → `ErrorPage` is shown **inside the frame**; the menu still works.
- The frame itself crashes → `ErrorPage` fills the screen.
- Users see a German message with "Seite neu laden" / "Zur Startseite";
  technical details are logged to the browser console.

### Responsive behaviour

- **Desktop (`sm` and up):** `SideMenu` on the left; search, colour switch, "i" button and
  profile menu in the header.
- **Phones (`xs`):** `MobileNav` (fixed bar). The main content gets extra top padding
  (`MOBILE_BAR_HEIGHT`) so it doesn't slide under the bar. "Info" moves into the profile menu.

### Theme

The frame contains no theme setup. Theme, `CssBaseline` and date localisation are
set up once for the whole app in `app/providers/AppProviders.tsx`.


## Key decisions

- **One layout for all pages** instead of each page drawing its own menu: no duplication,
  consistent navigation, and new features only need a route.
- **Pages outside the frame** (sign-in, 404) are siblings of `AppLayout` in the router,
  not children, so they render without the menu.
- **All URLs in `paths.ts`**: the router, the menu, the header and redirects use the same
  constants, so a URL can never be changed in one place and forgotten in another.
- **Menu highlight and page title come from the route**, not from component state.
- **One file per page**, even as placeholders: developers can build pages in parallel
  without touching the router or the menu.

## How to extend it

**Build out a placeholder page:** replace `<PlaceholderPage />` in `pages/<Name>Page.tsx`
with real content from the feature (`@/features/<feature>`). Nothing else changes.

**Add a completely new page inside the frame:**

1. Add its URL to `app/paths.ts`.
2. Create `pages/<Name>Page.tsx` (start with `return <PlaceholderPage />;`).
3. Add `{ path: paths.<name>, element: <NamePage />, handle: { title: '<Titel>' } }` in
   `router.tsx`, inside the pages group. The header and browser tab pick up the title automatically.
4. If it belongs in the side menu: add an entry with `path: paths.<name>` to `navItems.tsx`.
   If it is opened from the header or profile menu: use `navigate(paths.<name>)` there.

**Add a page without the frame** (e.g. a public page): add it next to `AppLayout`
in `router.tsx`, not inside it, and let the page set its own `<title>`.

## Shared components for forms and full-screen pages
- `components/FormField.tsx`: use this instead of MUI's `TextField`. Our fields are 40px high, so the label sits above.
- `components/CenteredCard.tsx`: a page with one card and no menu, e.g. for links from e-mails.
- `components/LoadingIndicator.tsx` and `components/RetryAlert.tsx`: loading, and "Erneut versuchen" after an error.

## Current limitations / TODO

- **Same menu for every role.** → Filter `navItems` by the user's role (Super Admin, Admin,
  Staff, Coach) once roles come from the backend, and protect the routes the same way.
- **Placeholder pages:** Kalender, Massnahmen, Teilnehmer, Dokumente, Prüfung, Upload,
  Einstellungen, Info, Profil. Each gets its own feature folder and feature doc when it is built.
- **Header search** does nothing yet and its placeholder says "Search". → German ("Suchen")
  and a real search once there is data to search.
- **Subtitle** "Willkommen bei PlanX AZAV" is the same on every page.
