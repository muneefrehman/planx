import random

from Backend import MyCalendarData
from Backend.MyCalendarData import Feiertag, ist_berlin_bb_feiertag, CoachingTermin
from Backend.MyGoogleAuthenticate import authenticate
import datetime as dt
from typing import List, Tuple, Optional
import calendar

  # TODO filtern aus dummy_read_from_calendars



def get_feiertage_dates_only(startdatum_str: str, enddatum_str: str, service=None, calendars=None):
    feiertage = get_feiertage_von_bis(
        startdatum_str,
        enddatum_str,
        service=service,
        calendars=calendars,
    )
    feiertage_dates = list(map(lambda x: x.datum_start, feiertage))

    return feiertage_dates


def zufaelliger_tag(startdatum: dt.date, enddatum: dt.date) -> dt.date:
    # inklusiv zwischen start und ende
    tage = (enddatum - startdatum).days
    offset = random.randint(0, tage)
    return startdatum + dt.timedelta(days=offset)

def zufaellige_zeit(zeit_min_dt: dt.datetime, zeit_max_dt: dt.datetime) -> dt.datetime:
    # beide sind 1900-01-01 HH:MM (durch strptime), also gleiche Basis
    diff_sec = int((zeit_max_dt - zeit_min_dt).total_seconds())
    offset = random.randint(0, diff_sec)
    return zeit_min_dt + dt.timedelta(seconds=offset)

def get_feiertage_von_bis(
    startdatum_str: str,
    enddatum_str: str,
    service=None,
    calendars=None,
) -> List[Feiertag]:
    """
    Gibt Feiertage im Zeitraum zurück, z. B. von "01.01.2025" bis "31.12.2025"
    """
    # Datumstrings in UTC-ISO-Format umwandeln
    datum_format = "%d.%m.%Y"
    start_dt = dt.datetime.strptime(startdatum_str, datum_format).replace(tzinfo=dt.timezone.utc)
    end_dt = dt.datetime.strptime(enddatum_str, datum_format).replace(tzinfo=dt.timezone.utc)

    time_min = start_dt.isoformat()
    time_max = end_dt.isoformat()

    if service is None:
        service = authenticate()
    if calendars is None:
        calendars = get_all_calendars(service)

    feiertage = []

    for cal in calendars:
        if 'description' not in cal:
            continue
        if "Feier" in cal['description'] and "Deutschland" in cal['description']:
            events = list_events(service, cal['id'], time_min, time_max)
        else:
            continue

        for event in events:
            start = event['start'].get('dateTime') or event['start'].get('date')
            end = event['end'].get('dateTime') or event['end'].get('date')
            summary = event.get('summary', '')
            description = event.get('description', '')

            if ist_berlin_bb_feiertag(description, summary):
                feiertage.append(Feiertag(start, end, summary, description))

    return feiertage

def get_teilnehmer_alle_termine_22(
    read_from_year: int = 2023,
    read_from_month: int = 1,
    read_from_day: int = 1,
    read_to_year: Optional[int] = None,
    read_to_month: Optional[int] = None,
    read_to_day: Optional[int] = None,
) -> Tuple[List["CoachingTermin"], List["CoachingTermin"]]:
    """
    Liest Termine aus allen Kalendern und trennt sie in:
      - programmierte Teilnehmer-Termine (API)  -> Liste[CoachingTermin]
      - manuell eingetragene Teilnehmer-Termine -> Liste[CoachingTermin]

    Rückgabe: (api_termine, manuell_eingetragene_termine)
    """
    service = authenticate()
    calendars = get_all_calendars(service)

    # timeMin
    base_time_min_dt = dt.datetime(read_from_year, read_from_month, read_from_day, tzinfo=dt.timezone.utc)
    base_time_min = base_time_min_dt.isoformat()

    # timeMax (optional). Google timeMax ist EXKLUSIV -> sicherheitshalber 23:59:59
    base_time_max: Optional[str] = None
    if all(v is not None for v in (read_to_year, read_to_month, read_to_day)):
        base_time_max_dt = dt.datetime(read_to_year, read_to_month, read_to_day, 23, 59, 59, tzinfo=dt.timezone.utc)
        base_time_max = base_time_max_dt.isoformat()

    client_programmed_events: List[CoachingTermin] = []
    client_manual_events: List[CoachingTermin] = []

    for cal in calendars:
        cal_summary = cal.get("summary", "")
        cal_id = cal.get("id", "")

        # Feiertagskalender überspringen
        if "Feiertage" in cal_summary:
            continue

        # pro Kalender: eigene min/max ableiten (nicht global überschreiben!)
        cal_time_min = base_time_min
        cal_time_max = base_time_max

        if "Feiertage in Deutschland" in cal_id:
            # Nur für diesen Kalender anpassen (falls du ihn doch abrufen willst)
            now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
            cal_time_min = now_iso
            cal_time_max = None  # offen

        events = list_events(service, cal_id, cal_time_min, cal_time_max)

        for event in events:
            try:
                # Achtung: get_CoachingTermin muss (termin, event_type) liefern!
                termin, event_type = MyCalendarData.get_CoachingTermin(event, cal_summary)

                if event_type == "teilnehmer_api_event" and termin:
                    client_programmed_events.append(termin)
                elif event_type == "teilnehmer_manuell" and termin:
                    client_manual_events.append(termin)
                # "unkown_type" ignorieren
            except Exception as e:
                # Optional: Logging
                # print(f"Warnung: Event konnte nicht geparst werden: {e}")
                continue

    return client_programmed_events, client_manual_events

def get_coach_events_1(
    coach_vorname: str,
    coach_nachname: str,
    read_from_year: int = 2024,
    read_from_month: int = 1,
    read_from_day: int = 1,
) -> Tuple[List["CoachingTermin"], List["CoachingTermin"]]:
    """

    :param read_from_year:
    :param read_from_month:
    :param read_from_day:
    :return: api_termine, manuell_eingetragene_termine
    """
    # Hauptlogik
    service = authenticate()
    calendars = get_all_calendars(service)
    time_min = dt.datetime(read_from_year, read_from_month, read_from_day, tzinfo=dt.timezone.utc).isoformat()

    client_manual_events = []
    client_programmed_events = []
    coach_found = False

    for cal in calendars:

        cal_summary = cal['summary']

        if coach_found:
            break
        if "Feiertage" in cal_summary:
            continue
        if coach_vorname not in cal_summary or coach_nachname not in cal_summary:
            continue

        # coach gefunden



        # if "Feiertage in Deutschland" in cal['id']:
        #     time_min = datetime.datetime.now(datetime.timezone.utc).isoformat()
        #
        events = list_events(service, cal['id'], time_min)
        event_types = ["unkown_type", "teilnehmer_manuell", "teilnehmer_api_event"]

        for event in events:
            # if "Feiertage" in cal['summary']:
            #     continue
            termin, event_type = MyCalendarData.get_CoachingTermin(event, cal['summary'])


            if event_type == "teilnehmer_api_event":
                client_programmed_events.append(termin)
            elif event_type == "teilnehmer_manuell":
                client_manual_events.append(termin)
            elif event_type == "unkown_type":
                pass

        break


    # print("Manuelle Termine")
    # for t in client_manual_events:
    #     print(t)
    # print("")
    #
    # print("Manuelle Termine")
    # for t in client_programmed_events:
    #     print(t)

    return client_programmed_events, client_manual_events


def get_teilnehmer_termine_im_coachkalender(
    kalender_name: str,
    service=None,
    calendars=None,
    read_from_year: int = 2023,
    read_from_month: int = 1,
    read_from_day: int = 1,
    read_to_year: Optional[int] = None,
    read_to_month: Optional[int] = None,
    read_to_day: Optional[int] = None,
) -> Tuple[List["CoachingTermin"], List["CoachingTermin"]]:
    """
    Wie get_teilnehmer_alle_termine, aber gefiltert auf genau den Coach-Kalender
    mit 'kalender_name' (z. B. "Vorname, Nachname").

    Rückgabe:
        (api_termine, manuell_eingetragene_termine)
    """
    # ---- unveränderte Basis aus get_teilnehmer_alle_termine ----
    if service is None:
        service = authenticate()
    if calendars is None:
        calendars = get_all_calendars(service)  # vorhanden in MyDataReader.py
    # ------------------------------------------------------------

    # timeMin (inklusive)
    base_time_min_dt = dt.datetime(read_from_year, read_from_month, read_from_day, tzinfo=dt.timezone.utc)
    base_time_min = base_time_min_dt.isoformat()

    # timeMax (optional, exklusiv -> daher 23:59:59)
    base_time_max: Optional[str] = None
    if all(v is not None for v in (read_to_year, read_to_month, read_to_day)):
        base_time_max_dt = dt.datetime(read_to_year, read_to_month, read_to_day, 23, 59, 59, tzinfo=dt.timezone.utc)
        base_time_max = base_time_max_dt.isoformat()

    client_programmed_events: List[CoachingTermin] = []
    client_manual_events: List[CoachingTermin] = []

    target = kalender_name.strip().lower()

    for cal in calendars:
        cal_summary = (cal.get("summary", "") or "").strip()
        cal_id = cal.get("id", "") or ""

        # Feiertagskalender überspringen (wie im Original)
        if "Feiertage" in cal_summary:
            continue

        # Nur der gewünschte Coach-Kalender (case-insensitive, exakter Name)
        if cal_summary.lower() != target:
            continue

        # Für diesen Kalender eigene min/max ableiten (wie im Original)
        cal_time_min = base_time_min
        cal_time_max = base_time_max

        # (Sonderfall für "Feiertage in Deutschland" entfällt hier durch obigen Filter)

        events = list_events(service, cal_id, cal_time_min, cal_time_max)  # vorhanden in MyDataReader.py

        for event in events:
            try:
                # Wichtig: In der finalen Version in MyDataReader.py liefert
                # get_CoachingTermin -> (event_type, termin)
                # (Achte auf diese Reihenfolge!)
                event_type, termin = MyCalendarData.get_CoachingTermin(event, cal_summary)

                if event_type == "teilnehmer_api_event" and termin:
                    client_programmed_events.append(termin)
                elif event_type == "teilnehmer_manuell" and termin:
                    client_manual_events.append(termin)
                # "unkown_type" wird ignoriert – identisch zum Original
            except Exception:
                # wie im Original: Event-spezifische Fehler schlucken/überspringen
                continue

        # Da wir exakt einen Zielkalender filtern, können wir hier abbrechen
        break

    return client_programmed_events, client_manual_events


def get_teilnehmer_alle_termine(
    read_from_year: int = 2023,
    service=None,
    calendars=None,
    read_from_month: int = 1,
    read_from_day: int = 1,
    read_to_year: Optional[int] = None,
    read_to_month: Optional[int] = None,
    read_to_day: Optional[int] = None,
) -> Tuple[List["CoachingTermin"], List["CoachingTermin"]]:
    """Read participant events from all relevant calendars efficiently."""
    if service is None:
        service = authenticate()
    if calendars is None:
        calendars = get_all_calendars(service)

    base_time_min_dt = dt.datetime(read_from_year, read_from_month, read_from_day, tzinfo=dt.timezone.utc)
    base_time_min = base_time_min_dt.isoformat()
    base_time_max: Optional[str] = None
    if all(v is not None for v in (read_to_year, read_to_month, read_to_day)):
        base_time_max_dt = dt.datetime(read_to_year, read_to_month, read_to_day, 23, 59, 59, tzinfo=dt.timezone.utc)
        base_time_max = base_time_max_dt.isoformat()

    relevant = []
    for cal in calendars:
        cal_summary = cal.get("summary", "") or ""
        cal_id = cal.get("id", "") or ""
        if "Feiertage" in cal_summary:
            continue
        relevant.append((cal_id, base_time_min, base_time_max, cal_summary))

    event_map = list_events_for_calendars_batch(
        service,
        [(cal_id, tmin, tmax) for cal_id, tmin, tmax, _ in relevant],
    )

    client_programmed_events: List[CoachingTermin] = []
    client_manual_events: List[CoachingTermin] = []
    for cal_id, _, _, cal_summary in relevant:
        for event in event_map.get(cal_id, []):
            try:
                event_type, termin = MyCalendarData.get_CoachingTermin(event, cal_summary)
                if event_type == "teilnehmer_api_event" and termin:
                    client_programmed_events.append(termin)
                elif event_type == "teilnehmer_manuell" and termin:
                    client_manual_events.append(termin)
            except Exception:
                continue

    return client_programmed_events, client_manual_events

def get_teilnehmer_alle_termine_2(read_from_year: int = 2023,
                                read_from_month: int = 1,
                                read_from_day: int = 1
                                ) -> Tuple[List[CoachingTermin], List[CoachingTermin]]:
    """
    Liest Termine aus allen Kalendern und trennt sie in:
      - programmierte Teilnehmer-Termine (API)  -> Liste[CoachingTermin]
      - manuell eingetragene Teilnehmer-Termine -> Liste[CoachingTermin]

    Rückgabe: (api_termine, manuell_eingetragene_termine)
    """
    service = authenticate()
    calendars = get_all_calendars(service)

    base_time_min = dt.datetime(read_from_year, read_from_month, read_from_day,
                                tzinfo=dt.timezone.utc).isoformat()

    client_programmed_events: List[CoachingTermin] = []
    client_manual_events: List[CoachingTermin] = []

    for cal in calendars:
        cal_summary = cal.get("summary", "")
        cal_id = cal.get("id", "")

        # Feiertagskalender überspringen
        if "Feiertage" in cal_summary:
            continue

        # pro Kalender eigene time_min ableiten (nicht global überschreiben!)
        cal_time_min = base_time_min
        if "Feiertage in Deutschland" in cal_id:
            cal_time_min = dt.datetime.now(dt.timezone.utc).isoformat()

        events = list_events(service, cal_id, cal_time_min)

        for event in events:
            try:
                # Wichtig: get_CoachingTermin muss (termin, event_type) zurückgeben!
                event_type, termin  = MyCalendarData.get_CoachingTermin(event, cal_summary)

                if event_type == "teilnehmer_api_event" and termin:
                    client_programmed_events.append(termin)
                elif event_type == "teilnehmer_manuell" and termin:
                    client_manual_events.append(termin)
                # "unkown_type" (sic) / unbekannt: ignorieren

            except Exception as e:
                # Schluckt Fehler pro Event, damit die Schleife weiterläuft.
                # Optional: loggen oder sammeln
                print(f"Warnung: Event konnte nicht geparst werden: {e}")
                continue

    return client_programmed_events, client_manual_events

def get_teilnehmer_alle_termine_0(read_from_year=2024, read_from_month=1, read_from_day=1):
    """

    :param read_from_year:
    :param read_from_month:
    :param read_from_day:
    :return: api_termine, manuell_eingetragene_termine
    """
    # Hauptlogik
    service = authenticate()
    calendars = get_all_calendars(service)
    time_min = dt.datetime(read_from_year, read_from_month, read_from_day, tzinfo=dt.timezone.utc).isoformat()


    client_manual_events = []
    client_programmed_events = []

    for cal in calendars:
        if "Feiertage in Deutschland" in cal['id']:
            time_min = dt.datetime.now(dt.timezone.utc).isoformat()

        events = list_events(service, cal['id'], time_min)

        event_types = ["unkown_type", "teilnehmer_manuell", "teilnehmer_api_event"]

        for event in events:
            if "Feiertage" in cal['summary']:
                continue
            termin, event_type = MyCalendarData.get_CoachingTermin(event, cal['summary'])


            if event_type == "teilnehmer_api_event":
                client_programmed_events.append(termin)
            elif event_type == "teilnehmer_manuell":
                client_manual_events.append(termin)
            elif event_type == "unkown_type":
                pass

    return client_programmed_events, client_manual_events

    print("Manuelle Termine")
    for t in client_manual_events:
        print(t)
    print("")

    print("Manuelle Termine")
    for t in client_programmed_events:
        print(t)







def get_calendar_id_by_summary(service, summary, calendars=None):
    if calendars is None:
        calendars = service.calendarList().list().execute().get('items', [])
    for cal in calendars:
        if cal['summary'] == summary:
            return cal['id']
    return None



def get_all_calendars(service):
    calendar_list = service.calendarList().list().execute()
    return calendar_list.get('items', [])


def list_events_for_calendars_batch(service, calendar_requests):
    """Fetch the first events page for multiple calendars in Google batches.

    calendar_requests is an iterable of (calendar_id, time_min, time_max).
    Returns {calendar_id: [event, ...]}. This preserves the existing one-page
    behaviour of list_events while replacing many sequential HTTP round trips
    with a small number of batch requests.
    """
    requests = list(calendar_requests)
    results = {calendar_id: [] for calendar_id, _, _ in requests}
    if not requests:
        return results

    # Google batch requests are limited, so keep each batch comfortably below
    # the documented/request-provider limit.
    chunk_size = 50
    for start in range(0, len(requests), chunk_size):
        chunk = requests[start:start + chunk_size]
        batch = service.new_batch_http_request()
        batch_results = {}

        def make_callback(calendar_id):
            def callback(request_id, response, exception):
                if exception is None and response:
                    batch_results[calendar_id] = response.get("items", [])
                else:
                    batch_results[calendar_id] = []
            return callback

        for calendar_id, time_min, time_max in chunk:
            params = {
                "calendarId": calendar_id,
                "timeMin": time_min,
                "maxResults": 500,
                "singleEvents": True,
                "orderBy": "startTime",
            }
            if time_max:
                params["timeMax"] = time_max
            batch.add(
                service.events().list(**params),
                callback=make_callback(calendar_id),
            )

        batch.execute()
        results.update(batch_results)

    return results

def get_event(events):

    return None

def check_for_overlapping_events():
    pass


def list_events(service, calendar_id, time_min, time_max=None):
    """
    Listet Kalender-Events zwischen time_min und time_max (optional).

    :param service: Google API service
    :param calendar_id: ID des Kalenders
    :param time_min: Start-Zeitpunkt im ISO-Format
    :param time_max: (Optional) End-Zeitpunkt im ISO-Format
    :return: Liste der Events
    """
    params = {
        "calendarId": calendar_id,
        "timeMin": time_min,
        "maxResults": 500,
        "singleEvents": True,
        "orderBy": "startTime"
    }

    if time_max:
        params["timeMax"] = time_max

    events_result = service.events().list(**params).execute()
    return events_result.get("items", [])

if __name__ == "__main__":
    # feiertage = get_feiertage()
    #
    #
    #
    # for f in feiertage:
    #     if f.datum_start != f.datum_ende:
    #         print()
    #         print(f)

    print("##################################")
    print("##################################")


    coach_vorname = "Beispiel"
    coach_nachname ="Coach"

    # coach_vorname = "Florian"
    # coach_nachname = "Köttig"


    # api_termine, manuell_eingetragene_termine = get_coach_events(coach_vorname, coach_nachname)
    # api_termine, manuell_eingetragene_termine = get_teilnehmer_alle_termine()

    # print("manuell_eingetragene_termine:")
    # for f in manuell_eingetragene_termine:
    #     print()
    #     print(f)
    #
    # print("api_termine:")
    # for f in api_termine:
    #     print()
    #     print(f)