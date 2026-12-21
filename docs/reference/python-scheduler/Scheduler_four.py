"""
Berechnet aus einer liste an possible_coaching_days und weiterer Bedingungen (mit Variablenwerten
den erstbesten coaching plan der gefunden wird

Algorithmus:
Berechne für jede Woche die maximale anzahl an UE die Durchgeführt werden können
Wenn max_anzahl_ue < gesamt_ue dann return []
Sonst weiter mit planungsalgorithmus

Tiefensuche mit max Termine pro Woche absteigend bis
"""
import math

import constants
from Backend.models import CoachingTermin, to_date, fmt_date, _date_of, _date_key
from typing import Dict, Iterable

from Backend.DateCalculation import Day
from Backend.models import CoachingTermineAmGleichenTag

"""
Voraussetzungen:

"""

"""
Scheduling algorithmus ab 04 09 2025
"""

# hilfsunktionen

from typing import List, Tuple, Any
import datetime as dt
from functools import partial, reduce
from math import inf

# ── Backtracking-Planer: Wochenweise, mit deinen next_* Subset-Funktionen ──
from typing import Sequence, Callable, List, Tuple, Any, Optional
from Backend.SubsetBacktracking import next_ordered_subset_reverse, next_ordered_subset  # deine Datei

PlanEntry = Tuple[Any, ...]  # z.B. ("30.12.2025","09:00","17:00",5) – was immer dein eval_subset liefert

# planungsalgo hilfsunktionen start
# planungsalgo hilfsunktionen end


# 09 09 2025 planungsalgo start
# ---- Hilfs-Typ für die Ausgabe: (Datum "DD.MM.YYYY", Start "HH:MM", Ende "HH:MM", UE) ----
# def _date_key(date_str: str):
#     """'DD.MM.YYYY' -> datetime-Objekt (nur fürs Sortieren)."""
#     return dt.datetime.strptime(date_str, "%d.%m.%Y")

def _time_key(hhmm: str) -> int:
    """'HH:MM' -> Minuten seit 00:00 (numerische Sortierung)."""
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m

def _is_partial_first_week(items_week1: List[Any]) -> bool:
    """
    True, wenn der früheste Tag in Woche 1 NICHT 'Montag' ist.
    Wir nehmen den tatsächlich frühesten Tag (nach Datum), nicht nur die Listenreihenfolge.
    """
    if not items_week1:
        # leere Woche -> formal nicht partiell, aber spielt praktisch keine Rolle
        return False

    # frühesten Tag der Woche 1 bestimmen
    earliest = min(items_week1, key=lambda obj: _date_key(obj.datum))

    # bevorzugt 'wochentag' verwenden (deutscher Name), sonst aus Datum berechnen
    if hasattr(earliest, "wochentag") and isinstance(earliest.wochentag, str):
        return earliest.wochentag != "Montag"

    weekday_num = _date_key(earliest.datum).weekday()  # Mo=0, So=6
    return weekday_num != 0

def str_to_min(hhmm: str) -> int:
    """'HH:MM' -> Minuten seit 00:00."""
    teile = hhmm.split(":")
    stunden = int(teile[0])
    minuten = int(teile[1])
    return stunden * 60 + minuten

def min_to_str(x: int) -> str:
    """Minuten seit 00:00 -> 'HH:MM' (ohne 24h-Normalisierung)."""
    stunden = x // 60
    minuten = x % 60
    return f"{stunden:02d}:{minuten:02d}"

def ue_to_min(ue: int) -> int:
    if ue < 5:
        return ue * 45

    return (ue * 45) + 15


def min_to_ue(minuten: int) -> int:
    """
    Inverse zu _ue_to_min:
      - Für <5 UE:   minuten = ue * 45
      - Für ≥5 UE:   minuten = ue * 45 + 15
    Liefert die nächstkleinere ganze UE-Zahl (floor).
    """
    schwelle_5ue = ue_to_min(5)              # = 5*45 + 15 = 240
    if minuten >= schwelle_5ue:
        ue = (minuten - 15) // 45
    else:
        ue = minuten // 45
    return int(ue)

def sort_key_by_max_freie_minuten(d):
    # Day: wie unendlich viele freie Minuten behandeln (soll maximal groß sein)
    if isinstance(d, Day):
        return (1, inf)  # (Primärschlüssel: Day zuerst), (Sekundär: egal)
    # CoachingTermineAmGleichenTag: echten Integer vergleichen
    minuten = getattr(d, "max_freie_minuten", None)
    if not isinstance(minuten, int):
        minuten = -1  # defensive: unbekannt/None ganz nach unten
    return (0, minuten)

PlanTuple = Tuple[str, str, str, int]
# 09 09 2025 planungsalgo end




def _cap_ue_for(obj, ue_max: int) -> int:
    """
    Maximal mögliche UE an 'obj' (durch freie Minuten begrenzt, aber nie > ue_max).
    Erwartung: obj.max_freie_minuten_non_strict ist ein int (bereits von dir garantiert).
    """
    if not hasattr(obj, "max_freie_minuten_non_strict"):
        raise AttributeError(f"{type(obj).__name__} fehlt 'max_freie_minuten_non_strict'")
    mins = obj.max_freie_minuten_non_strict
    if not isinstance(mins, int):
        raise TypeError(
            f"{type(obj).__name__}.max_freie_minuten_non_strict muss int sein, ist {type(mins).__name__}")

    ue_cap = min_to_ue(mins)  # volle UE, durch Minuten bestimmt
    if ue_cap > ue_max:
        ue_cap = ue_max  # nicht über das Tageslimit gehen
    return ue_cap  # (du garantierst bereits: ue_cap >= ue_min)


# <-- Ermittelt die kapazitären UE dieses Objekts und validiert die Annahmen strikt.
def _date_of_0(obj) -> str:
    """
    Liefert das Datum im Format 'DD.MM.YYYY'.
    Erwartung: obj.datum existiert und ist ein 10-stelliger String.
    """
    if not hasattr(obj, "datum"):
        raise AttributeError(f"{type(obj).__name__} fehlt 'datum'")
    d = obj.datum
    if not (isinstance(d, str) and len(d) == 10 and d[2] == "." and d[5] == "."):
        raise ValueError(f"{type(obj).__name__}.datum hat kein Format 'DD.MM.YYYY': {d!r}")
    return d


# <-- Holt Datum streng validiert aus dem Objekt.

# def _date_of(obj) -> str:
#     """
#     Erwartung: obj.datum ist 'DD.MM.YYYY'.
#     (Wir validieren das Format minimal für gute Fehlermeldungen.)
#     """
#     if not hasattr(obj, "datum"):
#         raise AttributeError(f"{type(obj).__name__} fehlt 'datum'")
#     d = obj.datum
#     # Validierung (knapp, aber hilfreich)
#     _ = _date_key(d)
#     return d


# def _date_of(obj: Any) -> str:
#     """
#     Liefert das Datum des Objekts als 'TT.MM.JJJJ'.
#     Unterstützt:
#       - Objekte mit Attribut .datum (date oder String)
#       - direkt dt.date
#       - direkt 'TT.MM.JJJJ'-String
#     """
#     if hasattr(obj, "datum"):
#         return fmt_date(to_date(obj.datum))
#     if isinstance(obj, dt.date):
#         return fmt_date(obj)
#     if isinstance(obj, str):
#         # Validieren, dann unverändert zurückgeben
#         _ = to_date(obj)
#         return obj
#     raise TypeError(f"Cannot extract date from object of type {type(obj)!r}")



def _best_slot_for_ctagt(ct, need_min: int):
    """
    Für CoachingTermineAmGleichenTag:
    wähle das erste freie Zeitfenster (start, ende, minuten) mit minuten >= need_min
    und setze 'ende' exakt auf start + need_min.
    Erwartung: ct.freie_zeitraueme_mit_minuten_non_strict ist List[Tuple[str,str,int]].
    """
    fenster = ct.freie_zeitraueme_mit_minuten_non_strict or []
    for (start, _ende_ignoriert, minutes) in fenster:
        if int(minutes) >= need_min:
            start_min = _time_key(start)
            ende_min = start_min + need_min
            return start, f"{ende_min // 60:02d}:{ende_min % 60:02d}"
    return None


def _best_slot_for_ctagt_0(ct: Any, need_min: int) -> Tuple[str, str] | None:
    """
    Für CoachingTermineAmGleichenTag: frühestes passendes freies Zeitfenster (>= need_min) wählen.
    Erwartetes Feld: freie_zeitraueme_mit_minuten_non_strict = [(start, ende, minuten), ...]
    """
    fenster = getattr(ct, "freie_zeitraueme_mit_minuten_non_strict", []) or []
    for (start, ende, minutes) in fenster:
        if int(minutes) >= need_min:
            start_min = str_to_min(start)
            ende_min = start_min + need_min
            return start, min_to_str(ende_min)
    return None


# <-- (A) wählt bei CTAGT das erste passende freie Zeitfenster, sonst None.

# ##########################################

# ========= Hauptfunktion: Greedy füllen, dann in 1-UE-Schritten kürzen =========







def plan_backtracking_wochenweise(
    *,
    max_wochen: int,
    ue_gesamt: int,
    min_termine_pro_woche: int,
    max_termine_pro_woche: int,
    week_slice: Callable[[int], Sequence[Any]],                  # Woche -> Liste der Tage/Objekte in Zielreihenfolge
    upper_bound_from_week: Callable[[int], int],                 # UB ab Woche w (für Pruning)
    eval_subset: Callable[[Sequence[Any], int], Tuple[List[PlanEntry], int]],
    reverse: bool = True,                                        # True -> next_ordered_subset_reverse, sonst forward
    allow_skip_week: bool = False,                               # i.d.R. False: keine Woche überspringen
    trace: bool = False,
) -> Tuple[List[PlanEntry], Optional[str]]:
    """
    Liefert (plan, None) bei Erfolg, andernfalls ([], Fehlermeldung).
    Backtracking über Wochen 1..max_wochen; pro Woche werden Teilmengen der Größe k in [min_k..max_k]
    mit deinen next_* Funktionen *schrittweise* generiert und getestet.
    """

    next_subset_fn = next_ordered_subset_reverse if reverse else next_ordered_subset

    def log(depth: int, *args):
        if trace:
            print(("  " * depth) + " ".join(str(a) for a in args))

    def iter_subsets(wochenliste: Sequence[Any]):
        """
        Erzeugt alle Teilmengen der aktuellen Woche in der gewünschten Reihenfolge/Größenordnung.
        Nutzt *deine* next_* API korrekt:
          - (None, "...") = invalid (z.B. min_k > len) → abbrechen
          - ([], "no next element") = erschöpft → abbrechen
          - (tuple(...), "") = nächste gültige Teilmenge
        """
        prev = None
        while True:
            subset, msg = next_subset_fn(wochenliste, min_termine_pro_woche, max_termine_pro_woche, prev)
            if subset is None:
                # unmögliche Parameter (z.B. Woche zu klein) → in diesem Ast abbrechen
                log(0, f"[iter_subsets] INVALID: {msg}")
                return
            if subset == []:
                # erschöpft
                return
            prev = subset
            yield subset

    def dfs(week: int, acc_ue: int, acc_plan: List[PlanEntry], depth: int) -> Optional[List[PlanEntry]]:
        log(depth, f"→ W{week} | acc={acc_ue} / ziel={ue_gesamt}")

        # Ziel erreicht?
        if acc_ue >= ue_gesamt:
            log(depth, "✔ Ziel erreicht")
            return acc_plan

        # Keine Wochen mehr?
        if week > max_wochen:
            log(depth, "✖ Keine Wochen mehr")
            return None

        # Pruning mit Upper Bound ab dieser Woche
        ub = upper_bound_from_week(week)
        if acc_ue + ub < ue_gesamt:
            log(depth, f"⚠ PRUNE: acc={acc_ue} + UB_ab_W{week}={ub} < ziel={ue_gesamt}")
            return None

        wochenliste = week_slice(week)

        # Wenn diese Woche *prinzipiell* zu klein ist, kann dieser Ast (ohne Skip) nichts liefern
        if len(wochenliste) < min_termine_pro_woche:
            log(depth, f"↪ W{week} hat nur {len(wochenliste)} (< min_k={min_termine_pro_woche})")
            if allow_skip_week:
                return dfs(week + 1, acc_ue, acc_plan, depth + 1)
            else:
                return None

        # Probiere alle Teilmengen dieser Woche in der gewünschten Reihenfolge
        for subset in iter_subsets(wochenliste):
            log(depth, f"  • subset (|W{week}|={len(wochenliste)}, size={len(subset)}): {subset}")

            rest = ue_gesamt - acc_ue
            entries, plus = eval_subset(subset, rest)  # ← deine Bewertungslogik (muss Constraints prüfen!)

            # Mindestanzahl/Nullgewinn filtern (eval_subset darf intern bereits Tage aussieben)
            if len(entries) < min_termine_pro_woche:
                log(depth, f"    ↪ zu wenige Einträge ({len(entries)} < min_k) → weiter")
                continue
            if plus <= 0:
                log(depth, "    ↪ plus=0 → weiter")
                continue

            # Tiefer gehen
            res = dfs(week + 1, acc_ue + plus, acc_plan + entries, depth + 1)
            if res is not None:
                return res

        # Optional: Woche ganz überspringen (streng: False)
        if allow_skip_week:
            log(depth, f"  • SKIP W{week}")
            return dfs(week + 1, acc_ue, acc_plan, depth + 1)

        log(depth, f"← BACKTRACK aus W{week}")
        return None

    plan = dfs(1, 0, [], 0)
    if plan is not None:
        return plan, None
    return [], "Fehler im Algorithmus: es wurde kein gültiger Plan gefunden."





# ##################### TestBereich unten  (kann später gelöscht werden)

def teste_hilfsunktionen():
    s = "23:23"
    in_minuten = str_to_min(s)
    print(f"{s} in min: {in_minuten}")
    print(f"{in_minuten} in uhrzeit: {min_to_str(in_minuten)}")

def _get_relative_wochen_dict(possible_coaching_days: List[Any]) -> dict[int, int]:
    """
    Baut ein Dict {relative_woche: start_index} für die sortierte Liste.
    """
    wochen_indices_dict: dict[int, int] = {}

    for i, day in enumerate(possible_coaching_days):
        rel = day.relative_woche
        # wenn diese relative_woche noch nicht im Dict ist -> ersten Index merken
        if rel not in wochen_indices_dict:
            wochen_indices_dict[rel] = i

    return wochen_indices_dict


def get_week_ue_information(index_relative_woche_start,
                            index_relative_woche_ende_exkl,
                            ue_max,
                            ue_min,
                            min_termine_pro_woche,
                            max_termine_pro_woche,
                            possible_coaching_days) -> Tuple[int, int]:
    wochenliste = possible_coaching_days[index_relative_woche_start:index_relative_woche_ende_exkl]
    # Day-Objekte zuerst, sonst nach freien Minuten absteigend
    wochenliste.sort(key=sort_key_by_max_freie_minuten)

    max_days_in_woche = 0
    max_ue_in_woche = 0

    for d in wochenliste:
        if max_days_in_woche >= max_termine_pro_woche:
            break

        if isinstance(d, Day):
            # ganzer freier Tag => ue_max (sofern ≥ ue_min, das ist hier immer true, weil ue_max ≥ ue_min)
            if ue_max >= ue_min:
                max_ue_in_woche += ue_max
                max_days_in_woche += 1

        elif isinstance(d, CoachingTermineAmGleichenTag):
            freie_min = getattr(d, "max_freie_minuten_non_strict", 0)
            if freie_min <= 0:
                continue
            # wie viele UE passen hinein?
            ue_tag = min(ue_max, min_to_ue(freie_min))
            if ue_tag >= ue_min:
                max_ue_in_woche += ue_tag
                max_days_in_woche += 1

    # Sicherheits-Clip: UE kann nie größer werden als ue_max * max_termine_pro_woche

    max_termine_pro_woche = min(max_days_in_woche, max_termine_pro_woche)
    max_ue_in_woche = min(max_ue_in_woche, ue_max * max_termine_pro_woche)

    return max_days_in_woche, max_ue_in_woche

# ========= 4) plan_greedy_then_trim (neu: prefer_breadth; Datum robust) =========
def plan_greedy_then_trim(
    *,
    nummerierte_wochen: Dict[int, List[Any]],   # {relative_woche: [Day|CTAGT]}
    ue_gesamt: int,
    ue_min: int,
    ue_max: int,
    min_termine_pro_woche: int,
    max_termine_pro_woche: int,
    uhrzeit_start: str,
    uhrzeit_ende: str,
    prefer_breadth: bool = True,  # True = „Breitensuche“ (viele Termine früh), False = „Tiefensuche“
) -> Tuple[List[Tuple[str, str, str, int]], str]:
    """
    Strategie:
      (1) Wochenweise Tage nehmen:
            prefer_breadth=True  → bis max_termine_pro_woche
            prefer_breadth=False → nur Mindestanzahl (mit Sonderfällen)
          Jeder Tag zunächst mit maximal möglichen UE (<= ue_max).
      (2) Falls Summe > Ziel: von hinten in 1-UE-Schritten reduzieren (nie < ue_min).
      (3) Ausgabe als Liste (datum 'TT.MM.JJJJ', start, ende, ue), sortiert nach Datum+Start.
    """
    plan_raw: List[Tuple[Any, int]] = []
    total_ue: int = 0

    weeks_sorted: List[int] = sorted(nummerierte_wochen.keys())
    if not weeks_sorted:
        return [], "Keine Wochen vorhanden."

    first_week_key: int = weeks_sorted[0]
    last_week_key: int  = weeks_sorted[-1]

    first_week_items = nummerierte_wochen.get(first_week_key, [])
    first_is_partial = _is_partial_first_week(first_week_items)

    day_window_minutes = _time_key(uhrzeit_ende) - _time_key(uhrzeit_start)

    for w in weeks_sorted:
        items = nummerierte_wochen.get(w, [])
        if not items:
            continue

        # Mindestanzahl Termine diese Woche
        if w == last_week_key:
            min_k_this_week = 1
        else:
            min_k_this_week = 1 if (w == first_week_key and first_is_partial) else min_termine_pro_woche

        taken_in_week = 0

        # (B1) Auswahl je nach Strategie
        limit_in_week = max_termine_pro_woche if prefer_breadth else min_k_this_week
        for obj in items:
            if taken_in_week >= limit_in_week:
                break

            ue_cap = _cap_ue_for(obj, ue_max)  # eigene Implementierung
            ue_for_this = ue_cap

            if type(obj).__name__ == "Day":
                need_min = ue_to_min(ue_for_this)  # eigene Implementierung
                if need_min > day_window_minutes:
                    ue_for_this = min_to_ue(day_window_minutes)  # eigene Implementierung

            plan_raw.append((obj, ue_for_this))
            total_ue += ue_for_this
            taken_in_week += 1

        # (B2) Falls nicht letzte Woche und Mindestanzahl noch nicht erreicht → auffüllen
        if w != last_week_key and taken_in_week < min_k_this_week:
            for obj in items[taken_in_week:]:
                if taken_in_week >= min_k_this_week:
                    break

                ue_cap = _cap_ue_for(obj, ue_max)
                ue_for_this = ue_cap

                if type(obj).__name__ == "Day":
                    need_min = ue_to_min(ue_for_this)
                    if need_min > day_window_minutes:
                        ue_for_this = min_to_ue(day_window_minutes)

                plan_raw.append((obj, ue_for_this))
                total_ue += ue_for_this
                taken_in_week += 1

        if total_ue >= ue_gesamt:
            break

    if total_ue < ue_gesamt:
        return [], "Nicht genug Termine/UE verfügbar (greedy Auswahl)."

    # Overshoot in 1-UE-Schritten reduzieren
    overshoot = total_ue - ue_gesamt
    if overshoot > 0:
        i = len(plan_raw) - 1
        while overshoot > 0 and i >= 0:
            obj, ue_now = plan_raw[i]
            can_drop = (ue_now == ue_max) and (ue_max - 1 >= ue_min)
            if can_drop:
                plan_raw[i] = (obj, ue_now - 1)
                overshoot -= 1
            else:
                i -= 1

    if overshoot > 0:
        i = len(plan_raw) - 1
        while overshoot > 0 and i >= 0:
            obj, ue_now = plan_raw[i]
            if ue_now > ue_min:
                plan_raw[i] = (obj, ue_now - 1)
                overshoot -= 1
            else:
                i -= 1

    if overshoot > 0:
        return [], "Overshoot konnte nicht vollständig reduziert werden (fehlender Spielraum)."

    # (D) In (datum_str, start, ende, ue) umwandeln – Datum robust
    result: List[Tuple[str, str, str, int]] = []
    for obj, ue_now in plan_raw:
        need_min = ue_to_min(ue_now)

        if type(obj).__name__ == "Day":
            start_min = _time_key(uhrzeit_start)
            ende_min  = start_min + need_min
            result.append((_date_of(obj), uhrzeit_start, f"{ende_min // 60:02d}:{ende_min % 60:02d}", ue_now))
        else:
            slot = _best_slot_for_ctagt(obj, need_min)
            if slot is None:
                start_min = _time_key(uhrzeit_start)
                ende_min  = start_min + need_min
                result.append((_date_of(obj), uhrzeit_start, f"{ende_min // 60:02d}:{ende_min % 60:02d}", ue_now))
            else:
                start, ende = slot
                result.append((_date_of(obj), start, ende, ue_now))

    # Sortierung nach Datum + Start (Datum wird sicher geparst)
    result.sort(key=lambda t: (_date_key(t[0]), _time_key(t[1])))

    return result, ""


# ========= Terminanzahl-/UE-Verteilungslogik =========
def _build_target_week_counts(
    nummerierte_wochen: Dict[int, List[Any]],
    min_termine_pro_woche: int,
    max_termine_pro_woche: int,
    ziel_termine: Optional[int] = None,
) -> Tuple[Optional[Dict[int, int]], str]:
    """
    Erzeugt die gewünschte Terminanzahl je relativer Woche.

    - Wenn ziel_termine gesetzt ist, sind genau so viele Termine erlaubt.
      Ausgangspunkt ist die Wochen-Mindestanzahl; zusätzliche Termine werden
      von hinten (letzte Woche -> erste Woche) bis zum Wochenmaximum verteilt.
    - Ohne ziel_termine wird zunächst jede Woche mit der Mindestanzahl gefüllt.
      Zusätzliche Termine werden später bedarfsgesteuert von hinten ergänzt.
    """
    if min_termine_pro_woche <= 0 or max_termine_pro_woche < min_termine_pro_woche:
        return None, "Ungültiger Bereich für 'Termine pro Woche'."

    weeks = sorted(nummerierte_wochen)
    if not weeks:
        return None, "Keine Wochen vorhanden."

    counts: Dict[int, int] = {}
    for w in weeks:
        available = len(nummerierte_wochen.get(w, []))
        if available < min_termine_pro_woche:
            return None, (
                f"Woche {w} hat nur {available} verfügbare Coaching-Tage, "
                f"benötigt werden mindestens {min_termine_pro_woche}."
            )
        counts[w] = min_termine_pro_woche

    if ziel_termine is None:
        return counts, ""

    if ziel_termine <= 0:
        return None, "'Anzahl Termine' muss größer als 0 sein."

    min_total = sum(counts.values())
    max_total = sum(min(max_termine_pro_woche, len(nummerierte_wochen[w])) for w in weeks)

    if ziel_termine < min_total:
        return None, (
            f"'Anzahl Termine'={ziel_termine} ist kleiner als die notwendige "
            f"Mindestanzahl von {min_total} Terminen im Zeitraum."
        )
    if ziel_termine > max_total:
        return None, (
            f"'Anzahl Termine'={ziel_termine} kann im Zeitraum nicht erreicht werden. "
            f"Maximal möglich sind {max_total} Termine bei der Vorgabe "
            f"{min_termine_pro_woche}-{max_termine_pro_woche} Termine/Woche."
        )

    remaining = ziel_termine - min_total
    for w in reversed(weeks):
        room = min(max_termine_pro_woche, len(nummerierte_wochen[w])) - counts[w]
        add = min(room, remaining)
        counts[w] += add
        remaining -= add
        if remaining == 0:
            break

    return counts, ""


def _balanced_exact_ue_allocation(
    anzahl_termine: int,
    gesamt_ue: int,
    normale_ue: int,
    ue_min: int,
) -> Tuple[Optional[List[int]], str]:
    """
    Verteilt Gesamt-UE auf eine FESTE Anzahl Termine.

    Normalfall: jeder Termin bekommt 'normale_ue'.
    - Unterdeckung wird von hinten reduziert, nicht unter ue_min.
    - Überschuss wird als Rest-UE von hinten verteilt.

    Für den ausdrücklich gewünschten Restfall gilt eine kleine, kontrollierte
    Sonderregel: 1, 2 oder 3 Rest-UE werden als +1 auf die letzten 1, 2 bzw. 3
    Termine verteilt. Ab 4 Rest-UE werden Zweierpakete verwendet, z.B. 4 ->
    +2 auf die letzten zwei Termine. Dadurch bleibt die Verteilung möglichst
    gleichmäßig und der Rest landet am Ende des Zeitraums.
    """
    if anzahl_termine <= 0:
        return None, "Die Anzahl der Termine muss größer als 0 sein."
    if normale_ue <= 0 or ue_min <= 0 or ue_min > normale_ue:
        return None, "Ungültige UE-Grenzen."

    base_total = anzahl_termine * normale_ue
    result = [normale_ue] * anzahl_termine
    delta = gesamt_ue - base_total

    # Gesamt-UE liegt unter der normalen Summe: von hinten kürzen.
    if delta < 0:
        to_remove = -delta
        for i in range(anzahl_termine - 1, -1, -1):
            reducible = result[i] - ue_min
            if reducible <= 0:
                continue
            cut = min(reducible, to_remove)
            result[i] -= cut
            to_remove -= cut
            if to_remove == 0:
                break
        if to_remove:
            return None, (
                f"{gesamt_ue} UE können mit genau {anzahl_termine} Terminen "
                f"nicht erreicht werden, ohne unter {ue_min} UE pro Termin zu fallen."
            )
        return result, ""

    if delta == 0:
        return result, ""

    # Gewünschte Restverteilung: zunächst +1 je letzter Termin; ab 4 Rest-UE
    # möglichst in +2-Paketen, damit 4 -> 2+2, 5 -> 2+2+1 usw. entsteht.
    remaining = delta
    i = anzahl_termine - 1
    if remaining <= 3:
        while remaining > 0:
            result[i] += 1
            remaining -= 1
            i -= 1
    else:
        slots = (remaining + 1) // 2  # ceil(remaining / 2)
        if slots > anzahl_termine:
            return None, (
                f"Die Restmenge von {delta} UE ist mit genau {anzahl_termine} "
                f"Terminen nicht sinnvoll verteilbar."
            )
        for j in range(slots):
            add = 2 if remaining >= 2 else 1
            result[anzahl_termine - 1 - j] += add
            remaining -= add

    if remaining != 0 or sum(result) != gesamt_ue:
        return None, "Die Gesamt-UE konnten nicht exakt verteilt werden."

    return result, ""


def _make_plan_from_week_counts(
    *,
    nummerierte_wochen: Dict[int, List[Any]],
    week_counts: Dict[int, int],
    ue_values: List[int],
    uhrzeit_start: str,
    uhrzeit_ende: str,
) -> Tuple[List[Tuple[str, str, str, int]], str]:
    """Baut den finalen Plan aus Wochenanzahlen und einer bereits festgelegten UE-Liste."""
    selected: List[Any] = []
    for w in sorted(week_counts):
        items = list(nummerierte_wochen.get(w, []))
        k = week_counts[w]
        if len(items) < k:
            return [], f"Woche {w} hat nicht genug verfügbare Tage für {k} Termine."
        selected.extend(items[:k])

    if len(selected) != len(ue_values):
        return [], (
            f"Interner Planungsfehler: {len(selected)} Termine ausgewählt, "
            f"aber {len(ue_values)} UE-Werte vorhanden."
        )

    # Chronologisch koppeln: höhere Rest-UE bleiben dadurch tatsächlich am Ende.
    selected = sorted(selected, key=lambda x: (_date_key(x), _time_key(uhrzeit_start)))
    ue_values = list(ue_values)

    result: List[Tuple[str, str, str, int]] = []
    day_window_minutes = _time_key(uhrzeit_ende) - _time_key(uhrzeit_start)

    for obj, ue_now in zip(selected, ue_values):
        need_min = ue_to_min(ue_now)
        if need_min > day_window_minutes:
            return [], (
                f"{ue_now} UE passen nicht in das tägliche Zeitfenster "
                f"{uhrzeit_start}-{uhrzeit_ende}."
            )

        if type(obj).__name__ == "Day":
            start_min = _time_key(uhrzeit_start)
            ende_min = start_min + need_min
            result.append((_date_of(obj), uhrzeit_start,
                           f"{ende_min // 60:02d}:{ende_min % 60:02d}", ue_now))
        else:
            slot = _best_slot_for_ctagt(obj, need_min)
            if slot is None:
                return [], (
                    f"Am { _date_of(obj) } ist kein freies Zeitfenster für "
                    f"{ue_now} UE verfügbar."
                )
            start, ende = slot
            result.append((_date_of(obj), start, ende, ue_now))

    result.sort(key=lambda t: (_date_key(t[0]), _time_key(t[1])))
    return result, ""


def plan_with_termin_logic(
    *,
    nummerierte_wochen: Dict[int, List[Any]],
    ue_gesamt: int,
    ue_min: int,
    ue_max: int,
    min_termine_pro_woche: int,
    max_termine_pro_woche: int,
    uhrzeit_start: str,
    uhrzeit_ende: str,
    anzahl_termine: Optional[int] = None,
) -> Tuple[List[Tuple[str, str, str, int]], str]:
    """
    Neue flexible Terminlogik.

    1) Anzahl Termine angegeben:
       exakt diese Anzahl; Wochen werden zuerst mit dem Minimum belegt und
       Zusatztermine von hinten bis zum Wochenmaximum verteilt. Die UE werden
       danach exakt auf diese Termine verteilt.

    2) Anzahl Termine leer:
       jede Woche startet mit dem Wochenminimum. Wenn noch UE fehlen, werden
       Zusatztermine von der letzten Woche rückwärts bis zum Wochenmaximum
       ergänzt. Der letzte zusätzliche Termin kann die verbleibende UE tragen.
    """
    counts, msg = _build_target_week_counts(
        nummerierte_wochen,
        min_termine_pro_woche,
        max_termine_pro_woche,
        anzahl_termine,
    )
    if counts is None:
        return [], msg

    total_terms = sum(counts.values())
    normal_ue = ue_max

    if anzahl_termine is not None:
        ue_values, msg = _balanced_exact_ue_allocation(
            total_terms, ue_gesamt, normal_ue, ue_min
        )
        if ue_values is None:
            return [], msg
        return _make_plan_from_week_counts(
            nummerierte_wochen=nummerierte_wochen,
            week_counts=counts,
            ue_values=ue_values,
            uhrzeit_start=uhrzeit_start,
            uhrzeit_ende=uhrzeit_ende,
        )

    # Ohne feste Terminzahl: Minimum je Woche zuerst mit normaler UE.
    # Wenn die Mindestbelegung bereits genügt, wird der letzte Termin gekürzt.
    ue_values = [normal_ue] * total_terms
    current_ue = sum(ue_values)
    if current_ue >= ue_gesamt:
        overshoot = current_ue - ue_gesamt
        for i in range(len(ue_values) - 1, -1, -1):
            reducible = ue_values[i] - ue_min
            if reducible <= 0:
                continue
            cut = min(reducible, overshoot)
            ue_values[i] -= cut
            overshoot -= cut
            if overshoot == 0:
                break
        if overshoot:
            return [], "Gesamt-UE können mit der Mindestanzahl Termine nicht exakt erreicht werden."
        return _make_plan_from_week_counts(
            nummerierte_wochen=nummerierte_wochen,
            week_counts=counts,
            ue_values=ue_values,
            uhrzeit_start=uhrzeit_start,
            uhrzeit_ende=uhrzeit_ende,
        )

    remaining_ue = ue_gesamt - current_ue
    weeks = sorted(counts)

    # Zusätzliche Termine immer von hinten einfügen. Ein zusätzlicher Termin
    # bekommt zunächst die normale UE-Menge (ue_max). Dadurch entspricht z.B.
    # 160 UE / 10 Wochen / 3-4 / 5 exakt 3,...,3,4,4 Termine.
    for w in reversed(weeks):
        available = len(nummerierte_wochen[w])
        room = min(max_termine_pro_woche, available) - counts[w]
        while room > 0 and remaining_ue > 0:
            counts[w] += 1
            ue_for_new = min(normal_ue, remaining_ue)
            if ue_for_new < ue_min:
                # Zu kleiner Rest: versuche den Rest gleichmäßig auf die letzten
                # bestehenden Termine zu verteilen, statt einen zu kleinen Termin
                # zu erzeugen.
                break
            ue_values.append(ue_for_new)
            remaining_ue -= ue_for_new
            room -= 1

        if remaining_ue == 0:
            break

    if remaining_ue != 0:
        return [], (
            f"Gesamt-UE können mit {min_termine_pro_woche}-{max_termine_pro_woche} "
            f"Terminen/Woche im Zeitraum nicht erreicht werden. "
            f"Es fehlen noch {remaining_ue} UE."
        )

    # ue_values wurde chronologisch aufgebaut: Mindesttermine zuerst, zusätzliche
    # Termine hinten. Nach count-Erweiterungen stimmt die Länge jetzt exakt.
    if len(ue_values) != sum(counts.values()):
        return [], "Interner Planungsfehler bei der UE-/Terminverteilung."

    return _make_plan_from_week_counts(
        nummerierte_wochen=nummerierte_wochen,
        week_counts=counts,
        ue_values=ue_values,
        uhrzeit_start=uhrzeit_start,
        uhrzeit_ende=uhrzeit_ende,
    )

# ========= 5) plane_coaching_days (Strategie-Fix + Date-Normalisierung) =========
def plane_coaching_days(
    uhrzeit_start: str,
    uhrzeit_ende: str,
    ue_gesamt: int,
    ue_min: int,
    ue_max: int,
    max_wochen: int,
    min_termine_pro_woche: int,
    max_termine_pro_woche: int,
    possible_coaching_days: List[Any],
    use_breitensuche: bool = True,  # True=„Breitensuche“, False=„Tiefensuche“
    anzahl_termine: Optional[int] = None,
) -> Tuple[str, List[Tuple[str, str, str, int]]]:
    """
    Rückgabe:
      - (fehlermeldung, plan) mit plan = [(datum_str, start, ende, ue), ...]
    """
    # robust nach Datum sortieren
    possible_coaching_days = sorted(possible_coaching_days, key=lambda d: _date_key(d))

    # relative Wochen indices (deine bestehende Funktion)
    wochen_indices_dict = _get_relative_wochen_dict(possible_coaching_days)

    # Verfügbarkeit je Woche prüfen / summieren
    freie_ue_gesamt = 0
    for i_woche in range(1, max_wochen + 1):
        if i_woche not in wochen_indices_dict:
            return (f"Fehlermeldung: Für die relative Woche {i_woche} liegen keine Tage vor."
                    f" max_wochen ggf. reduzieren oder Zeitraum erweitern"), []

        index_relative_woche_start = wochen_indices_dict[i_woche]
        index_relative_woche_ende_exkl = wochen_indices_dict.get(i_woche + 1, len(possible_coaching_days))

        max_days_in_woche, max_ue_in_woche = get_week_ue_information(
            index_relative_woche_start,
            index_relative_woche_ende_exkl,
            ue_max,
            ue_min,
            min_termine_pro_woche,
            max_termine_pro_woche,
            possible_coaching_days
        )

        if max_days_in_woche < min_termine_pro_woche:
            # Startdatum für Meldung
            date_start = None
            for x in possible_coaching_days:
                if getattr(x, "relative_woche", None) == i_woche:
                    date_start = _date_key(x)
                    break
            if date_start is None and index_relative_woche_start < len(possible_coaching_days):
                date_start = _date_key(possible_coaching_days[index_relative_woche_start])

            ds = fmt_date(date_start) if isinstance(date_start, dt.date) else str(date_start)
            wochentag_erster_tag_erste_woche = possible_coaching_days[0].wochentag
            if (getattr(possible_coaching_days[0], "relative_woche", 1) != 1
                or (getattr(possible_coaching_days[0], "relative_woche", 1) == 1
                    and wochentag_erster_tag_erste_woche == "Montag")):
                return (f"Fehlermeldung: Mindestanzahl an Terminen pro Woche nicht erreicht – ggf. mindestanzahl pro Woche senken."
                        f" In der Woche mit dem Datum {ds} gibt es nur {max_days_in_woche} freie Termine,"
                        f" es müssen aber mindestens {min_termine_pro_woche} Termine/Woche sein"), []

        freie_ue_gesamt += max_ue_in_woche

    if anzahl_termine is None and freie_ue_gesamt < ue_gesamt:
        return "Fehlermeldung: Nicht genug Gesamt-UE vorhanden im Coaching-Zeitraum", []

    # Planungsstrategie wählen (Fix: Mapping richtig herum)
    # Breitensuche = viele Termine (breit), Tiefensuche = wenige Termine (tief/lang)
    strategie = "viele_termine" if use_breitensuche else "wenige_termine"

    # Der alte theoretische UE-Check gilt für die neue feste Terminanzahl
    # bewusst nicht: bei exakt vorgegebener Terminzahl darf der verbleibende
    # UE-Rest über die normalen UE hinaus auf die letzten Termine verteilt werden.
    if anzahl_termine is None:
        plan_moeglich, _ = konstruiere_plan_variable_ue_2(
            ue_gesamt=ue_gesamt,
            ue_pro_tag_min=ue_min,
            ue_pro_tag_max=ue_max,
            min_termine_woche=min_termine_pro_woche,
            max_termine_woche=max_termine_pro_woche,
            max_wochen=max_wochen,
            max_tage=len(possible_coaching_days),
            strategie=strategie,
        )
        if not plan_moeglich:
            return (f"Kein Planung möglich für UE pro Termin: {ue_min} ≤ UE ≤ {ue_max}."
                    f" Eventuell Grenzen anpassen (kleinere Intervalle?)."), []

    # Wochentagsreihenfolge (deine Funktion)
    sortierung = {
        2: ["Montag", "Mittwoch", "Freitag", "Dienstag", "Donnerstag", "Samstag", "Sonntag"],
        3: ["Dienstag", "Donnerstag", "Montag", "Mittwoch", "Freitag", "Samstag", "Sonntag"],
    }
    possible_coaching_days_weekday_sequence_optimized = reorder_by_weekday_order_mixed(
        possible_coaching_days, sortierung
    )

    # Wochenlisten erzeugen
    nummerierte_wochen: Dict[int, List[Any]] = {}
    for i_woche in range(1, max_wochen + 1):
        if i_woche not in wochen_indices_dict:
            break
        start = wochen_indices_dict[i_woche]
        end_excl = wochen_indices_dict.get(i_woche + 1, len(possible_coaching_days))
        nummerierte_wochen[i_woche] = possible_coaching_days_weekday_sequence_optimized[start:end_excl]

    # Neue flexible Terminlogik:
    # - anzahl_termine gesetzt -> exakt diese Anzahl
    # - anzahl_termine leer -> Wochenminimum zuerst, danach Zusatztermine von hinten
    plan, msg = plan_with_termin_logic(
        nummerierte_wochen=nummerierte_wochen,
        ue_gesamt=ue_gesamt,
        ue_min=ue_min,
        ue_max=ue_max,
        min_termine_pro_woche=min_termine_pro_woche,
        max_termine_pro_woche=max_termine_pro_woche,
        uhrzeit_start=uhrzeit_start,
        uhrzeit_ende=uhrzeit_ende,
        anzahl_termine=anzahl_termine,
    )

    # Datum im Plan ist bereits String 'TT.MM.JJJJ' (durch _date_of), nur noch Plausibilitätscheck
    planed_ue_gesamt = sum(ue for _, _, _, ue in plan)
    if planed_ue_gesamt > ue_gesamt:
        msg = (f"Fehler: Der gefundene Plan hat zu viele UE: benötigt {ue_gesamt} UE,"
               f" Plan enthält {planed_ue_gesamt} UE.")

    return msg, plan



# scheduling plan 04 09 2025 start
DATE_FMT = "%d.%m.%Y"

def _get_date_str(obj: Any) -> str:
    """
    Liefert das Datum als String für Day und CoachingTermineAmGleichenTag.
    Beide Klassen besitzen 'datum' als str.
    """
    if hasattr(obj, "datum") and isinstance(obj.datum, str) and obj.datum:
        return obj.datum
    raise ValueError(f"Objekt {type(obj).__name__} hat kein valides 'datum'")

def _get_rel_week(obj: Any) -> int:
    """
    Liefert die relative Woche für Day und CoachingTermineAmGleichenTag.
    Beide Klassen besitzen 'relative_woche' (int).
    """
    if hasattr(obj, "relative_woche") and isinstance(obj.relative_woche, int) and obj.relative_woche >= 1:
        return obj.relative_woche
    # Falls noch -1: später gesetzt? Dann hier konservativ 1 annehmen oder skippen.
    return 1

def _clamp_ue(ue: int, ue_min: int, ue_max: int) -> int:
    return max(ue_min, min(int(ue), ue_max))

def _finalize_plan_relativ(
    raw_entries: Iterable[Tuple[Any, str, str, int]],  # (obj,start,end,ue)
    ziel_ue: int,
    ue_min: int,
    ue_max: int,
    max_termine_pro_woche: int
) -> List[Tuple[str, str, str, int]]:
    """
    Normalisiert (Datum sichern), dedupliziert, sortiert (nach Datum+Start),
    begrenzt pro *relativer* Woche und stoppt bei ziel_ue.
    """
    # 1) Normalisieren
    norm: List[Tuple[int, str, str, str, int]] = []  # (rel_w, datum, start, ende, ue)
    for obj, start, ende, ue in raw_entries:
        try:
            dstr = _get_date_str(obj) if not isinstance(obj, str) else obj
        except Exception:
            # Falls bereits Strings ohne Objekt geliefert wurden:
            if isinstance(obj, str) and obj:
                dstr = obj
            else:
                continue
        relw = _get_rel_week(obj) if not isinstance(obj, str) else 1
        norm.append((relw, dstr, start, ende, _clamp_ue(ue, ue_min, ue_max)))

    # 2) Deduplizieren pro Tag+Slot
    seen = set()
    dedup: List[Tuple[int, str, str, str, int]] = []
    for relw, dstr, start, ende, ue in norm:
        key = (dstr, start, ende)
        if key in seen:
            continue
        seen.add(key)
        # Sicherheitsfilter: UE < ue_min ignorieren
        if ue < ue_min:
            continue
        dedup.append((relw, dstr, start, ende, ue))

    # 3) Sortieren (Datum als String ist i. d. R. schon sortierbar, aber sicher ist sicher → Tag + Start)
    def _key(t):
        # t = (relw, dstr, start, ende, ue)
        # sortiere zuerst nach relativer Woche, dann nach Datum-String, dann Start
        return (t[0], t[1][6:10], t[1][3:5], t[1][0:2], t[2])  # YYYY,MM,DD aus "DD.MM.YYYY"
    dedup.sort(key=_key)

    # 4) Begrenzen pro rel. Woche und bei Ziel-UE stoppen
    per_week: Dict[int, int] = {}
    result: List[Tuple[str, str, str, int]] = []
    total = 0

    for relw, dstr, start, ende, ue in dedup:
        if per_week.get(relw, 0) >= max_termine_pro_woche:
            continue
        result.append((dstr, start, ende, ue))
        per_week[relw] = per_week.get(relw, 0) + 1
        total += ue
        if total >= ziel_ue:
            break

    return result
# scheduling plan 04 09 2025 end




# sortieralgorithmus start - wochentage

# -------- Hilfen: robuste Getter & Utilities --------



def weekday_name_from_date(d: dt.date) -> str:
    # Monday=0 ... Sunday=6
    GER_WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
    return GER_WT[d.weekday()]

def get_relative_woche(obj: Any) -> int:
    val = getattr(obj, "relative_woche", None)
    # behandelte Defaults/NICHT gesetzt: None oder -1
    if val is None or val == -1:
        return None
    return val

def get_wochentag(obj: Any) -> str:
    wt = getattr(obj, "wochentag", None)
    if wt is None or wt == "":
        # Fallback: aus coaching_tag.datum bestimmen, falls vorhanden
        ct = getattr(obj, "coaching_tag", None)
        if ct is not None and getattr(ct, "datum", None) is not None:
            try:
                return weekday_name_from_date(ct.datum)
            except Exception:
                pass
        return None
    return wt

def build_rang_mapping(reihenfolge: List[str]) -> Dict[str, int]:
    rang = {}
    pos = 0
    for name in reihenfolge:
        rang[name] = pos
        pos += 1
    return rang

def compute_rank_for_wochentag(wochentag: str, rang: Dict[str, int]) -> int:
    if wochentag in rang:
        return rang[wochentag]
    return len(rang)  # Unbekannte hinter alle bekannten

def reorder_by_weekday_order_mixed(items: List[Any], sortierung: Dict[int, List[str]]) -> List[Any]:
    """
    Reordert NUR Elemente pro 'relative_woche' nach sortierung[w], in-place-Koordinaten bleiben erhalten.
    Funktioniert für gemischte Listen (Day, CoachingTermineAmGleichenTag).
    """
    result = list(items)  # Kopie

    for woche, reihenfolge in sortierung.items():
        rang = build_rang_mapping(reihenfolge)

        # Indizes dieser Woche ermitteln
        indices = []
        i = 0
        while i < len(result):
            obj = result[i]
            rw = get_relative_woche(obj)
            if rw == woche:
                indices.append(i)
            i += 1

        if not indices:
            continue

        # Segment
        segment = []
        for idx in indices:
            segment.append(result[idx])

        # Sortierschlüssel
        keyed = []
        j = 0
        while j < len(segment):
            obj = segment[j]
            wt = get_wochentag(obj)
            rank = compute_rank_for_wochentag(wt, rang) if wt is not None else len(rang)
            keyed.append((rank, j, obj))  # j für Stabilität
            j += 1

        keyed.sort(key=lambda x: (x[0], x[1]))

        # Zurückschreiben
        k = 0
        while k < len(indices):
            result[indices[k]] = keyed[k][2]
            k += 1

    return result

# -------- Factory: CoachingTermineAmGleichenTag erzeugen (mit Post-Init-Fix) --------


def make_ctagt_for_day_with_free_minutes(day_obj: Day, free_minutes: int, start_time: str = "9:00"):
    start_time_in_min = str_to_min(start_time)
    end_time_in_min = start_time_in_min + free_minutes
    end_time = min_to_str(end_time_in_min)

    return make_ctagt_for_day(day_obj, start_time, end_time)

def make_ctagt_for_day(day_obj: Day, start_time: str = "9:00", end_time: str = "17:00" ) -> CoachingTermineAmGleichenTag:
    d = dt.datetime.strptime(day_obj.datum, "%d.%m.%Y")
    teile = start_time.split(":")
    start_time_stunden = int(teile[0])
    start_time_minuten = int(teile[1])
    start = dt.datetime(d.year, d.month, d.day, start_time_stunden, start_time_minuten)

    teile = end_time.split(":")
    end_time_stunden = int(teile[0])
    end_time_minuten = int(teile[1])
    ende  = dt.datetime(d.year, d.month, d.day, end_time_stunden, end_time_minuten)

    coaching_term = CoachingTermin(
        coach_vorname="Max",
        coach_nachname="Mustermann",
        teilnehmer_vorname="Erika",
        teilnehmer_nachname="Mustermann",
        datum=d.date(),
        uhrzeit_start=dt.time(9, 0),
        ue=0,
        gesamt_ue=0,
        zeitraum_start=d.date(),
        zeitraum_ende=d.date(),
        ort="Online",
        bemerkung=f"Stub für {day_obj.wochentag} {day_obj.datum}",
        kalender_id="test-123",
    )

    obj = CoachingTermineAmGleichenTag(
        coaching_tag=coaching_term,
        coaching_zeit_limit_start=start,
        coaching_zeit_limit_ende=ende,
        kollision=0,
        relative_woche=day_obj.relative_woche,
        wochentag=day_obj.wochentag,
    )

    # >>> POST-INIT-FIX: erzwinge Attribute, selbst wenn __init__ sie ignoriert
    setattr(obj, "relative_woche", day_obj.relative_woche)
    setattr(obj, "wochentag", day_obj.wochentag)

    return obj

def projiziere_rw_wt(seq: List[Any]) -> List[tuple]:
    out = []
    for x in seq:
        rw = get_relative_woche(x)
        wt = get_wochentag(x)
        out.append((rw if rw is not None else -999, wt if wt is not None else ""))
    return out

# sortieralgorithmus ende - wochentage


def test__min_to_ue():
    ret = min_to_ue(260)

    print(type(ret))
    print(ret)

def test_min_to_str():
    free_minutes = 125

    start_time = "9:00"
    start_time_in_min = str_to_min(start_time)
    end_time_in_min = start_time_in_min + free_minutes
    end_time = min_to_str(end_time_in_min)

    print(f"{start_time}")
    print(f"{end_time}")


def test_uhrzeit_conversion():
    t = 8 * 60 + 7
    print(f"{min_to_str(t)}")

    t = 9*60+13
    print(f"{min_to_str(t)}")

    t = 10 * 60 + 13
    print(f"{min_to_str(t)}")

    t = 10 * 60 + 7
    print(f"{min_to_str(t)}")


def konstruiere_plan_variable_ue(
    ue_gesamt: int,
    ue_pro_tag_min: int,
    ue_pro_tag_max: int,
    min_termine_woche: int,
    max_termine_woche: int,
    *,
    phys_max_termine_woche: int = 7,
    strategie: str = "wenige_termine",  # "wenige_termine" oder "viele_termine"
) -> tuple[bool, Optional[list[int]]]:
    """
    Liefert (machbar?, Beispiel-Plan als Liste von UE pro Termin oder None).

    Annahmen:
    - Pro Tag höchstens 1 Termin.
    - UE pro Termin variabel in [ue_pro_tag_min, ue_pro_tag_max], ganzzahlig.
    - Wochenkapazität t_w ∈ [min_termine_woche, max_termine_woche] ∩ [1..phys_max_termine_woche],
      letzte Woche darf 1..t_w Termine haben (also unvollständig).

    Konstruktion:
    - Wähle eine zulässige Terminzahl k.
    - Starte mit k Terminen zu je ue_pro_tag_min.
    - Verteile das verbleibende Delta bis zur Gesamtsumme gleichmäßig (greedy) mit Obergrenze ue_pro_tag_max.
    """
    # Basisprüfungen
    if ue_gesamt <= 0:
        return False, None

    a = max(1, ue_pro_tag_min)
    b = ue_pro_tag_max
    if a > b or b < 1:
        return False, None

    # Es muss eine sinnvolle Wochenkapazität existieren
    tmin = max(1, min_termine_woche)
    tmax = min(max(1, max_termine_woche), phys_max_termine_woche)
    if tmin > tmax:
        return False, None

    # Intervall für die mögliche Terminzahlen k
    k_lower = math.ceil(ue_gesamt / b)  # minimal nötige Termine bei maximaler Füllung
    k_upper = ue_gesamt // a            # maximal mögliche Termine bei minimaler Füllung
    if k_lower > k_upper:
        return False, None

    # Wähle k nach Strategie
    if strategie == "wenige_termine":
        k = k_lower
    elif strategie == "viele_termine":
        k = k_upper
    else:
        # Mittelweg
        k = (k_lower + k_upper) // 2

    # Baue Plan: beginne mit a und verteile Delta bis S erreicht
    plan = [a] * k
    delta = ue_gesamt - k * a  # 0 <= delta <= k*(b-a) ist garantiert
    if delta > 0:
        cap_per_slot = b - a
        i = 0
        while delta > 0 and i < k:
            add = min(cap_per_slot, delta)
            plan[i] += add
            delta -= add
            i += 1
        # Wegen der Wahl von k ist delta hier immer 0

    # (Optional) schnelle Selbstprüfung
    if not (sum(plan) == ue_gesamt and all(a <= x <= b for x in plan)):
        return False, None

    # Wochenbedingung: Verteilbarkeit immer möglich (letzte Woche 1..t_w), solange t_w existiert – das ist oben geprüft.
    return True, plan

def konstruiere_plan_variable_ue_2(
    ue_gesamt: int,
    ue_pro_tag_min: int,
    ue_pro_tag_max: int,
    min_termine_woche: int,
    max_termine_woche: int,
    max_wochen: int,
    max_tage: int,
    *,
    phys_max_termine_woche: int = 7,
    strategie: str = "wenige_termine",  # "wenige_termine" | "viele_termine" | "mittel"
) -> tuple[bool, Optional[list[int]]]:
    """
    Liefert (machbar?, Beispiel-Plan als Liste von UE pro Termin oder None).

    Nebenbedingungen:
      - pro Termin ganzzahlige UE in [ue_pro_tag_min, ue_pro_tag_max]
      - pro Woche höchstens ein Termin pro Tag, also t_w ∈ [min_termine_woche, max_termine_woche] ∩ [1..phys_max_termine_woche]
      - letzte Woche darf 1..t_w Termine haben (unvollständig möglich)
      - höchstens max_wochen Wochen verfügbar
      - höchstens max_tage Termine (Tage) verfügbar
    """
    # Grundchecks & Sanitizing
    if ue_gesamt <= 0 or max_wochen <= 0 or max_tage <= 0:
        return False, None

    a = max(1, ue_pro_tag_min)
    b = ue_pro_tag_max
    if a > b or b < 1:
        return False, None

    tmin = max(1, min_termine_woche)
    tmax = min(max(1, max_termine_woche), phys_max_termine_woche)
    if tmin > tmax:
        return False, None

    # Terminanzahl k muss die Summe treffen: k in [ceil(S/b), floor(S/a)]
    k_lower = math.ceil(ue_gesamt / b)
    k_upper_base = ue_gesamt // a

    # Zusätzliche Kapazitätsgrenzen:
    # - maximal verfügbare Tage
    # - maximal verfügbare Wochen * maximale wöchentliche Kapazität tmax
    k_upper = min(k_upper_base, max_tage, max_wochen * tmax)

    if k_lower > k_upper:
        return False, None

    # k nach Strategie wählen
    if strategie == "wenige_termine":
        k = k_lower
    elif strategie == "viele_termine":
        k = k_upper
    else:  # "mittel"
        k = max(k_lower, min((k_lower + k_upper) // 2, k_upper))

    # Passenden Wochenwert t_w so wählen, dass w = ceil(k / t_w) <= max_wochen
    # Dafür genügt t_w >= ceil(k / max_wochen). Gleichzeitig t_w ∈ [tmin, tmax].
    t_w_untergrenze = max(1, math.ceil(k / max_wochen))
    t_w = max(tmin, t_w_untergrenze)
    if t_w > tmax:
        return False, None  # sollte wegen k_upper-Kappung praktisch nicht auftreten

    # Plan konstruieren: starte mit a und verteile Delta bis S erreicht
    plan = [a] * k
    delta = ue_gesamt - k * a  # 0 <= delta <= k*(b-a), weil k in [k_lower, k_upper_base]
    if delta > 0:
        cap_per_slot = b - a
        i = 0
        while delta > 0 and i < k:
            add = min(cap_per_slot, delta)
            plan[i] += add
            delta -= add
            i += 1
        # Durch die Wahl von k ist delta hier garantiert 0.

    # Schnell-Validierung
    if sum(plan) != ue_gesamt or not all(a <= x <= b for x in plan):
        return False, None

    # Wochen-/Tagegrenzen prüfen (sollten erfüllt sein)
    wochen = math.ceil(k / t_w)
    if wochen > max_wochen or k > max_tage:
        return False, None

    return True, plan


def test_ist_plan_theoretisch_moeglich_variable_ue():

    ue_gesamt = 81
    ue_pro_tag_min = 4
    ue_pro_tag_max = 5
    min_termine_woche = 2
    max_termine_woche = 3
    strategie = "wenige_termine"    # strategie=viele_termine, wenige_termine

    plan_moeglich, plan = konstruiere_plan_variable_ue(ue_gesamt,
                                                              ue_pro_tag_min,
                                                              ue_pro_tag_max,
                                                              min_termine_woche,
                                                              max_termine_woche,
                                                              strategie=strategie,
                                                              )




    print(f"ue_gesamt: {ue_gesamt}")
    print(f"ue_pro_tag_min: {ue_pro_tag_min}")
    print(f"ue_pro_tag_max: {ue_pro_tag_max}")
    print(f"min_termine_woche: {min_termine_woche}")
    print(f"max_termine_woche: {max_termine_woche}")
    print(f"plan moeglich?: {plan_moeglich}")
    if plan_moeglich:
        print(f"plan: \n\t {plan}")
        d = {}
        for i, x in enumerate(plan):
            counter = 1
            if x in d:
                continue
            for j in range(i + 1, len(plan), 1):
                if x == plan[j]:
                    counter += 1
            d[x] = counter
        print(f"plan: \n\t {len(plan)}  {d}")

def test_ist_plan_theoretisch_moeglich_2_variable_ue():
    ue_gesamt = 81
    ue_pro_tag_min = 4
    ue_pro_tag_max = 5
    min_termine_woche = 2
    max_termine_woche = 3
    strategie = "wenige_termine"    # strategie=viele_termine, wenige_termine
    max_wochen = 6
    max_tage = 25

    plan_moeglich, plan = konstruiere_plan_variable_ue_2(ue_gesamt,
                                                              ue_pro_tag_min,
                                                              ue_pro_tag_max,
                                                              min_termine_woche,
                                                              max_termine_woche,
                                                              max_wochen=max_wochen,
                                                              max_tage=max_tage,
                                                              strategie=strategie,
                                                       )

    print(f"ue_gesamt: {ue_gesamt}")
    print(f"ue_pro_tag_min: {ue_pro_tag_min}")
    print(f"ue_pro_tag_max: {ue_pro_tag_max}")
    print(f"min_termine_woche: {min_termine_woche}")
    print(f"max_termine_woche: {max_termine_woche}")
    print(f"plan moeglich?: {plan_moeglich}")
    if plan_moeglich:
        print(f"plan: \n\t {plan}")
        d = {}
        for i, x in enumerate(plan):
            counter = 1
            if x in d:
                continue
            for j in range(i + 1, len(plan), 1):
                if x == plan[j]:
                    counter += 1
            d[x] = counter
        print(f"plan: \n\t {len(plan)}  {d}")





if __name__ == "__main__":
    # test_min_to_str()

    test_ist_plan_theoretisch_moeglich_2_variable_ue()
