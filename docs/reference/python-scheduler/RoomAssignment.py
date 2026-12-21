"""Room assignment for in-person (Präsenz) coaching appointments."""

import datetime as dt
import random
from typing import Iterable, List, Optional


# Physical coaching rooms.  Only these rooms are used for Präsenz appointments.
# Location 1 has two rooms (1/2); locations 2 and 3 have one room each (1).
DEFAULT_ROOMS = [
    "Zimmermannstr. 33, 12163 Berlin - Raum 1",
    "Zimmermannstr. 33, 12163 Berlin - Raum 2",
]


def _as_datetime(termin) -> Optional[dt.datetime]:
    """Return a naive datetime for a CoachingTermin, or None if incomplete."""
    if not getattr(termin, "datum", None):
        return None
    start = getattr(termin, "uhrzeit_start", None)
    end = getattr(termin, "uhrzeit_ende", None)
    if not isinstance(start, dt.time) or not isinstance(end, dt.time):
        return None
    datum = termin.datum
    if isinstance(datum, str):
        datum = dt.datetime.strptime(datum, "%d.%m.%Y").date()
    return dt.datetime.combine(datum, start)


def _end_datetime(termin) -> Optional[dt.datetime]:
    """Return a naive datetime for the end of a CoachingTermin."""
    if not getattr(termin, "datum", None):
        return None
    end = getattr(termin, "uhrzeit_ende", None)
    if not isinstance(end, dt.time):
        return None
    datum = termin.datum
    if isinstance(datum, str):
        datum = dt.datetime.strptime(datum, "%d.%m.%Y").date()
    return dt.datetime.combine(datum, end)


def _is_praesenz(termin) -> bool:
    return "präsen" in str(getattr(termin, "ort", "")).lower()


def _same_or_overlapping(start_a, end_a, start_b, end_b) -> bool:
    """True when two half-open time intervals overlap."""
    return start_a < end_b and start_b < end_a


def _known_room(ort: str, rooms: List[str]) -> bool:
    return ort in rooms


def _is_unassigned_praesenz(termin, rooms: List[str]) -> bool:
    """True for an in-person event whose exact room is unknown.

    This is deliberately conservative: an old/manual Präsenz event without
    a room cannot safely be assumed to be in a particular room, so it blocks
    the room pool for its overlapping time instead of risking a double booking.
    """
    ort = str(getattr(termin, "ort", "") or "").strip()
    return _is_praesenz(termin) and not _known_room(ort, rooms)


def _room_is_free(room: str, start: dt.datetime, end: dt.datetime,
                  appointments: Iterable, rooms: List[str]) -> bool:
    for termin in appointments:
        other_start = _as_datetime(termin)
        other_end = _end_datetime(termin)
        if other_start is None or other_end is None:
            continue

        ort = str(getattr(termin, "ort", "") or "").strip()
        # Exact room booking blocks only that room.
        # An older/manual Präsenz event without an exact room is treated as
        # occupying an unknown room and therefore blocks this room too.
        if ort != room and not _is_unassigned_praesenz(termin, rooms):
            continue

        if _same_or_overlapping(start, end, other_start, other_end):
            return False
    return True


def _set_times(termin, start: dt.datetime, end: dt.datetime) -> None:
    termin.datum = start.date()
    termin.uhrzeit_start = start.time().replace(second=0, microsecond=0)
    termin.uhrzeit_ende = end.time().replace(second=0, microsecond=0)


def _next_free_start(room: str, start: dt.datetime, duration: dt.timedelta,
                     appointments: Iterable, rooms: List[str]) -> dt.datetime:
    """Find the earliest start >= start at which room can fit duration."""
    candidate = start
    room_bookings = []

    for termin in appointments:
        ort = str(getattr(termin, "ort", "") or "").strip()
        if ort != room and not _is_unassigned_praesenz(termin, rooms):
            continue
        other_start = _as_datetime(termin)
        other_end = _end_datetime(termin)
        if other_start is not None and other_end is not None and other_end > candidate:
            room_bookings.append((other_start, other_end))

    room_bookings.sort(key=lambda x: x[0])

    for booking_start, booking_end in room_bookings:
        candidate_end = candidate + duration
        if candidate_end <= booking_start:
            return candidate
        if candidate < booking_end:
            candidate = booking_end

    return candidate


def _coach_is_free(termin, start: dt.datetime, end: dt.datetime,
                   appointments: Iterable) -> bool:
    """Ensure room-driven rescheduling never creates a coach collision."""
    coach = getattr(termin, "coach", "")
    for other in appointments:
        if other is termin:
            continue
        if getattr(other, "coach", "") != coach:
            continue
        other_start = _as_datetime(other)
        other_end = _end_datetime(other)
        if other_start is None or other_end is None:
            continue
        if _same_or_overlapping(start, end, other_start, other_end):
            return False
    return True


def assign_rooms_to_praesenz_termine(
    new_appointments: List,
    existing_appointments: Iterable = (),
    rooms: Optional[List[str]] = None,
    move_when_full: bool = True,
) -> List:
    """
    Assign rooms only to Präsenz appointments.

    Rules:
      * Online appointments are untouched.
      * A room may contain only one overlapping Präsenz appointment.
      * If several rooms are free, one is selected randomly.
      * If no room is free, the appointment is moved to the earliest time
        at which any room becomes available when move_when_full=True.
      * Existing appointments are used as room occupancy information.

    The function mutates and returns new_appointments.
    """
    rooms = list(rooms or DEFAULT_ROOMS)
    if not rooms:
        raise ValueError("Mindestens ein Raum muss konfiguriert sein.")

    # Work on a single list so assignments made earlier in this call become
    # occupancy information for appointments processed later.
    all_bookings = list(existing_appointments) + list(new_appointments)

    # Chronological order is essential for deterministic collision handling.
    indexed = list(enumerate(new_appointments))
    indexed.sort(key=lambda pair: (_as_datetime(pair[1]) or dt.datetime.max, pair[0]))

    for _, termin in indexed:
        if not _is_praesenz(termin):
            continue

        start = _as_datetime(termin)
        end = _end_datetime(termin)
        if start is None or end is None or end <= start:
            raise ValueError(f"Ungültiger Termin für {getattr(termin, 'teilnehmer', 'unbekannt')}.")

        duration = end - start

        # Remove this appointment's previous room assignment while we recalculate it.
        previous_room = getattr(termin, "ort", "")
        if previous_room in rooms:
            termin.ort = "Präsens"

        # The appointment currently being assigned must not count as its own
        # room occupancy. Future new appointments are also not room occupancy
        # yet: they start as Präsens but receive a room only when their turn is
        # processed. Existing calendar events without a concrete room remain
        # conservative blockers.
        existing_bookings = list(existing_appointments)
        assigned_new_bookings = [
            booking for booking in new_appointments
            if booking is not termin and getattr(booking, "ort", "") in rooms
        ]
        occupancy_bookings = existing_bookings + assigned_new_bookings
        coach_reference_bookings = [
            booking for booking in all_bookings if booking is not termin
        ]

        free_rooms = [
            room for room in rooms
            if _room_is_free(room, start, end, occupancy_bookings, rooms)
        ]

        if free_rooms:
            termin.ort = random.choice(free_rooms)
            continue

        if not move_when_full:
            raise RuntimeError(
                f"Keine Raumkapazität für {getattr(termin, 'teilnehmer', 'unbekannt')} "
                f"am {start.strftime('%d.%m.%Y %H:%M')}."
            )

        # Find the earliest room that can accommodate the complete appointment.
        candidates = []
        for room in rooms:
            candidate_start = _next_free_start(room, start, duration, occupancy_bookings, rooms)

            # Never move an appointment into a time where its own coach is
            # already booked. If the room becomes free there but the coach
            # does not, continue searching after the conflicting coach event.
            coach_bookings = [
                other for other in all_bookings
                if getattr(other, "coach", "") == getattr(termin, "coach", "")
            ]
            changed = True
            while changed:
                changed = False
                candidate_end = candidate_start + duration
                for other in coach_bookings:
                    other_start = _as_datetime(other)
                    other_end = _end_datetime(other)
                    if other_start is None or other_end is None:
                        continue
                    if _same_or_overlapping(candidate_start, candidate_end, other_start, other_end):
                        if other_end > candidate_start:
                            candidate_start = other_end
                            changed = True
                            break
            if _coach_is_free(termin, candidate_start, candidate_start + duration, coach_reference_bookings):
                candidates.append((candidate_start, room))

        if not candidates:
            raise RuntimeError(
                f"Kein konfliktfreier Raum-Zeitslot für {getattr(termin, 'teilnehmer', 'unbekannt')} "
                f"am {start.strftime('%d.%m.%Y %H:%M')}, ohne den eigenen Coach zu überbuchen."
            )

        earliest_start = min(candidate[0] for candidate in candidates)
        earliest_rooms = [room for candidate, room in candidates if candidate == earliest_start]
        chosen_room = random.choice(earliest_rooms)
        new_end = earliest_start + duration

        _set_times(termin, earliest_start, new_end)
        termin.ort = chosen_room

    return new_appointments
