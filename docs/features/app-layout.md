# App layout (frame, navigation, routing)

> **Status:** Done (frontend) · **Last updated:** 2026-12-08

## Purpose

Every page a signed-in user sees shares the same frame: a side menu on desktop,
a top/bottom bar on phones, and a header. Only the content in the middle changes.
The layout lives in one place so the frame is never duplicated per page.

## Where the code lives

| Part                | Location                                                          |
| ------------------- | ----------------------------------------------------------------- |
| Frame               | `frontend/src/components/layout/AppLayout.tsx`                    |
| Side menu (desktop) | `components/layout/SideMenu.tsx` + `MenuContent.tsx`              |
| Mobile navigation   | `components/layout/MobileNav.tsx`                                 |
| Header              | `components/layout/Header.tsx`                                    |
| Profile menu        | `components/layout/ProfileMenu.tsx` (uses `useAuth` for sign-out) |
| Menu entries        | `components/layout/navItems.tsx`                                  |
| Routes              | `frontend/src/app/router.tsx`                                     |

The layout is in `components/` (not in a feature) because every feature uses it.

## How it works

### Nested routes

The router is built in three levels. Each level wraps the one below it:

```
router.tsx
└── AuthProvider              → every page can ask "who is signed in?"
    ├── RedirectIfSignedIn
    │   └── /sign-in          Sign-in page (no frame)
    ├── RequireAuth           → only signed-in users below this point
    │   └── AppLayout         → side menu + header + mobile nav
    │       └── <Outlet />    → the page for the current URL
    │           ├── /          Dashboard (Home)
    │           └── ...        (later: /calendar, ...)
    └── *                     → "Seite nicht gefunden" (no frame)
```

`<Outlet />` (from React Router) is a placeholder inside `AppLayout`.
React Router puts the page that matches the URL there.
Changing pages only swaps the content of the `<Outlet />`; the frame stays and is not re-drawn.

### Responsive behaviour

- **Desktop (`sm` and up):** `SideMenu` on the left.
- **Phones (`xs`):** `MobileNav` (fixed bar). The main content gets extra top padding
  (`MOBILE_BAR_HEIGHT`) so it doesn't slide under the bar.

### Selected menu item

`AppLayout` keeps `selectedNav` in state and passes it to both `SideMenu` and `MobileNav`,
so both always highlight the same item.

### Theme

The frame contains no theme setup. Theme, `CssBaseline` and date localisation are
set up once for the whole app in `app/providers/AppProviders.tsx`.

### Page titles

Only **pages** set the browser tab title, with React 19's `<title>` element:
`<title>Dashboard · PlanX</title>`. The layout (and any other shared component) must
**not** render a `<title>`. React requires a single `<title>` at a time; rendering two
(layout + page) crashed the app with `Failed to execute 'insertBefore' on 'Node'`.
`index.html` contains the default title `PlanX`.

## Key decisions

- **One layout for all pages** instead of each page drawing its own menu: no duplication,
  consistent navigation, and new features only need a route.
- **Pages outside the frame** (sign-in, 404) are siblings of `AppLayout` in the router,
  not children, so they render without the menu.

## How to extend it

**Add a new page inside the frame:**

1. Create the page in `src/pages/<Name>Page.tsx` (it uses components from its feature).
2. Add it as a child of `AppLayout` in `router.tsx`:
   `{ path: 'courses', element: <CoursesPage /> }`
3. Add a menu entry in `navItems.tsx`.

**Add a page without the frame** (e.g. a public page): add it next to `AppLayout`
in `router.tsx`, not inside it.

## Current limitations / TODO

- `selectedNav` is local state: after a reload or when opening a link directly,
  the highlighted item can be wrong. → Derive it from the URL (`useLocation`) once the
  real pages exist.
- Menu entries are the same for every role. → Filter `navItems` by the user's role
  (Super Admin, Admin, Staff, Coach) once roles come from the backend.
