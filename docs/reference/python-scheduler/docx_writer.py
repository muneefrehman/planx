# Backend/docx_writer.py
import os

from typing import Optional, List

import json
import datetime as dt
from pathlib import Path  # neu


from docx import Document
from docx.shared import Pt
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

import warnings

import constants
from Backend.models import CoachingTermin
import re




def get_sample_text():
    sample_text = """CoachingTermin:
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
    return sample_text




def insert_rich_text(cell, content):
    paragraph = cell.paragraphs[0]
    paragraph.clear()  # remove existing content
    run = paragraph.add_run(content)
    run.font.name = 'Calibri'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    run.font.size = Pt(11)



def insert_rich_text_center(cell, content: str):
    """
    Fügt formatierten Text (Calibri, 11pt) zentriert in die Zelle ein.
    """
    paragraph = cell.paragraphs[0]
    paragraph.clear()  # bestehenden Inhalt löschen
    run = paragraph.add_run(content)
    run.font.name = 'Calibri'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    run.font.size = Pt(11)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

def insert_rich_text_left(cell, content: str):
    """
    Fügt formatierten Text (Calibri, 11pt) linksbündig in die Zelle ein.
    """
    paragraph = cell.paragraphs[0]
    paragraph.clear()
    run = paragraph.add_run(content)
    run.font.name = 'Calibri'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    run.font.size = Pt(11)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def get_path(p) -> str:
    """
    Gibt einen absoluten Pfad zurück.
    - p darf str oder Path sein
    - Absolute Pfade werden 1:1 (normalisiert) zurückgegeben
    - Relative Pfade werden relativ zu diesem Modulordner aufgelöst
    """
    if p is None:
        raise ValueError("get_path: Pfad ist None")
    s = str(p).strip().strip('"').strip("'")
    # Normale Windows/Unix-Slashes zulassen
    s = s.replace("/", os.sep)

    pp = Path(s)
    if pp.is_absolute():
        return str(pp.resolve())

    base = Path(__file__).resolve().parent
    return str((base / pp).resolve())


def get_path0(relative_file_path):
    # Get the absolute path of the current directory
    current_directory = os.path.normpath(os.path.abspath(os.path.dirname(__file__)))
    """
    # print("current_directory", current_directory)
    # print("relative_file_path", relative_file_path)
    """

    # Construct the absolute path to the file using the current directory and the relative file path
    """
    # print("absolute_file_path", absolute_file_path)

        print("current_directory ", current_directory)
    print("os.path.normpath(relative_file_path) ", )
    """

    next_dir = os.path.normpath(relative_file_path)

    if current_directory[-1] == "\\" and next_dir[0] == "\\":
        return current_directory + next_dir[-1:0]
    elif current_directory[-1] != "\\" and next_dir[0] != "\\":
        return current_directory + "\\" + next_dir
    else:
        return current_directory + next_dir
    # return current_directory+"/"+relative_file_path

def get_dict(text):
    """

    :param text: str: {"Vermittelte Inhalte":"Text", "Hinweise und Bemerkungen":"Text"}
    :return: dictonary
    example: access values with: ret_value['Vermittelte Inhalte']
    , ret_value['Hinweise und Bemerkungen']
    """
    if isinstance(text, dict):
        return text
    elif isinstance(text, (str, bytes, bytearray)):
        return json.loads(text, strict=False)
    else:
        raise TypeError(f'get_dict erwartet str, bytes oder dict, erhielt: {type(text)}')





def _cell_is_effectively_empty(text: str) -> bool:
    """
    Behandelt Zellen als leer, wenn nur Whitespace, NBSP, Zero-Width o.ä. enthalten ist.
    """
    if text is None:
        return True
    # Entferne Whitespaces inkl. NBSP (\u00A0) und Zero-Width (\u200B-\u200D)
    cleaned = re.sub(r'[\s\u00A0\u200B-\u200D]+', '', text)
    return cleaned == ''

def delete_empty_tables(document: Document):
    """
    Löscht alle Tabellen, bei denen in der ersten Spalte **alle Datenzeilen** leer sind.
    Ausgenommen sind:
      - Kopfzeilen (Zeile 0 und 1)
      - Fuß-/Signatur-Bereich ab einer Zeile, deren erste Spalte "Kunde/Kundin" oder "Coach" enthält.
    """
    tables_to_delete = []

    for table in document.tables:
        # Wenn Tabelle <= 1 Zeile hat, gilt sie als leer (nur Überschrift)
        if len(table.rows) <= 1:
            tables_to_delete.append(table)
            continue

        # Wir überspringen die ersten zwei Zeilen (Headerbereich deiner Vorlage).
        start_row_index = 2 if len(table.rows) > 2 else 1

        # Optional: am Ende tauchen in deiner Vorlage Zeilen mit "Kunde/Kundin" / "Coach" auf.
        # Ab dort betrachten wir nichts mehr als Datenzeile.
        cutoff_index = None
        for i in range(start_row_index, len(table.rows)):
            first_cell_text = table.rows[i].cells[0].text.strip()
            if first_cell_text.startswith("Kunde/Kundin") or first_cell_text.startswith("Coach"):
                cutoff_index = i
                break

        end_index = cutoff_index if cutoff_index is not None else len(table.rows)

        # Sammle die relevanten "Datenzeilen" (nur erste Spalte)
        data_col_texts = [
            table.rows[i].cells[0].text
            for i in range(start_row_index, end_index)
        ]

        # Eine Tabelle ist "leer", wenn alle relevanten Datenzellen leer sind
        is_empty = all(_cell_is_effectively_empty(t) for t in data_col_texts)

        if is_empty:
            tables_to_delete.append(table)

    # Entfernen in separater Schleife
    for table in tables_to_delete:
        element = table._element
        parent = element.getparent()
        if parent is not None:
            parent.remove(element)

def _paragraph_is_effectively_empty(p: Paragraph) -> bool:
    return _cell_is_effectively_empty(p.text)

def delete_empty_paragraphs_after_last_table(document):
    """
    Entfernt alle leeren Absätze (Paragraphs) NACH der letzten Tabelle im Dokument.
    """
    body = document._element.body
    children = list(body)  # CT_P / CT_Tbl / ggf. andere
    last_tbl_idx = None

    # letzte Tabelle finden
    for idx, child in enumerate(children):
        # robust gegen Namespaces
        if child.tag.endswith('tbl'):
            last_tbl_idx = idx

    if last_tbl_idx is None:
        # keine Tabellen vorhanden -> nichts tun
        return

    # alle Elemente NACH der letzten Tabelle durchgehen
    tail = children[last_tbl_idx + 1 :]
    for child in tail:
        # nur CT_P anfassen
        if child.tag.endswith('p'):
            para = Paragraph(child, document)
            if _paragraph_is_effectively_empty(para):
                body.remove(child)
        # andere Elemente (z. B. sectPr) ignorieren


def fmt_date(d: Optional[dt.date]) -> str:
    return d.strftime("%d.%m.%Y") if isinstance(d, dt.date) else "-"


def fmt_time(t: Optional[dt.time]) -> str:
    return t.strftime("%H:%M") if isinstance(t, dt.time) else "-"


def save_plan_to_docx(data_source: List[CoachingTermin], rel_save_file_path: str, rel_source_docx_file_path: str, show_ort: bool = False):
    """
    Schreibt die Termine in eine DOCX-Datei auf Basis eines Template-DOCX.
    Pfade dürfen absolut oder relativ sein. Relative Pfade werden relativ
    zum Ordner dieser Datei (Backend/) aufgelöst.
    """
    # --- Pfade robust auflösen ---
    base_dir = Path(__file__).resolve().parent

    src_path = Path(rel_source_docx_file_path)
    if not src_path.is_absolute():
        src_path = (base_dir / src_path).resolve()

    dst_path = Path(rel_save_file_path)
    if not dst_path.is_absolute():
        dst_path = (base_dir / dst_path).resolve()

    if not src_path.exists():
        raise FileNotFoundError(f"Template nicht gefunden: {src_path}")

    dst_path.parent.mkdir(parents=True, exist_ok=True)

    # --- Template laden ---
    document = Document(str(src_path))


    if len(document.tables) < 1:
        raise Warning("Die Coaching-Dokumentvorlage hat keine Tabelle! Es wird 1 Tabelle erwartet.")


    data_source_index = 0

    for table_t in document.tables:
        if data_source_index >= len(data_source):
            break
        for row_i in range(2, len(table_t.rows), 1):
            if data_source_index >= len(data_source):
                break

            row = table_t.rows[row_i]
            termin = data_source[data_source_index]

            # get word_docx cells
            datum_feld = row.cells[0]
            zeit_start = row.cells[1]
            zeit_ende = row.cells[2]
            pause = row.cells[3]
            ue = row.cells[4]
            ort = row.cells[5]      # skip todo online oder praesens eintragen
            kunde = ''
            if show_ort:
                kunde = table_t.rows[row_i].cells[6]

            # insert information
            insert_rich_text_center(datum_feld, f"{fmt_date(termin.datum)}")
            insert_rich_text_center(zeit_start, f"{fmt_time(termin.uhrzeit_start)}")
            insert_rich_text_center(zeit_ende, f"{fmt_time(termin.uhrzeit_ende)}")

            ue_val = int(termin.ue)
            if ue_val >= 5:
                pause_val = "15"
            else:
                pause_val = ""

            insert_rich_text_center(pause, f"{pause_val}")
            insert_rich_text_center(ue, f"{ue_val}")
            # insert_rich_text(ort, f"0 {row_i}")
            if show_ort:
                insert_rich_text(kunde, f"{termin.ort}")

            data_source_index += 1

    delete_empty_tables(document)
    delete_empty_paragraphs_after_last_table(document)
    document.save(get_path(rel_save_file_path))

    return rel_save_file_path


def test_write_plan_to_todocx():
    template_path = "../Anwesenheitsliste_leer_2025.docx"
    save_file_path = "../test.docx"

    data_set: List[CoachingTermin] = CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    data_set += CoachingTermin.parse_many(get_sample_text())
    success = save_plan_to_docx(data_set, save_file_path, template_path)
    if constants.DEBUG:
        print(f"dokument saved under: {save_file_path}")



if __name__ == "__main__":
    test_write_plan_to_todocx()



