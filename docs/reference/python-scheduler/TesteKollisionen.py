import datetime as dt
from calendar import calendar
from typing import List, Tuple

from Backend.MyCalendarData import CoachingTermin
from Backend.models import CoachingTermineAmGleichenTag


# ----------------------------------
# Hilfsfunktionen
# ----------------------------------

def add_months(d: dt.date, months: int) -> dt.date:
    # robust für Monatsende (z. B. 31.01. + 1 Monat -> 29.02./28.02.)
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    last_day = calendar.monthrange(y, m)[1]
    return dt.date(y, m, min(d.day, last_day))

def _t(hhmm: str) -> dt.time:
    h, m = map(int, hhmm.split(":"))
    return dt.time(h, m)

def _mk_termin(datum: dt.date, start: str, ende: str, ci: int, ti: int) -> "CoachingTermin":
    """
    Erzeugt einen CoachingTermin; Start/Ende werden explizit gesetzt, damit wir
    unabhängig von UE/Pause testen können.
    """
    ct = CoachingTermin(
        coach_vorname=f"Coach{ci}", coach_nachname="",
        teilnehmer_vorname=f"T{ti}", teilnehmer_nachname="",
        datum=datum, uhrzeit_start=None, ue=0, gesamt_ue=0
    )
    ct.uhrzeit_start = _t(start)
    ct.uhrzeit_ende  = _t(ende)
    return ct

def _fmt_segments(segments: List[Tuple[str, str, int]]) -> List[str]:
    return [f"{s}–{e} ({d} Min)" for (s, e, d) in segments]

def _fmt_pairs_and_durations(pairs: List[Tuple[str, str]], durations: List[int]) -> List[str]:
    return [f"{s}–{e} ({d} Min)" for (s, e), d in zip(pairs, durations)]

def _print_list(title: str, lines: List[str]):
    print(title)
    if not lines:
        print("  ∅")
    else:
        for ln in lines:
            print("  " + ln)

# ----------------------------------
# Testfunktion
# ----------------------------------
# TODO 18 08 2025 - grafische visualisierung in excel testdatei übernehmen und prüfen ob testwerte funktionieren (beginn mit gleicher zeiler ende bis einschließlich nächster zeile).

def test_coachingtermine_kollisionen_verbose():
    """
    Datensatz (Tagesfenster 09:00–17:00):
        A: 09:30–12:00
        B: 10:00–13:30
        C: 11:00–15:00
        D: 12:30–16:00
        E: 11:30–12:30    # erzeugt kurz 4-fach-Overlap (11:30–12:00)

    Überlappungs-Stufen, theoretisch:
        k=0: [09:00–09:30], [16:00–17:00]
        k=1: [09:30–10:00], [15:00–16:00]
        k=2: [10:00–11:00], [13:30–15:00]
        k=3: [11:00–11:30], [12:00–13:30]
        k=4: [11:30–12:00]
    """

    # --- Testdaten aufbauen ---
    datum = dt.date(2025, 1, 1)
    limit_start = dt.datetime.combine(datum, _t("09:00"))
    limit_ende  = dt.datetime.combine(datum, _t("17:00"))

    A = _mk_termin(datum, "09:30", "12:00", 1, 1)
    B = _mk_termin(datum, "10:00", "13:30", 1, 2)
    C = _mk_termin(datum, "11:00", "15:00", 1, 3)
    D = _mk_termin(datum, "12:30", "16:00", 1, 4)
    E = _mk_termin(datum, "11:30", "12:30", 1, 5)

    tag = CoachingTermineAmGleichenTag(A, limit_start, limit_ende)
    for t in [B, C, D, E]:
        tag.add_if_same_day(t)

    # --- Erwartungswerte ---
    expected_pairs_by_k = {
        0: [("09:00","09:30"), ("16:00","17:00")],
        1: [("09:30","10:00"), ("15:00","16:00")],
        2: [("10:00","11:00"), ("13:30","15:00")],
        3: [("11:00","11:30"), ("12:00","13:30")],
    }
    expected_durations_by_k = {
        0: [30, 60],
        1: [30, 60],
        2: [60, 90],
        3: [30, 90],
    }

    print("\n==============================")
    print(" Test: Kollisionen (k = 0..3) ")
    print("==============================\n")

    # --- k = 0..3 drucken ---
    for k in [0, 1, 2, 3]:
        tag.kollision = k
        tag.set_freie_zeitraeume()

        got_pairs: List[Tuple[str, str]] = [(s, e) for (s, e, _) in tag.freie_zeitraueme_mit_minuten]
        got_durations: List[int] = [d for (_, _, d) in tag.freie_zeitraueme_mit_minuten]
        got_lines = _fmt_pairs_and_durations(got_pairs, got_durations)

        exp_pairs = expected_pairs_by_k[k]
        exp_durations = expected_durations_by_k[k]
        exp_lines = _fmt_pairs_and_durations(exp_pairs, exp_durations)

        print(f"=== k = {k} ===")
        _print_list("Erwartet:", exp_lines)
        _print_list("Bekommen:", got_lines)

        ok = (got_pairs == exp_pairs) and (got_durations == exp_durations)
        print("Ergebnis:", "PASS ✅" if ok else "FAIL ❌")
        print()

        # Auch (k-1) und (k+1) zeigen (falls k>0)
        if k > 0:
            # k-1
            tag.kollision = k - 1
            tag.set_freie_zeitraeume()
            kminus = _fmt_segments(tag.freie_zeitraueme_mit_minuten)
            _print_list(f"Zusatz-Check: k-1 = {k-1} (sollte existieren)", kminus)

            # k+1
            tag.kollision = k + 1
            tag.set_freie_zeitraeume()
            kplus = _fmt_segments(tag.freie_zeitraueme_mit_minuten)
            _print_list(f"Zusatz-Check: k+1 = {k+1} (sollte existieren)", kplus)
            print()

    print("Fertig. Manuelle Sichtprüfung oben.\n")

# Optionaler Direktrun
if __name__ == "__main__":
    test_coachingtermine_kollisionen_verbose()
