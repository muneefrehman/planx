# ADR 0003: PlanX-owned calendar

- Status: Accepted
- Decision: PlanX implements and owns its calendar, appointment storage and scheduling engine. Google Calendar may be used only as a UX reference; there is no Google Calendar integration or synchronization.
- Consequences: appointment CRUD, availability, conflicts, recurrence, filters, permissions, reminders and persistence are PlanX responsibilities. The frontend prototype uses localStorage only for temporary UI testing; production persistence belongs in PostgreSQL behind the Java API.
