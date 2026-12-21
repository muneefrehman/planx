# Coaching appointment generator

The generator collects participant, coach, measure, start date, total UE, UE per appointment, appointments per week and location. It should show a reviewable preview before saving generated appointments.

The current frontend page provides a basic deterministic preview to test the form and calendar flow. It does not yet implement the Python scheduling algorithm. The production Java service must be ported and validated against the original Python source in `docs/reference/python-scheduler/` before this generator is considered correct.
