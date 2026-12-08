# Dashboard

> **Status:** UI done with **sample data** · Real data: planned · **Last updated:** 2026-12-08

## Purpose

The first page after sign-in (`/`). Gives a quick overview: key numbers for the
organisation and the user's calendar (today's events, mini calendar, week view).

## Where the code lives

| Part             | Location                                                             |
| ---------------- | -------------------------------------------------------------------- |
| Page (route `/`) | `frontend/src/pages/DashboardPage.tsx`                               |
| Content grid     | `frontend/src/features/dashboard/components/MainGrid.tsx`            |
| Stat card        | `frontend/src/features/dashboard/components/StatCard.tsx`            |
| Calendar section | from the calendar feature: `@/features/calendar` → `CalendarSection` |
| Public API       | `frontend/src/features/dashboard/index.ts` (exports `MainGrid`)      |

## How it works

```
DashboardPage  (sets the page title "Dashboard · PlanX")
└── MainGrid
    ├── StatCard × 3   → Mitarbeiter, Coaches, Teilnehmer
    └── CalendarSection (calendar feature)
```

- `MainGrid` defines the cards in a `stats` array (`StatCardProps[]`): title, value, icon,
  action label. Each card's action button calls `onAction`.
- `StatCard` has two layouts: **compact** on small screens (icon + pill on top,
  title + number below) and **desktop** (title + number left, pill right).
- The dashboard does not build its own calendar: it reuses `CalendarSection` from the
  calendar feature through its public API, so the calendar code exists only once.

## Key decisions

- **Dashboard is its own feature**, separate from calendar: the dashboard _combines_
  other features; it does not own their logic.
- **`MainGrid` is exported, not `StatCard`**: other features have no reason to use
  dashboard cards. Export more only when it's actually needed.

## How to extend it

**Add a stat card:** add an entry to the `stats` array in `MainGrid.tsx`.
**Add a new section** (e.g. upcoming courses): build it in its own feature, export it from
that feature's `index.ts`, and place it in `MainGrid`.

## Current limitations / TODO

- **Sample data:** the numbers in `stats` are hard-coded. → Load them from the backend
  (`GET /api/dashboard/...`) with a TanStack Query hook in `features/dashboard/api/`.
- **Card actions only log to the console** (`console.log` in `onAction`). → Navigate to the
  matching page (e.g. "Coaches" → user list filtered by role) once those pages exist.
- **Same dashboard for every role.** → Show different cards per role
  (Super Admin, Admin, Staff, Coach). Coaches, for example, should not see organisation-wide numbers.
