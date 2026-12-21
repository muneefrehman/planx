import re
from typing import Optional, List, Tuple, Any

from constants import DEBUG
import datetime as dt

# --- Hilfsfunktionen für robustes Datumshandling ---

def to_date(x) -> dt.date:
    """Normalisiert x zu datetime.date (unterstützt date oder 'TT.MM.JJJJ'-String)."""
    if isinstance(x, dt.date):
        return x
    if isinstance(x, str):
        return dt.datetime.strptime(x, "%d.%m.%Y").date()
    raise TypeError(f"Unsupported type for datum: {type(x)!r}")

def fmt_date(d: dt.date) -> str:
    """Formatiert date als 'TT.MM.JJJJ'."""
    return d.strftime("%d.%m.%Y")

def _date_of(obj: Any) -> str:
    """
    Liefert das Datum des Objekts als 'TT.MM.JJJJ'.
    Unterstützt:
      - Objekte mit Attribut .datum (date oder String)
      - direkt dt.date
      - direkt 'TT.MM.JJJJ'-String
    """
    if hasattr(obj, "datum"):
        return fmt_date(to_date(obj.datum))
    if isinstance(obj, dt.date):
        return fmt_date(obj)
    if isinstance(obj, str):
        # Validieren, dann unverändert zurückgeben
        _ = to_date(obj)
        return obj
    raise TypeError(f"Cannot extract date from object of type {type(obj)!r}")

def _date_key(x) -> dt.date:
    """
    Sortierschlüssel für Datumswerte.
    Akzeptiert:
      - datetime.date
      - 'TT.MM.JJJJ'-String
      - Objekt mit Attribut .datum (date oder String)
    Gibt IMMER datetime.date zurück.
    """
    if hasattr(x, "datum"):
        return to_date(x.datum)
    return to_date(x)

# --- (evtl. existierende) Zeit-Helfer; Platzhalter falls schon vorhanden ---
def _time_key(hhmm: str) -> int:
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m

def min_to_ue(minuten: int) -> int:
    pause = 15  # min
    ue = minuten // 45
    if ue >= 5:
        ue = (minuten - pause) // 45
    # Beispiel-Umrechnung – nimm deine echte Implementierung
    return ue

def ue_to_min(ue: int) -> int:
    # Beispiel-Umrechnung – nimm deine echte Implementierung
    return ue * 45


class CoachingTermin:
    def __init__(
        self,
        coach_vorname: str = "",
        coach_nachname: str = "",
        teilnehmer_vorname: str = "",
        teilnehmer_nachname: str = "",
        datum: dt.date = None,
        uhrzeit_start: dt.time = None,
        ue: int = 0,
        gesamt_ue: int = 0,
        zeitraum_start: dt.date = None,         # dt.date
        zeitraum_ende: dt.date = None,          # dt.date
        ort: str = "",
        bemerkung: str = "",
        massnahme_name: str = "",
        massnahme_nummer: str = "",
        kalender_id: str = "",
    ):
        self.kalender_id = kalender_id
        self.coach = f"{coach_vorname}, {coach_nachname}"
        self.teilnehmer = f"{teilnehmer_vorname}, {teilnehmer_nachname}"
        self.datum = datum
        self.uhrzeit_start = uhrzeit_start
        self.uhrzeit_ende = None
        self.ue = ue
        self.pause_min = self.calculatePause()
        self.gesamt_ue = gesamt_ue
        self.zeitraum_start = zeitraum_start
        self.zeitraum_ende = zeitraum_ende
        self.bemerkung = bemerkung
        self.massnahme_name = massnahme_name
        self.massnahme_nummer = massnahme_nummer

        if isinstance(self.datum, str):
            self.datum = self.datum.strip()

        # Berechne Endzeit: Startzeit + (UE * 45 Minuten)
        if datum is not None and uhrzeit_start is not None:
            start_dt = dt.datetime.combine(datum, uhrzeit_start)
            end_dt = start_dt + dt.timedelta(minutes=ue * 45) + dt.timedelta(minutes=self.pause_min)
            self.uhrzeit_ende = end_dt.time()
        else:
            self.uhrzeit_ende = None
        self.ort = ort

        # debug case coaching over entire
        if DEBUG and self.ue == -1:
            # Ganztägiges Test-Coaching 09:00–17:00
            self.uhrzeit_start = dt.time(9, 0)
            self.uhrzeit_ende = dt.time(17, 0)
            self.ue = 10  # wenn du das so willst


    def equals_core(self, other) -> bool:
        if not isinstance(other, CoachingTermin):
            return False
        return (
            _norm_name(self.coach)      == _norm_name(other.coach)      and
            _norm_name(self.teilnehmer) == _norm_name(other.teilnehmer) and
            self.datum                  == other.datum                  and
            _round_time_to_min(self.uhrzeit_start) == _round_time_to_min(other.uhrzeit_start)          and
            _round_time_to_min(self.uhrzeit_ende) == _round_time_to_min(other.uhrzeit_ende)
        )

    @staticmethod
    def _fmt_date(d: Optional[dt.date]) -> str:
        return d.strftime("%d.%m.%Y") if isinstance(d, dt.date) else "-"

    @staticmethod
    def _fmt_time(t: Optional[dt.time]) -> str:
        return t.strftime("%H:%M") if isinstance(t, dt.time) else "-"

    @staticmethod
    def _indent_multiline(s: str, indent="  ") -> str:
        # Für Felddarstellung: erste Zeile unverändert, Folgezeilen eingerückt
        if s is None or str(s).strip() == "":
            return "-"
        s = str(s)
        if "\n" not in s:
            return s
        lines = s.splitlines()
        return lines[0] + "\n" + "\n".join(indent + ln for ln in lines[1:])

    @staticmethod
    def _parse_date(s: str) -> Optional[dt.date]:
        s = s.strip()
        if s == "-" or not s:
            return None
        m = re.match(r"^\s*(\d{2})\.(\d{2})\.(\d{4})\s*$", s)  # DD.MM.YYYY
        if m:
            d, mth, y = map(int, m.groups())
            return dt.date(y, mth, d)
        m = re.match(r"^\s*(\d{4})-(\d{2})-(\d{2})\s*$", s)    # YYYY-MM-DD
        if m:
            y, mth, d = map(int, m.groups())
            return dt.date(y, mth, d)
        raise ValueError(f"Ungültiges Datum: '{s}' (DD.MM.YYYY oder YYYY-MM-DD)")

    @staticmethod
    def _parse_time(s: str) -> Optional[dt.time]:
        s = s.strip()
        if s == "-" or not s:
            return None
        m = re.match(r"^\s*(\d{2}):(\d{2})\s*$", s)
        if m:
            hh, mm = map(int, m.groups())
            return dt.time(hh, mm)
        m = re.match(r"^\s*(\d{2}):(\d{2}):(\d{2})\s*$", s)
        if m:
            hh, mm, ss = map(int, m.groups())
            return dt.time(hh, mm, ss)
        raise ValueError(f"Ungültige Zeit: '{s}' (HH:MM oder HH:MM:SS)")

    @staticmethod
    def _parse_ue_line(s: str) -> (int, Optional[int]):
        s = s.strip()
        m = re.match(r"^\s*(\d+)\s*(?:\((.*?)\))?\s*$", s)
        if not m:
            raise ValueError(f"Ungültiges UE-Format: '{s}'")
        ue = int(m.group(1))
        rest = m.group(2) or ""
        gesamt_ue = None
        m2 = re.search(r"Gesamt-UE\s*:\s*(\d+)", rest)
        if m2:
            gesamt_ue = int(m2.group(1))
        return ue, gesamt_ue

    def get_coachname(self) -> Tuple[str, str]:
        ar = self.coach.split(',')
        vorname = ar[0].strip()
        nachname = ar[1].strip()

        return vorname, nachname


    def get_teilnehmername(self) -> Tuple[str, str]:
        ar = self.teilnehmer.split(',')
        vorname = ar[0].strip()
        nachname = ar[1].strip()

        return vorname, nachname

    def get_zeitraumstart_str(self):
        return CoachingTermin._fmt_date(self.zeitraum_start)

    def get_datum_str(self):
        return CoachingTermin._fmt_date(self.zeitraum_start)


    def __str__(self):
        def fmt(val):
            return str(val) if (val is not None and str(val).strip()) else "-"
        return (
            "CoachingTermin:\n"
            f"  Coach:        {fmt(self.coach)}\n"
            f"  Teilnehmer:   {fmt(self.teilnehmer)}\n"
            f"  Datum:        {self._fmt_date(self.datum)}\n"
            f"  Startzeit:    {self._fmt_time(self.uhrzeit_start)}\n"
            f"  Endzeit:      {self._fmt_time(self.uhrzeit_ende)}\n"
            f"  UE:           {self.ue} (Gesamt-UE: {self.gesamt_ue})\n"
            f"  Maßnahme:     {fmt(self.massnahme_name)}\n"
            f"  Maßnahmenummer: {fmt(self.massnahme_nummer)}\n"
            f"  Zeitraum:     {self._fmt_date(self.zeitraum_start)} bis {self._fmt_date(self.zeitraum_ende)}\n"
            f"  Ort:          {fmt(self.ort)}\n"
            f"  Bemerkung:    {self._indent_multiline(self.bemerkung, indent='')}"
        )

    @classmethod
    def from_text(cls, block: str) -> "CoachingTermin":
        """
        Mehrzeilige Bemerkung wird bis zur nächsten Überschrift gesammelt.
        Überschriften sind eindeutig und kommen nicht in Werten vor.
        """
        if "CoachingTermin:" not in block:
            raise ValueError("Block enthält keinen 'CoachingTermin:'-Header.")

        # feste Überschriften in exakt dieser Schreibweise:
        headers = ("Coach", "Teilnehmer", "Datum", "Startzeit", "Endzeit",
                   "UE", "Maßnahme", "Maßnahmenummer", "Zeitraum", "Ort", "Bemerkung")
        header_re = re.compile(rf"^\s*({'|'.join(headers)})\s*:\s*(.*)$")

        fields = {h: None for h in headers}

        lines = block.splitlines()
        # finde Startzeile des Blocks
        try:
            start_idx = next(i for i, ln in enumerate(lines) if ln.strip().startswith("CoachingTermin:"))
        except StopIteration:
            raise ValueError("Kein 'CoachingTermin:' gefunden.")
        i = start_idx + 1

        current_key = None
        buffer = []

        def flush():
            nonlocal buffer, current_key
            if current_key is not None:
                val = "\n".join(buffer).rstrip()
                fields[current_key] = val
            buffer = []
            current_key = None

        while i < len(lines):
            line = lines[i]
            m = header_re.match(line.strip())
            if m:
                # neue Überschrift
                flush()
                current_key = m.group(1)
                first_val = m.group(2)
                buffer = [first_val] if first_val is not None else [""]
            else:
                # falls wir bereits in einem Feld sind, hänge Zeile an (mehrzeilige Bemerkung)
                if current_key is not None:
                    buffer.append(line.rstrip())
                # sonst ignorieren (Zwischenüberschriften, leere Dekozeilen)
            i += 1
        flush()

        # Pflichtfelder da?
        # Maßnahme-Felder sind optional, damit ältere bereits erzeugte
        # Terminblöcke weiterhin eingelesen werden können.
        required_headers = tuple(h for h in headers if h not in ("Maßnahme", "Maßnahmenummer"))
        missing = [k for k in required_headers if fields[k] is None]
        if missing:
            raise ValueError(f"Fehlende Felder im Block: {', '.join(missing)}")

        # Namen "Vorname, Nachname"
        def split_name(s: str, feldname: str):
            s = (s or "").strip()
            if s == "-" or not s:
                return "", ""
            parts = [p.strip() for p in s.split(",")]
            if len(parts) != 2:
                raise ValueError(f"Ungültiges Namensformat in '{feldname}': '{s}' (erwartet 'Vorname, Nachname')")
            return parts[0], parts[1]

        coach_vor, coach_nach = split_name(fields["Coach"], "Coach")
        tn_vor, tn_nach = split_name(fields["Teilnehmer"], "Teilnehmer")

        datum = cls._parse_date(fields["Datum"])
        uhrzeit_start = cls._parse_time(fields["Startzeit"])
        ue, gesamt_ue = cls._parse_ue_line(fields["UE"])

        # Zeitraum "A bis B"
        z_text = (fields["Zeitraum"] or "").strip()
        z_match = re.match(r"^(.*?)\s+bis\s+(.*)$", z_text)
        if not z_match:
            raise ValueError(f"Ungültiges Zeitraum-Format: '{z_text}' (erwartet 'A bis B')")
        z_start = cls._parse_date(z_match.group(1))
        z_ende = cls._parse_date(z_match.group(2))

        # Ort normalisieren. Bekannte Raumangaben bleiben erhalten,
        # damit beim erneuten Speichern keine Raumzuweisung verloren geht.
        ort = (fields["Ort"] or "").strip()
        if ort == "-" or not ort:
            ort = ""
        elif ort.lower().startswith("onl"):
            ort = "Online"
        elif ort.lower().startswith("präs"):
            # Nur reines "Präsens/Präsenz" vereinheitlichen.
            # Standort-/Raumangaben wie "... - Raum A" unverändert lassen.
            if "raum" not in ort.lower() and "zimmermannstr." not in ort.lower() and "mierendorffplatz" not in ort.lower() and "ludwigskirchplatz" not in ort.lower():
                ort = "Präsens"

        # Mehrzeilige Bemerkung (kann "-" sein)
        bemerkung_raw = fields["Bemerkung"] or ""
        bemerkung = "" if bemerkung_raw.strip() == "-" else bemerkung_raw

        massnahme_name = (fields["Maßnahme"] or "").strip()
        if massnahme_name == "-":
            massnahme_name = ""
        massnahme_nummer = (fields["Maßnahmenummer"] or "").strip()
        if massnahme_nummer == "-":
            massnahme_nummer = ""

        return cls(
            coach_vorname=coach_vor,
            coach_nachname=coach_nach,
            teilnehmer_vorname=tn_vor,
            teilnehmer_nachname=tn_nach,
            datum=datum,
            uhrzeit_start=uhrzeit_start,
            ue=ue,
            gesamt_ue=gesamt_ue or 0,
            zeitraum_start=z_start,
            zeitraum_ende=z_ende,
            ort=ort,
            bemerkung=bemerkung,
            massnahme_name=massnahme_name,
            massnahme_nummer=massnahme_nummer,
            kalender_id="",
        )

    @classmethod
    def parse_many(cls, text: str) -> List["CoachingTermin"]:
        """Extrahiert alle CoachingTermin-Blöcke (mit mehrzeiliger Bemerkung)."""
        lines = text.splitlines()
        blocks = []
        start = None
        for idx, ln in enumerate(lines):
            if ln.strip().startswith("CoachingTermin:"):
                if start is not None:
                    blocks.append("\n".join(lines[start:idx]))
                start = idx
        if start is not None:
            blocks.append("\n".join(lines[start:]))

        result = []
        for b in blocks:
            result.append(cls.from_text(b))
        return result


    def calculatePause(self):
        if int(self.ue) > 4:
            return 15
        else:
            return 0

    def __eq__(self, other):
        if not isinstance(other, CoachingTermin):
            return NotImplemented
        return (
            self.coach == other.coach and
            self.teilnehmer == other.teilnehmer and
            self.datum == other.datum and
            self.uhrzeit_start == other.uhrzeit_start and
            self.uhrzeit_ende == other.uhrzeit_ende and
            self.ort == other.ort
        )


# import datetime as dt
# from typing import List, Tuple

class CoachingTermineAmGleichenTag:

    def __init__(
        self,
        coaching_tag: CoachingTermin,
        coaching_zeit_limit_start: dt.datetime,
        coaching_zeit_limit_ende: dt.datetime,
        kollision: int = 0,   # <— NEU: gewünschte Kollisionsstufe (Standard 0)
        relative_woche: int = -1,
        wochentag: str = "",
    ):
        self.datum = coaching_tag.datum
        self.coaching_tage = [coaching_tag]

        # unverändert: Zeiten des Tages als dt.time
        self.coaching_zeitraeume_am_tag = [(coaching_tag.uhrzeit_start, coaching_tag.uhrzeit_ende)]

        self.coaching_zeit_limit_start_str = coaching_zeit_limit_start.strftime("%H:%M")
        self.coaching_zeit_limit_ende_str = coaching_zeit_limit_ende.strftime("%H:%M")

        self.freie_zeitraueme_mit_minuten: List[Tuple[str, str, int]] = []
        # NEU: non-strict Ergebnisliste (Vereinigung für ≤ k)
        self.freie_zeitraueme_mit_minuten_non_strict: List[Tuple[str, str, int]] = []

        self.coaching_zeitraeume_am_tag_compact = []  # legacy Feld bleibt bestehen
        self.max_freie_minuten = 0
        self.max_freie_minuten_non_strict = 0

        # NEU: gewünschte Kollisionsstufe (ohne Signatur zu ändern)
        # 0 => niemand belegt; 1 => genau eine Belegung; usw.
        self.kollision = kollision

        self.relative_woche: int = -1       # wird spaeter gesetzt
        self.wochentag: str = ""

        self.max_freie_ue_non_strict= None


    def __str__(self):
        def fmt(val):
            return str(val) if val is not None and str(val).strip() else "-"

        coach_name = fmt(self.coaching_tage[0].coach) if self.coaching_tage else "-"
        datum_str = str(self.datum) if self.datum else "-"

        zeitraeume_str = []
        for termin in self.coaching_tage:
            start = termin.uhrzeit_start.strftime("%H:%M") if termin.uhrzeit_start else "-"
            ende = termin.uhrzeit_ende.strftime("%H:%M") if termin.uhrzeit_ende else "-"
            teilnehmer = fmt(termin.teilnehmer)
            zeitraeume_str.append(f"    {start}–{ende} | {teilnehmer}")

        limit_start = self.coaching_zeit_limit_start_str if self.coaching_zeit_limit_start_str else "-"
        limit_ende = self.coaching_zeit_limit_ende_str if self.coaching_zeit_limit_ende_str else "-"

        return (
            f"CoachingTag {datum_str} – Coach: {coach_name}\n"
            f"  Zeitlimit: {limit_start}–{limit_ende}\n"
            f"  Zeiträume:\n" + "\n".join(zeitraeume_str)
        )

    def __repr__(self):
        try:
            datum_str = str(self.datum) if self.datum else "Kein Datum"
            anzahl_termine = len(self.coaching_tage) if self.coaching_tage else 0
            coach_name = "Unbekannt"
            if self.coaching_tage and len(self.coaching_tage) > 0:
                first_termin = self.coaching_tage[0]
                if hasattr(first_termin, 'coach') and first_termin.coach:
                    coach_name = str(first_termin.coach)[:20]
            zeitlimit = f"{self.coaching_zeit_limit_start_str}-{self.coaching_zeit_limit_ende_str}"


            return f"CoachingTag({datum_str}, Coach: {coach_name}, wochentag={self.wochentag}, relative_woche={self.relative_woche}, anzahl_termine={anzahl_termine}, Zeit: {zeitlimit}, k={self.kollision})"
        except Exception as e:
            return f"CoachingTermineAmGleichenTag(Error: {str(e)[:30]})"

    def sort_coaching_zeitraeume_am_tag(self):
        self.coaching_zeitraeume_am_tag.sort(key=lambda x: (self.zeit_zu_minuten(x[0]), self.zeit_zu_minuten(x[1])))

    def add_if_same_day(self, coaching_tag):
        if self.datum == coaching_tag.datum:
            self.coaching_tage.append(coaching_tag)
            self.coaching_zeitraeume_am_tag.append((coaching_tag.uhrzeit_start, coaching_tag.uhrzeit_ende))

    # ---------- Zeit-Helfer ----------
    @staticmethod
    def zeit_zu_minuten(zeit_val) -> int:
        """Akzeptiert 'HH:MM' oder dt.time."""
        if isinstance(zeit_val, dt.time):
            return zeit_val.hour * 60 + zeit_val.minute
        if isinstance(zeit_val, str):
            stunden, minuten = map(int, zeit_val.split(':'))
            return stunden * 60 + minuten
        raise TypeError(f"Zeittyp nicht unterstützt: {type(zeit_val)}")

    @staticmethod
    def minuten_zu_zeit(minuten: int) -> str:
        stunden = minuten // 60
        mins = minuten % 60
        return f"{stunden:02d}:{mins:02d}"

    # ---------- Legacy: Zusammenfassen & Komplement (für k=0 früher genutzt) ----------
    def bereinige_zeitraeume(self):
        zeiten = []
        for start, ende in self.coaching_zeitraeume_am_tag_compact:
            zeiten.append((self.zeit_zu_minuten(start), self.zeit_zu_minuten(ende)))

        zeiten.sort()

        bereinigt = []
        for start, ende in zeiten:
            if not bereinigt:
                bereinigt.append((start, ende))
            else:
                last_start, last_end = bereinigt[-1]
                if start <= last_end:
                    bereinigt[-1] = (last_start, max(last_end, ende))
                elif any(start >= s and ende <= e for s, e in bereinigt):
                    continue
                else:
                    bereinigt.append((start, ende))

        self.coaching_zeitraeume_am_tag_compact = [
            (self.minuten_zu_zeit(start), self.minuten_zu_zeit(ende)) for start, ende in bereinigt
        ]

    def berechne_freie_zeitraeume(self) -> List[Tuple[str, str, int]]:
        tag_start_minuten = self.zeit_zu_minuten(self.coaching_zeit_limit_start_str)
        tag_ende_minuten = self.zeit_zu_minuten(self.coaching_zeit_limit_ende_str)

        belegte_zeiten = []
        for start_zeit, end_zeit in self.coaching_zeitraeume_am_tag_compact:
            start_min = self.zeit_zu_minuten(start_zeit)
            end_min = self.zeit_zu_minuten(end_zeit)

            if start_min < tag_start_minuten or end_min > tag_ende_minuten or start_min >= end_min:
                raise ValueError(f"Ungültiger Zeitraum: {start_zeit}-{end_zeit}")

            belegte_zeiten.append((start_min, end_min))

        belegte_zeiten.sort()
        freie_zeitraeume = []
        aktuelle_zeit = tag_start_minuten

        for start_min, end_min in belegte_zeiten:
            if aktuelle_zeit < start_min:
                dauer = start_min - aktuelle_zeit
                freie_zeitraeume.append((aktuelle_zeit, start_min, dauer))
            aktuelle_zeit = max(aktuelle_zeit, end_min)

        if aktuelle_zeit < tag_ende_minuten:
            dauer = tag_ende_minuten - aktuelle_zeit
            freie_zeitraeume.append((aktuelle_zeit, tag_ende_minuten, dauer))

        return [(self.minuten_zu_zeit(a), self.minuten_zu_zeit(b), d) for a, b, d in freie_zeitraeume]

    # ---------- NEU: Kollision-basierte Segmente (genau k Überlappungen) ----------
    def _clamped_interval_minutes(self) -> Tuple[int, int, List[Tuple[int, int]]]:
        """Schneidet alle Coach-Zeiträume auf das Tagesfenster zu und gibt Minuten zurück."""
        L = self.zeit_zu_minuten(self.coaching_zeit_limit_start_str)
        R = self.zeit_zu_minuten(self.coaching_zeit_limit_ende_str)

        intervals: List[Tuple[int, int]] = []
        for start, ende in self.coaching_zeitraeume_am_tag:
            if start is None or ende is None:
                continue
            s = self.zeit_zu_minuten(start)
            e = self.zeit_zu_minuten(ende)
            if e <= L or s >= R:
                continue
            s = max(s, L)
            e = min(e, R)
            if s < e:
                intervals.append((s, e))
        return L, R, intervals

    def _segments_with_exact_overlap(self, k: int) -> List[Tuple[int, int]]:
        """Liefert alle [a,b) mit genau k gleichzeitigen Belegungen innerhalb [L,R)."""
        L, R, intervals = self._clamped_interval_minutes()
        if k < 0:
            return []

        # aktive zu L
        active_at_L = sum(1 for s, e in intervals if s <= L < e)

        # Ereignisse
        events = {}
        for s, e in intervals:
            events[s] = events.get(s, 0) + 1
            events[e] = events.get(e, 0) - 1

        time_points = sorted({L, R, *[t for t in events.keys() if L < t < R]})

        segs: List[Tuple[int, int]] = []
        cur = active_at_L
        prev = L

        for t in time_points[1:]:
            if prev < t and cur == k:
                segs.append((prev, t))
            # Status am rechten Rand aktualisieren
            cur += events.get(t, 0)
            prev = t

        # --- NEU: aneinanderstoßende Segmente zusammenführen ---
        if segs:
            merged: List[Tuple[int, int]] = [segs[0]]
            for s, e in segs[1:]:
                if merged[-1][1] == s:  # exakt anstoßend
                    merged[-1] = (merged[-1][0], e)
                else:
                    merged.append((s, e))
            segs = merged
        # -------------------------------------------------------

        return segs

    def set_freie_zeitraeume(self):
        """
        Setzt self.freie_zeitraueme_mit_minuten auf die Segmente mit GENAU self.kollision
        gleichzeitigen Belegungen im Tagesfenster.

        Hinweis: Die alten Methoden bereinige_zeitraeume/berechne_freie_zeitraeume bleiben
        erhalten (Komplement-Logik für k=0), werden hier aber nicht mehr benötigt.
        """
        # legacy-Feld befüllen (nur zur Transparenz/Kompatibilität, keine fachliche Nutzung)
        self.coaching_zeitraeume_am_tag_compact = []
        L = self.zeit_zu_minuten(self.coaching_zeit_limit_start_str)
        R = self.zeit_zu_minuten(self.coaching_zeit_limit_ende_str)
        for s, e in self.coaching_zeitraeume_am_tag:
            if s is None or e is None:
                continue
            sm = max(self.zeit_zu_minuten(s), L)
            em = min(self.zeit_zu_minuten(e), R)
            if sm < em:
                self.coaching_zeitraeume_am_tag_compact.append(
                    (self.minuten_zu_zeit(sm), self.minuten_zu_zeit(em))
                )

        segs = self._segments_with_exact_overlap(self.kollision)

        self.freie_zeitraueme_mit_minuten = [
            (self.minuten_zu_zeit(a), self.minuten_zu_zeit(b), b - a)
            for (a, b) in segs if b > a
        ]

        self.max_freie_minuten = max((d for _, _, d in self.freie_zeitraueme_mit_minuten), default=0)


    # Hilfsfunktion: Segmente mit ÜBERLAPPUNG <= x (Union), im Minutenraster
    def _segments_with_at_most_overlap(self, x: int) -> List[Tuple[int, int]]:
        """
        Liefert die Vereinigung aller [a,b) mit Überlappungsgrad <= x innerhalb des Tagesfensters.
        Ergebnis ist bereits "stitch-merged" (aneinanderstoßende Stücke zusammengeführt).
        """
        L, R, intervals = self._clamped_interval_minutes()
        if x < 0:
            return []

        # aktive Intervalle genau bei L
        active_at_L = sum(1 for s, e in intervals if s <= L < e)

        # Ereignisse an Start/Ende sammeln
        events = {}
        for s, e in intervals:
            events[s] = events.get(s, 0) + 1
            events[e] = events.get(e, 0) - 1

        time_points = sorted({L, R, *[t for t in events.keys() if L < t < R]})

        segs: List[Tuple[int, int]] = []
        cur = active_at_L
        prev = L

        for t in time_points[1:]:
            # [prev, t) konstant
            if prev < t and cur <= x:
                segs.append((prev, t))
            # Status auf der rechten Seite von t aktualisieren
            cur += events.get(t, 0)
            prev = t

        # aneinanderstoßende Stücke zusammenführen
        if segs:
            merged: List[Tuple[int, int]] = [segs[0]]
            for s, e in segs[1:]:
                if merged[-1][1] == s:
                    merged[-1] = (merged[-1][0], e)
                else:
                    merged.append((s, e))
            segs = merged

        return segs

    def set_freie_zeitraeume_non_strict(self, max_k: int = -1) -> List[Tuple[str, str, int]]:
        """
        Befüllt und gibt self.freie_zeitraueme_mit_minuten_non_strict zurück:
        die (zusammengefasste) Vereinigung aller Zeitsegmente mit Überlappung <= max_k.
        Wenn max_k None, wird self.kollision verwendet.
        """
        if max_k < 0:
            max_k = self.kollision

        segs = self._segments_with_at_most_overlap(max_k)

        self.freie_zeitraueme_mit_minuten_non_strict = [
            (self.minuten_zu_zeit(a), self.minuten_zu_zeit(b), b - a)
            for (a, b) in segs if b > a
        ]

        self.max_freie_minuten_non_strict = max((d for _, _, d in self.freie_zeitraueme_mit_minuten_non_strict), default=0)
        return self.freie_zeitraueme_mit_minuten_non_strict


def _norm_name(s: str) -> str:
    # Leerraum normalisieren, doppelte Kommas o.ä. glätten, Kleinschreibung
    s = (s or "").strip()
    s = re.sub(r"\s+", " ", s)
    s = s.replace("–", "-")
    return s.casefold()  # robust gegen Groß/Kleinschreibung

def termin_key(t) -> tuple:
    return (
        _norm_name(t.coach),
        _norm_name(t.teilnehmer),
        t.datum,  # dt.date
        t.uhrzeit_start,  # dt.time
        t.uhrzeit_ende,  # dt.time
    )

def same_termin(a, b) -> bool:
    return termin_key(a) == termin_key(b)

def _round_time_to_min(t):
    return None if t is None else t.replace(second=0, microsecond=0)



def add_and_get_parent_class(termin: CoachingTermin,
                             guppierte_coaching_tage: List[CoachingTermineAmGleichenTag],
                             coaching_zeit_limit_start: dt.datetime,
                             coaching_zeit_limit_ende: dt.datetime
                             ):
    """

    :return: new class or existing class, adds current coaching termin to right element
    """

    # CoachingTermineAmGleichenTag obj mit gleichem Datum wie termin existiert bereits
    for ctag in guppierte_coaching_tage:
        if ctag.datum == termin.datum:
            ctag.add_if_same_day(termin)
            return guppierte_coaching_tage


    # CoachingTermineAmGleichenTag obj mit gleichem Datum wie termin existiert noch nicht - neu hinzufügen
    guppierte_coaching_tage.append(CoachingTermineAmGleichenTag(termin, coaching_zeit_limit_start, coaching_zeit_limit_ende))
    return guppierte_coaching_tage