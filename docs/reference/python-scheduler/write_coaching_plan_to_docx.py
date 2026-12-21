# -*- coding: utf-8 -*-
"""
Schreibt einen Coaching-Plan in ein DOCX auf Basis einer Template-Datei.

- Erstellt Dateinamen gemäß:
  coach_vorname_coach_nachname_teilnehmer_vorname_teilnehmer_nachname_coaching_start_zeitraum_ue_gesamt.docx
- Füllt die erste Tabelle der Template-Datei zeilenweise mit Terminen
- Entfernt am Ende leere Tabellen (z. B. auf Folgeseiten)
"""

from __future__ import annotations
import os
import re
import datetime as dt
from typing import List, Optional, TYPE_CHECKING

# Tipp: passe den Import-Pfad an deine Struktur an
# z.B. from Backend.models import CoachingTermin, fmt_date
try:
    from models import CoachingTermin  # im selben Ordner
except Exception:
    from Backend.models import CoachingTermin  # alternative Struktur

from docx import Document
from docx.table import _Cell, Table
from docx.oxml.shared import qn
from docx.oxml import OxmlElement


# ----------------- kleine Helfer -----------------

def _fmt_date(d: Optional[dt.date]) -> str:
    return d.strftime("%d.%m.%Y") if isinstance(d, dt.date) else "-"

def _fmt_time(t: Optional[dt.time]) -> str:
    return t.strftime("%H:%M") if isinstance(t, dt.time) else "-"

def _slug(s: str) -> str:
    s = (s or "").strip()
    s = s.replace(" ", "_")
    s = re.sub(r"[^A-Za-z0-9_.-]", "_", s)
    s = re.sub(r"_+", "_", s)
    return s.strip("_")

def _split_name(name: str) -> tuple[str, str]:
    """
    Erwartet 'Vorname, Nachname'. Gibt ('Vorname','Nachname') zurück.
    Sonst: ('','').
    """
    if not name or "," not in name:
        return "", ""
    a, b = [p.strip() for p in name.split(",", 1)]
    return a, b

def _coaching_start(plan: List[CoachingTermin]) -> Optional[dt.date]:
    dates = [t.datum for t in plan if t.datum is not None]
    return min(dates) if dates else None

def _gesamt_ue(plan: List[CoachingTermin], fallback: int = 0) -> int:
    # Wenn jedes Element gesamt_ue trägt, nimm den max/letzten sinnvollen Wert,
    # sonst summiere ue.
    vals = [int(getattr(t, "gesamt_ue", 0) or 0) for t in plan]
    if any(vals):
        # Manche setzen gesamt_ue auf allen Terminen gleich – nimm den größten
        return max(vals)
    return sum(int(t.ue or 0) for t in plan) or fallback

def _delete_table(doc: Document, table: Table) -> None:
    tbl = table._element
    tbl.getparent().remove(tbl)

def _table_is_empty(table: Table) -> bool:
    # Eine Tabelle ist "leer", wenn alle Zellen (getrimmte) leere Strings haben.
    for row in table.rows:
        for cell in row.cells:
            if cell.text and cell.text.strip():
                return False
    return True

def _prune_trailing_empty_tables(doc: Document) -> None:
    """
    Löscht Tabellen **am Ende** des Dokuments, solange sie leer sind.
    (Wenn die Template mehrere leere Tabellen für Folgeseiten hat.)
    """
    # Wir gehen von hinten nach vorn und löschen, bis die erste nicht-leere Tabelle kommt.
    for table in list(reversed(doc.tables)):
        if _table_is_empty(table):
            _delete_table(doc, table)
        else:
            break

def _ensure_header_row(table: Table, headers: List[str]) -> None:
    """
    Sorgt dafür, dass die erste Zeile Header enthält. Wenn leer, befüllen.
    """
    if not table.rows:
        table.add_row()
    first = table.rows[0]
    if len(first.cells) < len(headers):
        # einfache Sicherung: Zeile neu aufbauen per Merge/Append ist komplex – hier minimal:
        pass
    # Nur schreiben, wenn sie leer ist:
    empty = all(not (c.text or "").strip() for c in first.cells)
    if empty:
        for i, h in enumerate(headers):
            if i < len(first.cells):
                first.cells[i].text = h

def _append_row(table: Table, values: List[str]) -> None:
    row = table.add_row()
    for i, v in enumerate(values):
        if i < len(row.cells):
            row.cells[i].text = v

# ----------------- Hauptfunktion -----------------



def write_coaching_plan_to_docx(
    plan: List["CoachingTermin"],
    template_path: str,
    output_dir: str,
    gesamt_ue_fallback: int = 0,
    place_location_in_customer_col: bool = False,  # ← NEU
) -> str:
    # ... (unverändert: Laden, Helpers, Filename-Bau etc.)

    doc = Document(template_path)
    table = doc.tables[0] if doc.tables else doc.add_table(rows=1, cols=6)

    def _fmt_date(d: Optional[dt.date]) -> str: return d.strftime("%d.%m.%Y") if d else "-"
    def _fmt_time(t: Optional[dt.time]) -> str: return t.strftime("%H:%M") if t else "-"

    # Spalten dynamisch erkennen: 5 = Datum/Start/Ende/UE/Kunde(Kundin), 6 = +Ort separat
    num_cols = len(table.rows[0].cells) if table.rows else 6
    if num_cols == 5:
        headers = ["Datum", "Start", "Ende", "UE", "Kunde/Kundin"]
    else:
        headers = ["Datum", "Start", "Ende", "UE", "Ort", "Teilnehmer"]

    # Header nur setzen, wenn leer
    if not table.rows:
        table.add_row()
    if all(not c.text.strip() for c in table.rows[0].cells):
        for i, h in enumerate(headers):
            if i < len(table.rows[0].cells):
                table.rows[0].cells[i].text = h

    plan_sorted = sorted(plan, key=lambda t: (t.datum or dt.date.min, t.uhrzeit_start or dt.time(0, 0)))

    for t in plan_sorted:
        row = table.add_row().cells
        if num_cols == 5:
            # Ort in Kunde/Kundin integrieren (immer sinnvoll, Template hat kein Ort-Feld)
            kunde_cell = f"{t.teilnehmer or ''}"
            if t.ort:
                kunde_cell += f" ({t.ort})"
            values = [
                _fmt_date(t.datum),
                _fmt_time(t.uhrzeit_start),
                _fmt_time(t.uhrzeit_ende),
                str(int(t.ue or 0)),
                kunde_cell,
            ]
        else:
            # 6 Spalten: optional Ort zusätzlich in Teilnehmer-Spalte aufnehmen
            teilnehmer_cell = f"{t.teilnehmer or ''}"
            if place_location_in_customer_col and t.ort:
                teilnehmer_cell += f" ({t.ort})"
            values = [
                _fmt_date(t.datum),
                _fmt_time(t.uhrzeit_start),
                _fmt_time(t.uhrzeit_ende),
                str(int(t.ue or 0)),
                t.ort or "",
                teilnehmer_cell,
            ]
        for i, v in enumerate(values):
            if i < len(row):
                row[i].text = v

    # ... (unverändert: leere Tabellen am Dokumentende entfernen, Dateinamen bauen & speichern)



    # Leere Tabellen am Ende entfernen (Template-Folgetabellen)
    _prune_trailing_empty_tables(doc)

    # Dateinamen bauen
    coach_vn, coach_nn = _split_name(plan_sorted[0].coach)
    tn_vn, tn_nn = _split_name(plan_sorted[0].teilnehmer)
    start_date = _coaching_start(plan_sorted)
    start_str = _fmt_date(start_date) if start_date else "-"
    gesamt_ue = _gesamt_ue(plan_sorted, fallback=gesamt_ue_fallback)

    filename = f"{_slug(coach_vn)}_{_slug(coach_nn)}_" \
               f"{_slug(tn_vn)}_{_slug(tn_nn)}_" \
               f"{_slug(start_str)}_" \
               f"UE_{gesamt_ue}.docx"

    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, filename)
    doc.save(out_path)
    return out_path

def test():
    s = """
    CoachingTermin:
  Coach:        Beispiele, Coach
  Teilnehmer:   Mira, Müller
  Datum:        27.12.2023
  Startzeit:    13:00
  Endzeit:      17:00
  UE:           5
  Zeitraum:     23.12.2023 bis 23.02.2024
  Ort:          Präsens
  Bemerkung:    -

CoachingTermin:
  Coach:        Beispiele, Coach
  Teilnehmer:   Mira, Müller
  Datum:        28.12.2023
  Startzeit:    13:00
  Endzeit:      17:00
  UE:           5
  Zeitraum:     23.12.2023 bis 23.02.2024
  Ort:          Online
  Bemerkung:    -

CoachingTermin:
  Coach:        Beispiele, Coach
  Teilnehmer:   Mira, Müller
  Datum:        29.12.2023
  Startzeit:    13:00
  Endzeit:      17:00
  UE:           5
  Zeitraum:     23.12.2023 bis 23.02.2024
  Ort:          Online
  Bemerkung:    -

CoachingTermin:
  Coach:        Beispiele, Coach
  Teilnehmer:   Mira, Müller
  Datum:        02.01.2024
  Startzeit:    13:00
  Endzeit:      17:00
  UE:           5
  Zeitraum:     23.12.2023 bis 23.02.2024
  Ort:          Online
  Bemerkung:    -
    """