import re
import unicodedata
from typing import Tuple

_NAME_PATTERN = re.compile(r"^[A-Za-zÄäÖöÜüß-]{2,}$")

def _normalize_nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")

def _clean_and_validate_component(raw: str) -> str:
    s = _normalize_nfc(raw).strip()

    # nur erlaubte Zeichen behalten
    s = re.sub(r"[^A-Za-zÄäÖöÜüß-]", "", s)

    # doppelte Bindestriche reduzieren, Rand-Bindestriche entfernen
    s = re.sub(r"-{2,}", "-", s).strip("-")

    if len(s) < 2:
        raise ValueError(f"Name '{raw}' muss mindestens 2 gültige Zeichen enthalten.")
    if not _NAME_PATTERN.fullmatch(s):
        raise ValueError(
            f"Name '{raw}' enthält unzulässige Zeichen. Erlaubt sind Buchstaben, ÄäÖöÜüß und '-'."
        )

    # Schönschreibung: jedes Segment zwischen '-' Titel-Case
    parts = s.split("-")
    parts = [p[:1].upper() + p[1:].lower() if p else p for p in parts]
    return "-".join(parts)

def make_display_pair(first_name: str, last_name: str) -> str:
    """
    Gibt 'Vorname_Nachname' zurück – bereinigt, validiert und hübsch formatiert.
    """
    f = _clean_and_validate_component(first_name)
    l = _clean_and_validate_component(last_name)
    return f"{f}_{l}"

# Optional: falls du doch eine dateinamenssichere Variante brauchst
def make_filename_safe_pair(first_name: str, last_name: str) -> str:
    """
    Wie oben, aber zusätzlich dateinamen-sicher transliteriert (ä->ae, ß->ss etc.)
    und auf [A-Za-z0-9_-] reduziert.
    """
    disp = make_display_pair(first_name, last_name)

    # Transliteration für deutsche Umlaute/ß
    mapping = str.maketrans({
        "ä":"ae","ö":"oe","ü":"ue","Ä":"Ae","Ö":"Oe","Ü":"Ue","ß":"ss"
    })
    t = disp.translate(mapping)

    # Diakritika entfernen (falls noch vorhanden)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))

    # Auf sichere Zeichen beschränken
    t = re.sub(r"[^A-Za-z0-9_-]", "", t)
    t = re.sub(r"_+", "_", t).strip("_-")
    if not t:
        t = "Unbenannt_Unbenannt"
    return t
