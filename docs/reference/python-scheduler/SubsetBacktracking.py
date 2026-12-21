from dataclasses import dataclass



# ganz oben (falls noch nicht drin / konsistent)
from typing import Sequence, Optional, Any, List, Tuple, Callable

SubsetValue  = tuple[Any, ...] | list[Any] | None
SubsetReturn = tuple[SubsetValue, str]

# algo scheduler start

# Typen aus deinem Modul:
# SubsetValue  = tuple[Any, ...] | list[Any] | None
# SubsetReturn = tuple[SubsetValue, str]
# next_ordered_subset_reverse(...)


SubsetFn = Callable[[Sequence[Any], int, int, Optional[Tuple[Any, ...]]],
                    Tuple[Optional[Tuple[Any, ...]] | list[Any], str]]

@dataclass
class Frame:
    week: int
    acc_ue: int
    acc_len: int
    cur_subset: Optional[Tuple[Any, ...]]
    phase: str
    wochenliste: Sequence[Any] = ()

PlanEntry = Tuple[Any, ...]  # ggf. bei dir konkreter

def plan_iterative_with_subsets(
    *,
    max_wochen: int,
    ue_gesamt: int,
    min_termine_pro_woche: int,
    max_termine_pro_woche: int,
    week_slice: Callable[[int], Sequence[Any]],
    upper_bound_from_week: Callable[[int], int],
    eval_subset: Callable[[Sequence[Any], int], Tuple[List[PlanEntry], int]],
    next_subset_fn: SubsetFn,                     # << hier injizierst du forward ODER reverse
    allow_skip_week: bool = False,                # << standard: NICHT skippen, sondern backtracken
    trace: bool = False,
) -> List[PlanEntry]:
    def log(depth: int, *args):
        if trace:
            print(("  " * depth) + " ".join(str(a) for a in args))

    stack: List[Frame] = []
    acc_plan: List[PlanEntry] = []

    stack.append(Frame(week=1, acc_ue=0, acc_len=0, cur_subset=None, phase="enter"))

    while stack:
        F = stack[-1]

        if F.phase == "enter":
            log(F.week - 1, f"→ ENTER W{F.week} | acc={F.acc_ue} UE, rest={ue_gesamt - F.acc_ue}")

            if F.acc_ue >= ue_gesamt:
                log(F.week - 1, f"✔ ZIEL erreicht (>= {ue_gesamt} UE)")
                return acc_plan

            if F.week > max_wochen:
                log(F.week - 1, f"✖ Ende ohne Lösung (Woche>{max_wochen})")
                stack.pop();
                if F.acc_len: del acc_plan[-F.acc_len:]
                continue

            ub = upper_bound_from_week(F.week)
            if F.acc_ue + ub < ue_gesamt:
                log(F.week - 1, f"⚠ PRUNE: acc={F.acc_ue} + UB_ab_W{F.week}={ub} < ziel={ue_gesamt}")
                stack.pop()
                if F.acc_len: del acc_plan[-F.acc_len:]
                continue

            F.wochenliste = week_slice(F.week)

            # <<< WICHTIG: Wenn die Woche insgesamt weniger Elemente hat als k_min,
            # dann ist diese Woche in diesem Ast *unmöglich* zu erfüllen.
            # → KEIN globaler Abbruch, sondern *Backtracking dieses Astes*.
            if len(F.wochenliste) < min_termine_pro_woche:
                log(F.week - 1, f"↪ W{F.week}: nur {len(F.wochenliste)} < k_min={min_termine_pro_woche} → BACKTRACK")
                stack.pop()
                if F.acc_len: del acc_plan[-F.acc_len:]
                continue

            F.phase = "try_subsets"

        elif F.phase == "try_subsets":
            subset, msg = next_subset_fn(F.wochenliste, min_termine_pro_woche, max_termine_pro_woche, F.cur_subset)

            if subset is None:
                # invalid (z. B. min_k > len) → diesen Ast backtracken
                log(F.week - 1, f"✖ INVALID in W{F.week}: {msg} → BACKTRACK")
                stack.pop()
                if F.acc_len: del acc_plan[-F.acc_len:]
                continue

            if subset == []:
                # alle Kombinationen dieser Woche erschöpft
                log(F.week - 1, f"… W{F.week}: keine weiteren Subsets")
                F.phase = "maybe_skip"
                continue

            F.cur_subset = subset
            log(F.week - 1, f"  • TRY subset (W{F.week}, size={len(subset)}): {subset}")

            rest = ue_gesamt - F.acc_ue
            entries, plus = eval_subset(subset, rest)
            if len(entries) < min_termine_pro_woche:
                # Woche nicht erfüllbar mit dieser Teilmenge → nächste Teilmenge
                log(F.week - 1, f"    ↪ zu wenige Einträge in dieser Woche ({len(entries)} < k_min) → weiter")
                continue

            if plus <= 0:
                log(F.week - 1, f"    ↪ 0 UE → weiter")
                continue

            acc_plan.extend(entries)
            F.acc_len += len(entries)

            stack.append(Frame(week=F.week + 1, acc_ue=F.acc_ue + plus,
                               acc_len=0, cur_subset=None, phase="enter"))

        elif F.phase == "maybe_skip":
            if allow_skip_week:
                # optionaler Skip; wenn du streng bist, stell allow_skip_week=False (Default) → reines Backtracking
                if F.acc_ue + upper_bound_from_week(F.week + 1) >= ue_gesamt:
                    log(F.week - 1, f"  • SKIP W{F.week}")
                    stack.append(Frame(week=F.week + 1, acc_ue=F.acc_ue,
                                       acc_len=0, cur_subset=None, phase="enter"))
                else:
                    log(F.week - 1, f"← LEAVE W{F.week} (Skip bringt nichts) → BACKTRACK")
                    stack.pop()
                    if F.acc_len: del acc_plan[-F.acc_len:]
            else:
                # Strikt: keine Woche überspringen → Backtracking
                log(F.week - 1, f"← LEAVE W{F.week} (Skip deaktiviert) → BACKTRACK")
                stack.pop()
                if F.acc_len: del acc_plan[-F.acc_len:]

        else:
            raise RuntimeError(f"Unbekannte Phase: {F.phase}")

    return []

def plan_iterative_with_reverse_subsets(**kwargs):
    # import lokal, um Zirkularimporte zu vermeiden, falls du die Datei weiter aufteilst
    from Backend.SubsetBacktracking import next_ordered_subset_reverse
    return plan_iterative_with_subsets(next_subset_fn=next_ordered_subset_reverse, **kwargs)

def plan_iterative_with_forward_subsets(**kwargs):
    from Backend.SubsetBacktracking import next_ordered_subset
    return plan_iterative_with_subsets(next_subset_fn=next_ordered_subset, **kwargs)

# ─────────────────────────────────────────────────────────────────────────────
# DEMO im __main__ (an deine vorhandene main() angelehnt):
#   - 3 Wochen: einfache Strings als Tage
#   - UE-Modell: plus = min(len(subset), rest) (jeder Tag zählt als '1 UE')
#   - UB: Summe der maximal auswählbaren Tage (max_termine_pro_woche) pro verbleibender Woche
#   → Ziel: zeig den Stack-Trace und die erste gefundene Lösung
# ─────────────────────────────────────────────────────────────────────────────

def _demo_week_slice_factory(weeks_map: dict[int, Sequence[Any]]) -> Callable[[int], Sequence[Any]]:
    def week_slice(w: int) -> Sequence[Any]:
        # Wichtig: bereits sortierte Reihenfolge übergeben!
        return weeks_map.get(w, ())
    return week_slice

def _demo_upper_bound_from_factory(weeks_map: dict[int, Sequence[Any]],
                                   max_termine_pro_woche: int,
                                   max_wochen: int) -> Callable[[int], int]:
    # UB = Summe(min(len(wochenliste), max_termine_pro_woche)) von w..max_wochen
    def ub_from(w: int) -> int:
        s = 0
        for j in range(w, max_wochen + 1):
            s += min(len(weeks_map.get(j, ())), max_termine_pro_woche)
        return s
    return ub_from

def _demo_eval_subset(subset: Sequence[Any], rest: int) -> Tuple[List[PlanEntry], int]:
    # Demo: jeder Tag bringt 1 UE; der Wert dieser Teilmenge = Anzahl der Elemente, geclippt an 'rest'
    plus = min(len(subset), rest)
    # PlanEntry beispielhaft: ("W", tuple(subset), plus)
    return [(tuple(subset), plus)], plus


# def test_scheduler():
#     # Demo-Daten (bereits in Ziel-Reihenfolge je Woche):
#     weeks = {
#         1: ["A", "B", "C"],     # Woche 1
#         2: ["D", "E"],          # Woche 2
#         3: ["F", "G", "H"],     # Woche 3
#     }
#     max_wochen = 3
#     ue_gesamt = 4
#     min_k = 1
#     max_k = 2
#
#     print("=== DEMO: Iteratives Backtracking mit reverse Subsets ===")
#     plan = plan_iterative_with_reverse_subsets(
#         max_wochen=max_wochen,
#         ue_gesamt=ue_gesamt,
#         min_termine_pro_woche=min_k,
#         max_termine_pro_woche=max_k,
#         week_slice=_demo_week_slice_factory(weeks),
#         upper_bound_from_week=_demo_upper_bound_from_factory(weeks, max_k, max_wochen),
#         eval_subset=_demo_eval_subset,
#         allow_skip_week=True,
#         trace=True,
#     )
#     print("=== GEFUNDENER PLAN ===")
#     for p in plan:
#         print(p)

# algo scheduler end


# algo get next_subset_start

def next_ordered_subset_reverse(
    wochenliste: Sequence[Any],
    min_k: int,
    max_k: int,
    prev_subset: Optional[Sequence[Any]] = None,
) -> SubsetReturn:
    """
        Stepwise 'reverse' Kombinatorik: liefert pro Aufruf genau *eine* nächste Teilmenge,
    beginnend mit Größe max_k, dann absteigend bis min_k.
    - wochenliste: bereits in Ziel-Reihenfolge (Slice einer Woche).
    - prev_subset=None  → erste Teilmenge: (wochenliste[0],...,wochenliste[max_k-1])
    - sonst: berechnet die nächste Kombination gleicher Größe; wenn erschöpft, springt auf Größe-1
    - gibt None zurück, wenn keine weitere Teilmenge existiert.

    Laufzeit pro Schritt: O(n), Speicher: O(1).
    Reihenfolge innerhalb einer Größe: lexikographisch nach Indizes (0..n-1).

    :param wochenliste:
    :param min_k:
    :param max_k:
    :param prev_subset:
    :return: retVal, message - success: tupelliste, "", sonst None, "fehlerstatus"
    fehlerstatus - list:
        "min_k > len(wochenliste)"
        "no next element"
        "impossible error"


    """

    n = len(wochenliste)
    if min_k < 1 or max_k < min_k or n < min_k:
        return None, "min_k > len(wochenliste)"
    if max_k > n:
        # Größte gewünschte Größe ist größer als Liste → mit n beginnen
        max_k = n

    def _subset_to_indices(subset: Sequence[Any]) -> List[int]:
        # Falls Indizes übergeben wurden, direkt verwenden
        if subset and isinstance(subset[0], int):
            idxs = list(subset)
        else:
            # Identitätsbasierte Abbildung Objekt→Index (wie zuvor)
            idxs: List[int] = []
            for x in subset:
                found = False
                for i, it in enumerate(wochenliste):
                    if it is x:
                        idxs.append(i)
                        found = True
                        break
                if not found:
                    try:
                        idxs.append(wochenliste.index(x))
                    except ValueError:
                        raise ValueError("prev_subset enthält Elemente, die nicht in 'wochenliste' vorkommen.")
        # Sicherstellen: streng aufsteigend
        if any(idxs[i] >= idxs[i+1] for i in range(len(idxs)-1)):
            raise ValueError("prev_subset muss strikt aufsteigende Positionen repräsentieren.")
        return idxs

    # ---- Fall A: erstes Subset (größte Größe zuerst) ----
    if prev_subset is None:
        if n >= max_k:
            return tuple(wochenliste[i] for i in range(max_k)), ""

    # ---- Fall B: Nächstes Subset auf Basis des vorherigen ----
    P = _subset_to_indices(prev_subset)
    k = len(P)
    if not (min_k <= k <= max_k):
        raise ValueError("prev_subset hat eine unzulässige Größe im Kontext [min_k, max_k].")

    # 1) Versuche, die *nächste Kombination gleicher Größe* (k) zu bilden.
    #    Standard 'next-combination' Algorithmus:
    #    finde die rechte Position t, die noch inkrementiert werden kann.
    t = k - 1
    while t >= 0 and P[t] == (n - k + t):
        t -= 1

    if t >= 0:
        # Inkrementiere P[t], setze die folgenden Positionen minimal fort
        P_next = P[:]
        P_next[t] += 1
        for j in range(t + 1, k):
            P_next[j] = P_next[j - 1] + 1
        return tuple(wochenliste[i] for i in P_next), ""

    # 2) Es gibt keine weitere Kombination dieser Größe (wir waren bei [n-k, ..., n-1]).
    #    Wenn möglich, wechsle auf Größe k-1 und nimm die *erste* Kombination dieser Größe.
    if k - 1 >= min_k:
        new_k = k - 1
        return tuple(wochenliste[i] for i in range(new_k)), ""

    # 3) Nichts mehr übrig
    return [], "no next element"     # Max: warum nicht return [], "no next element"


def next_ordered_subset(
    wochenliste: Sequence[Any],
    min_k: int,
    max_k: int,
    prev_subset: Optional[Sequence[Any]] = None,
) -> SubsetReturn:
    """
    Stepwise 'forward' Kombinatorik: liefert pro Aufruf genau *eine* nächste Teilmenge,
    beginnend mit Größe min_k, dann aufsteigend bis max_k.
    - wochenliste: bereits in Ziel-Reihenfolge (Slice einer Woche).
    - prev_subset=None  → erste Teilmenge: (wochenliste[0],...,wochenliste[min_k-1])
    - sonst: berechnet die *nächste Kombination gleicher Größe*; wenn erschöpft, springt auf Größe+1
    - gibt ([], "no next element") zurück, wenn keine weitere Teilmenge existiert.
    - gibt (None, "min_k > len(wochenliste)") bei unmöglichen Parametern zurück.

    Laufzeit pro Schritt: O(n), Speicher: O(1).
    Reihenfolge innerhalb einer Größe: lexikographisch nach Indizes (0..n-1).

    :param wochenliste:
    :param min_k:
    :param max_k:
    :param prev_subset:
    :return: retVal, message - success: tupelliste, "", sonst []/"no next element" oder None/"min_k > len(wochenliste)"
    """
    n = len(wochenliste)
    if min_k < 1 or max_k < min_k or n < min_k:
        return None, "min_k > len(wochenliste)"
    if max_k > n:
        # Größte gewünschte Größe ist größer als Liste → auf n kappen
        max_k = n

    def _subset_to_indices(subset: Sequence[Any]) -> List[int]:
        # Falls Indizes übergeben wurden, direkt verwenden
        if subset and isinstance(subset[0], int):
            idxs = list(subset)
        else:
            # Identitätsbasierte Abbildung Objekt→Index (robust gegen gleiche Werte, andere Objekte)
            idxs: List[int] = []
            for x in subset:
                found = False
                for i, it in enumerate(wochenliste):
                    if it is x:
                        idxs.append(i)
                        found = True
                        break
                if not found:
                    try:
                        idxs.append(wochenliste.index(x))
                    except ValueError:
                        raise ValueError("prev_subset enthält Elemente, die nicht in 'wochenliste' vorkommen.")
        # Sicherstellen: streng aufsteigend
        if any(idxs[i] >= idxs[i+1] for i in range(len(idxs)-1)):
            raise ValueError("prev_subset muss strikt aufsteigende Positionen repräsentieren.")
        return idxs

    # ---- Fall A: erstes Subset (kleinste Größe zuerst) ----
    if prev_subset is None:
        if n >= min_k:
            return tuple(wochenliste[i] for i in range(min_k)), ""

    # ---- Fall B: Nächstes Subset auf Basis des vorherigen ----
    P = _subset_to_indices(prev_subset)
    k = len(P)
    if not (min_k <= k <= max_k):
        raise ValueError("prev_subset hat eine unzulässige Größe im Kontext [min_k, max_k].")

    # 1) Versuche, die *nächste Kombination gleicher Größe* (k) zu bilden.
    #    Standard 'next-combination' Algorithmus:
    #    finde die rechte Position t, die noch inkrementiert werden kann (P[t] < n-k+t).
    t = k - 1
    while t >= 0 and P[t] == (n - k + t):
        t -= 1

    if t >= 0:
        # Inkrementiere P[t], setze die folgenden Positionen minimal fort
        P_next = P[:]
        P_next[t] += 1
        for j in range(t + 1, k):
            P_next[j] = P_next[j - 1] + 1
        return tuple(wochenliste[i] for i in P_next), ""

    # 2) Es gibt keine weitere Kombination dieser Größe (wir waren bei [0..k-1] ... [n-k..n-1]).
    #    Wenn möglich, wechsle auf Größe k+1 und nimm die *erste* Kombination dieser Größe.
    if k + 1 <= max_k:
        new_k = k + 1
        return tuple(wochenliste[i] for i in range(new_k)), ""

    # 3) Nichts mehr übrig
    return [], "no next element"


def test_next_ordered_subset_reverse():
    rw_slice = ["A", "B", "C"]  # Einfache Beispiel Test liste
    min_k, max_k = 2, 3     # min_k = minimale Coaching Tage in der Woche, max_k = maximale Coaching Tage in der Woche
    cur = None              # aktuelles generiertes subset, kann iterativ zum nächsten subset berechnet werden
    step = 0
    while True:
        # cur, msg = next_ordered_subset_reverse(rw_slice, min_k, max_k, cur)
        cur, msg = next_ordered_subset(rw_slice, min_k, max_k, cur)
        if cur is None:
            print("INVALID:", msg)  # z.B. "min_k > len(wochenliste)"
            break
        if cur == []:
            print("EXHAUSTED:", msg)  # "no next element"
            break

        step += 1
        print(f"[{step:02d}] Größe={len(cur)} → {cur}")
        # wichtig: Beim nächsten Aufruf wieder 'cur' verwenden (ohne 'msg')


if __name__ == "__main__":
    test_next_ordered_subset_reverse()
    # test_scheduler()



