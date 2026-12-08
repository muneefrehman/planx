# Calendar

> **Status:** UI components done with **sample events** (shown on the dashboard) ·
> Calendar page and real data: planned · **Last updated:** 2026-12-08

## Purpose

The core feature of PlanX: a Google-Calendar-like view of events for staff and coaches.
Currently the calendar components are shown on the dashboard; a full calendar page follows.

## Where the code lives

| Part                         | Location                                                              |
| ---------------------------- | --------------------------------------------------------------------- |
| Section (combines the parts) | `frontend/src/features/calendar/components/CalendarSection.tsx`       |
| Month picker                 | `components/MiniCalendar.tsx`                                         |
| Today's events list          | `components/TodayEvents.tsx`                                          |
| Day/week view with time grid | `components/WeekView.tsx`                                             |
| Public API                   | `frontend/src/features/calendar/index.ts` (exports `CalendarSection`) |
| Event colours                | `EventColor` type from `@/app/theme/planxTokens`                      |

## How it works

```
CalendarSection
├── MiniCalendar   → month grid, previous/next month, coloured dots on days with events
├── TodayEvents    → list of today's events
└── WeekView       → time grid with events
                     - desktop: week view, phone: day view
                     - previous/next week (or day), label "Heute" / date range
                     - view switcher (Day / Week / Month / Year)
                     - search field "Termine suchen"
```

- Dates are handled with **dayjs**, set to the German locale in `AppProviders.tsx`.
- Events are coloured with the `EventColor` tokens from the theme.
- Only `CalendarSection` is public. `MiniCalendar`, `TodayEvents` and `WeekView` are internal
  parts and are exported only when another feature needs them.

## Key decisions

- **Calendar is its own feature** even though only the dashboard shows it today: the full
  calendar page will reuse the same components.

## How to extend it

**Use the calendar elsewhere:** import from `@/features/calendar`, never from inner files.
**Add a view or part:** create it in `components/`, use it in `CalendarSection`
(or the future calendar page), and export it from `index.ts` only if another feature needs it.

## Current limitations / TODO

- **Sample data:** events are hard-coded (`sampleEvents` in `WeekView`, `events` in
  `TodayEvents`). → Load from the backend (`GET /api/calendar/events?from=&to=`), sent in UTC
  and shown in `Europe/Berlin`, with TanStack Query hooks in `features/calendar/api/`.
- **Mixed language:** weekday labels (`SUN`, `MON`…), view labels (`Day`, `Week`…) and
  sample titles are English. → German (`Mo`, `Di`…, `Tag`, `Woche`, `Monat`, `Jahr`).
- **Week starts on Sunday** in `MiniCalendar`. → Monday, as in Germany (use dayjs' locale
  instead of the hard-coded `weekdays` array).
- **Hard-coded colours** (`dotColors` in `MiniCalendar`). → Use the `EventColor` theme tokens
  so they follow light/dark mode.
- **Month and Year views:** check which views in the switcher are fully implemented.
- **No create/edit/delete, no recurrence, no reminders yet.** → Backend `calendar` module
  (ical4j for recurring events) and `notification` module for reminders.
- **No role filtering:** coaches must only see their own calendar.
