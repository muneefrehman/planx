"""
## Termin ##
Coach: Vorname Nachname
Teilnehmer: Vorname Nachname
UE: 4
Dauer: 3Std 0Min
Uhrzeiten: 12:00-15:00
Davon Pause: 0min
## Maßnahme ##
Coaching Zeitraum: 12.12.2024-01.01.2025
UE-Gesamt: 25
Bemerkungen: -
"""


# from dataclasses import dataclass
import datetime as dt
import re
from typing import Tuple, Optional  # Nur nötig für Python 3.8 oder älter

from Backend.models import CoachingTermin


class Massnahme:
    """
    Alle Events einer Massnahme haben den gleichen Coach, Teilnehmer und Coachingzeitraum
    Sie sind aufsteigend nach Terminen sortiert
    """
    def __init__(self, event):
        self.events = []

def get_events_for_massnahme():
    pass



def normalize_commas(text: str) -> str:
    """
    ersetze alle anderen UTF-8 aehnlichen komma chars durch ein std komma
    :return:
    """
    # Ersetze alle typischen „falschen“ Komma-Zeichen durch ","
    return re.sub(r"[‚¸，﹐､]", ",", text)


def ist_berlin_bb_feiertag(description: str, summary: str) -> bool:
    """
    Zählt bundesweite Feiertage + alle in Berlin oder Brandenburg gültigen Tage (auch halbe).
    Andere regionale oder kulturelle Feiertage werden ausgeschlossen.
    """
    desc = (description or "").lower()
    summ = (summary or "").lower()

    # Gedenktage, kulturelle Tage etc. ausschließen
    ausschluss_keywords = [
        "gedenktag",
        "rosenmontag", "aschermittwoch", "faschingsdienstag",
        "valentinstag", "muttertag", "vatertag",
        "beginn der sommerzeit", "ende der sommerzeit",
        "nikolaustag", "st. martin", "palmsonntag",
        "volkstrauertag", "totensonntag", "advent", "halloween"
    ]

    if any(k in desc or k in summ for k in ausschluss_keywords):
        return False

    # Feiertage zählen, wenn sie entweder bundesweit sind oder in Berlin/Brandenburg gelten
    if "gesetzlicher feiertag" in desc or "halbtägiger feiertag" in desc:
        return True

    # Beispiel: "Feiertag in Baden-Württemberg, Bayern, Berlin, Brandenburg, ..."
    if "feiertag in" in desc:
        bundeslaender = ["berlin", "brandenburg"]
        for land in bundeslaender:
            if land in desc:
                return True
        return False

    # zusätzliche Absicherung: manche regionalen Feiertage haben nur im summary den Hinweis
    if "regionaler feiertag" in summ and ("berlin" in desc or "brandenburg" in desc):
        return True

    return False

# def ist_gesetzlicher_oder_offizieller_feiertag(description: str, summary: str) -> bool:
#     """
#     Filtert echte Feiertage, z. B. bundesweit oder regionale Feiertage,
#     schließt Gedenktage, halbe Tage und Brauchtumstage aus.
#     """
#     desc = (description or "").lower()
#     summ = (summary or "").lower()
#
#     # 1. Ausschluss: Gedenktage, halbe Feiertage, nicht arbeitsfreie Tage
#     ausschluss_keywords = [
#         "gedenktag",
#         "halbtägiger feiertag",
#         "advent",
#         "rosenmontag", "faschingsdienstag", "aschermittwoch",
#         "valentinstag", "muttertag", "vatertag", "halloween",
#         "beginn der sommerzeit", "ende der sommerzeit",
#         "palmsonntag", "nikolaustag", "st. martin", "totensonntag", "volkstrauertag"
#     ]
#     if any(k in desc or k in summ for k in ausschluss_keywords):
#         return False
#
#     # 2. Einschluss: gesetzlicher Feiertag oder flächendeckender regionaler Feiertag
#     einschluss_keywords = [
#         "gesetzlicher feiertag",
#         "feiertag in",  # regionaler Feiertag
#         "regionaler feiertag"  # oft im Summary
#     ]
#     return any(k in desc for k in einschluss_keywords) or "regionaler feiertag" in summ


class Feiertag:
    def __init__(self,
                 datum_start="",
                 datum_end="",
                 summary="",
                 beschreibung=""):

        # datum umwandeln in dd.mm.yyyy
        datum_start_arr = datum_start.split("-")
        self.datum_start = datum_start_arr[-1]+"."+datum_start_arr[-2]+"."+datum_start_arr[-3]
        self.datum_start = self.datum_start.strip()

        # datum umwandeln in dd.mm.yyyy
        datum_end_arr = datum_start.split("-")
        self.datum_ende = datum_end_arr[-1] + "." + datum_end_arr[-2] + "." + datum_end_arr[-3]
        self.datum_ende = self.datum_ende.strip()

        self.beschreibung = beschreibung
        self.zusammenfassung = summary

    def __str__(self):
        def fmt(val):
            return str(val) if str(val).strip() else "-"

        return (
            "CoachingTermin:\n"
            f"  Beginn:        {self.datum_start}\n"
            f"  Ende:   {self.datum_ende}\n"
            f"  Beschreibung:   {self.beschreibung}\n"
            f"  Zusammenfassung:   {self.zusammenfassung}\n"
            )





def _from_google_iso(s: str) -> dt.datetime:
    # Google liefert z.B. "2024-01-02T09:00:00+01:00" oder "...Z"
    s = s.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    return dt.datetime.fromisoformat(s)  # -> aware datetime

def _parse_date_maybe(s: str) -> Optional[dt.date]:
    # akzeptiert "-" oder "", "YYYY-MM-DD" oder "DD.MM.YYYY"
    s = (s or "").strip()
    if s in ("", "-"):
        return None
    if "-" in s and len(s.split("-")[0]) == 4:  # YYYY-MM-DD
        y, m, d = map(int, s.split("-"))
        return dt.date(y, m, d)
    # DD.MM.YYYY
    d, m, y = map(int, s.split("."))
    return dt.date(y, m, d)

def _to_int_maybe(s: str, default: int = 0) -> int:
    s = (s or "").strip()
    return int(s) if s not in ("", "-") else default

def get_CoachingTermin(my_event, calendar_summary) -> Tuple[str, Optional[CoachingTermin]]:
    """
    Schlank & typkorrekt:
      - datum: dt.date
      - uhrzeit_start / uhrzeit_ende: dt.time
      - ue, gesamt_ue, pause_min: int
      - zeitraum_start / zeitraum_ende: Optional[dt.date]
    """
    start_raw = my_event.get("start", {}).get("dateTime") or my_event.get("start", {}).get("date")
    end_raw   = my_event.get("end",   {}).get("dateTime") or my_event.get("end",   {}).get("date")
    if not (isinstance(start_raw, str) and "T" in start_raw and isinstance(end_raw, str) and "T" in end_raw):
        return "unkown_type", None  # Ganztags- oder untypische Events

    # ISO → datetime
    start_dt = _from_google_iso(start_raw)
    end_dt   = _from_google_iso(end_raw)

    # Objekt anlegen und Grundfelder setzen
    termin = CoachingTermin()
    termin.coach = (calendar_summary or "").strip()
    termin.teilnehmer = (my_event.get("summary") or "Kein Titel").strip()
    termin.datum = start_dt.date()
    termin.uhrzeit_start = start_dt.time().replace(microsecond=0)
    termin.uhrzeit_ende  = end_dt.time().replace(microsecond=0)
    termin.ort = (my_event.get("location") or "").strip()
    if termin.ort.lower() == "präsenz":
        termin.ort = "Präsenz"
    elif termin.ort.lower() == "online":
        termin.ort = "Online"
    # Raumbezeichnungen mit Standort und Raum bleiben erhalten.

    # Optionale Beschreibungsschlüssel (einfaches "Key: Value" pro Zeile)
    desc = (my_event.get("description") or "").replace("–", "-")
    kv = dict(re.findall(r"^([^\n:]+):\s*(.+)$", desc, flags=re.MULTILINE))

    # Falls vorhanden, typkorrekt übernehmen (sonst Defaults lassen)
    termin.ue = _to_int_maybe(kv.get("UE"), default=termin.ue)
    termin.pause_min = _to_int_maybe(kv.get("Pause in Min"), default=termin.pause_min)
    termin.gesamt_ue = _to_int_maybe(kv.get("UE-Gesamt"), default=termin.gesamt_ue)
    termin.massnahme_name = (kv.get("Maßnahme") or "").strip()
    termin.massnahme_nummer = (kv.get("Maßnahmenummer") or "").strip()

    z = kv.get("Coaching-Zeitraum")
    if z and "-" in z:
        z1, z2 = [p.strip() for p in z.split("-", 1)]
        termin.zeitraum_start = _parse_date_maybe(z1)
        termin.zeitraum_ende  = _parse_date_maybe(z2)

    # Bemerkungen (alles nach "Bemerkungen:" – wenn vorhanden)
    if "Bemerkungen:" in desc:
        termin.bemerkung = desc.split("Bemerkungen:", 1)[1].strip()
    else:
        termin.bemerkung = termin.bemerkung or ""

    # Minimaler event_type – wenn Coach+Teilnehmer wie "Vorname, Nachname" aussehen und Ort plausibel ist
    is_name_pair = (termin.coach.count(",") == 1 and termin.teilnehmer.count(",") == 1)
    has_kind_of_ort = (termin.ort.lower().startswith("präs") or termin.ort.lower().startswith("onl"))
    event_type = "teilnehmer_api_event" if (is_name_pair and has_kind_of_ort and "Bemerkungen:" in desc) else "teilnehmer_manuell"

    return event_type, termin



def get_CoachingTermin_0(my_event, calendar_summary) -> Tuple[str, CoachingTermin]:
    """
    event_type: str
    event_type = unkown_type, teilnehmer_manuell or teilnehmer_api_event

    :param my_event:
    :param calendar_summary:
    :return: termin, event_type
    """

    # TODO Error handling im umgang mit nicht - coaching kalendern
    # return Termin, Boolean (true wenn korrekt formartierter Coaching Kalender

    # return value - leer wird schrittweise gefuellt
    termin = CoachingTermin()

    start = my_event['start'].get('dateTime') or my_event['start'].get('date')
    end = my_event['end'].get('dateTime') or my_event['end'].get('date')
    event_summary = my_event.get('summary', 'Kein Titel')
    description = my_event.get('description', '')
    location = my_event.get('location', '')
    # creator = event.get('creator', {}).get('email', '')
    # event_id = event.get('id', '')
    # print(f"ID: {event_id}")

    if isinstance(start, str):
        start = start.strip()

    if isinstance(end, str):
        end = end.strip()

    # set coach, teilnehmer names
    termin.coach = calendar_summary.strip()
    termin.teilnehmer = event_summary.strip()

    # print(f"Start: {start}")
    # set uhrzeit_start
    if "T" not in start:
        termin = None
        event_type = 'unkown_type'
        return termin, event_type

    date = start.split('T')[0].strip()
    date_arr = date.split('-')
    day = date_arr[2]
    month = date_arr[1]
    year = date_arr[0]
    termin.datum = f"{day}.{month}.{year}"
    uhrzeit_mit_sekunden = start.split('T')[1].strip().split("+")[0]
    termin.uhrzeit_start = uhrzeit_mit_sekunden.split(":")[0] + ":" + uhrzeit_mit_sekunden.split(":")[1]


    # set uhrzeit_end
    date = end.split('T')[0].strip()
    date_arr = date.split('-')
    day = date_arr[2]
    month = date_arr[1]
    year = date_arr[0]
    termin.datum = f"{day}.{month}.{year}"
    uhrzeit_mit_sekunden = end.split('T')[1].strip().split("+")[0]
    termin.uhrzeit_ende = uhrzeit_mit_sekunden.split(":")[0] + ":" + uhrzeit_mit_sekunden.split(":")[1]



    # set location:
    termin.ort = location.strip()

    # set UE, GesamtUE, Coaching Zeitraum, Bemerkungen
    # parse summary
    # print(f"#######")
    # print(f"Beschreibung:\n{description}")
    description = description.replace("–", "-")

    ort_lower = termin.ort.lower()
    teilnehmer_hat_coaching_ort = (
        "online" in ort_lower
        or "präsen" in ort_lower
        or "raum" in ort_lower
    )

    termin.coach = normalize_commas(termin.coach)
    termin.teilnehmer = normalize_commas(termin.teilnehmer)

    kommas_in_coach = termin.coach.count(",")
    words_in_coach = termin.coach.split(" ")
    kommas_in_teilnehmer = termin.teilnehmer.count(",")
    words_in_teilnehmer = termin.teilnehmer.split(" ")

    teilnehmer_event = (len(words_in_teilnehmer) == 2 and
                        len(words_in_coach) == 2)

    teilnehmer_api_event = (teilnehmer_hat_coaching_ort and
                            teilnehmer_event and
                            "Bemerkungen:" in description and
                            kommas_in_coach == 1 and
                            kommas_in_teilnehmer == 1)

    if teilnehmer_event:
        if teilnehmer_api_event:
            termin.bemerkung = description.split("Bemerkungen:")[1].strip()

            # matches = re.findall(r'^([\wäöüÄÖÜß\s]+):\s*(.+)$', description, re.MULTILINE)
            matches = re.findall(r'^([^\n:]+):\s*(.+)$', description, re.MULTILINE)
            description_data = dict(matches)

            # description_data['Coach']
            # description_data['Teilnehmer']
            termin.ue = description_data['UE'].strip()
            termin.pause_min = description_data['Pause in Min'].strip()
            description_data_zeitraum = description_data['Coaching-Zeitraum']
            description_data_zeitraum_arr = description_data_zeitraum.split("-")
            termin.zeitraum_start = description_data_zeitraum_arr[0].strip()
            termin.zeitraum_ende = description_data_zeitraum_arr[1].strip()
            termin.gesamt_ue = description_data['UE-Gesamt'].strip()
            termin.massnahme_name = description_data.get('Maßnahme', '').strip()
            termin.massnahme_nummer = description_data.get('Maßnahmenummer', '').strip()
            event_type = "teilnehmer_api_event"
            return termin, event_type
        else:
            termin.bemerkung = ""
            termin.ue = -1
            termin.pause_min = -1
            termin.gesamt_ue = -1
            termin.zeitraum_start = ""
            termin.zeitraum_ende = ""
            event_type = "teilnehmer_manuell"
            return termin, event_type
    else:
        termin = ""
        event_type = 'unkown_type'
        return termin, event_type







def main():
    pass
    # mein_termin = CoachingTermin(
    #     coach="Max Mustermann",
    #     teilnehmer="Anna Beispiel",
    #     datum=datetime.date(2024, 12, 15),
    #     uhrzeit_start=datetime.time(12, 0),
    #     uhrzeit_ende=datetime.time(15, 0),
    #     ue=4,
    #     gesamt_ue=25,
    #     zeitraum_start=datetime.date(2024, 12, 12),
    #     zeitraum_ende=datetime.date(2025, 1, 1)
    # )
    #
    #
    # service = authenticate()
    #
    # calendar_name = "coaching_kalender"
    # calendar_id = get_calendar_id_by_summary(service, calendar_name)
    #
    # if calendar_id is None:
    #     print(f"Kalender '{calendar_name}' wird erstellt.")
    #     calendar_id = create_calendar(service, calendar_name)
    #
    # create_coaching_event(service, calendar_id, mein_termin)


def teste_feiertage():
    GESETZLICHE_FEIERTAGE = [
        "Neujahr",
        "Heilige Drei Könige",
        "Karfreitag",
        "Ostermontag",
        "Tag der Arbeit",
        "Christi Himmelfahrt",
        "Pfingstmontag",
        "Fronleichnam",
        "Mariä Himmelfahrt",
        "Tag der Deutschen Einheit",
        "Reformationstag",
        "Allerheiligen",
        "Buß- und Bettag",
        "1. Weihnachtstag",
        "2. Weihnachtstag",
        "Internationaler Frauentag"
    ]


if __name__ == "__main__":
    # main()
    end = "2024-12-15T12:00:00+01:00"



    date = end.split('T')[0].strip()
    date_arr = date.split('-')
    day = date_arr[2]
    month = date_arr[1]
    year = date_arr[0]
    print(f"{day}.{month}.{year}")

    uhrzeit_mit_sekunden = end.split('T')[1].strip().split("+")[0]
    uhrzeit = uhrzeit_mit_sekunden.split(":")[0] + ":" + uhrzeit_mit_sekunden.split(":")[1]
    print(f"{uhrzeit}")


    # print(str(int(f"12")))

