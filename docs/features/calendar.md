# PlanX Calendar and Scheduling

## Product decision

PlanX owns its calendar and appointment data. The calendar is inspired by familiar Google Calendar interaction patterns, but it does **not** connect to Google Calendar, use Google OAuth, call Google APIs, or synchronize with external Google calendars.

## Current frontend prototype

- Main calendar route: `/calendar`
- Views: day, week, month and year
- Search by title, participant, coach and measure
- Coach filter
- Create, inspect, edit and delete appointments
- Drag an appointment to another date/time slot in the day/week grid or another date in month view
- Double-click an empty slot to create an appointment
- Browser-local persistence using `localStorage` for functional UI testing
- Dashboard's today list and week grid read from the same browser-local appointment store

## Important limitation

This is a frontend prototype. Browser `localStorage` is not the final multi-user persistence layer. Before production, appointment reads/writes must move to the Java API and PostgreSQL, with tenant and role authorization enforced server-side. Do not put real participant data into this prototype.

## Target domain model

An appointment should eventually include:

- id, company/tenant id
- participant id and coach/employee id
- measure/program id
- start and end instants, with the company's configured timezone
- location/room or online flag
- title, description and status
- source (manual or generated)
- optional generation batch id
- created/updated metadata and optimistic version

## Scheduling rules

The Python implementation supplied by the user is preserved under `docs/reference/python-scheduler/`. Relevant source files include `DateCalculation.py`, `Scheduler_four.py`, `SubsetBacktracking.py`, `models.py`, and `RoomAssignment.py`.

The current browser generator is deliberately a simple preview-only scheduling stub. It is **not** a Java port of the Python algorithm and must not be treated as production scheduling logic. The next backend task is to translate the original rules into Java domain services and prove parity with golden test cases derived from the Python implementation, including UE/minute conversion, break rules, weekly distribution, backtracking and room collision handling.

## No external calendar integration

Do not add Google Calendar OAuth, Google Calendar API dependencies, external event IDs, or synchronization jobs. PlanX is the source of truth for all calendar appointments.
