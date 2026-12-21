import datetime as dt

import constants
from Backend.MyDataReader import get_calendar_id_by_summary, zufaelliger_tag, zufaellige_zeit
from Backend.MyGoogleAuthenticate import authenticate

import random
from zoneinfo import ZoneInfo

from Backend.models import CoachingTermin


def get_ue_in_minuten(ue: int):
    coaching_zeit = 0
    if ue >= 5:
        coaching_zeit = 15
    coaching_zeit += ue * 45
    return coaching_zeit


def create_calendar(service, calendar_summary):
    calendar = {
        'summary': calendar_summary,
        'timeZone': 'Europe/Berlin',
    }
    created_calendar = service.calendars().insert(body=calendar).execute()
    return created_calendar['id']

def get_or_create_calendar(summary: str, service=None, calendars=None) -> str:
    """
    Prüft, ob ein Kalender mit dem gegebenen Namen existiert.
    Falls nicht, wird er neu erstellt.
    Gibt die Kalender-ID zurück.
    """
    if service is None:
        service = authenticate()
    calendar_id = get_calendar_id_by_summary(service, summary, calendars=calendars)

    if calendar_id:
        print(f"✔ Kalender '{summary}' existiert bereits (ID: {calendar_id}).")
        return calendar_id
    else:
        print(f"➕ Kalender '{summary}' existiert nicht – wird erstellt...")
        calendar_id = create_calendar(service, summary)
        print(f"✔ Neuer Kalender erstellt (ID: {calendar_id}).")
        return calendar_id

def write_coaching_event_to_google_calendar(service, termin: CoachingTermin, calendar_id=None) -> str:
    # Kalender-ID = Coach-Name. Reuse a known ID when the caller already has it
    # to avoid one calendarList API request for every event.
    if calendar_id is None:
        calendar_name = termin.coach
        calendar_id = get_calendar_id_by_summary(service, calendar_name)

    if calendar_id is None:
        if constants.DEBUG:
            print(f"Coach-Kalender '{calendar_name}' wird erstellt.")
        calendar_id = create_calendar(service, calendar_name)

    # Kombiniere Datum + Uhrzeit

    berlin = ZoneInfo("Europe/Berlin")

    start_dt = dt.datetime.combine(termin.datum, termin.uhrzeit_start).replace(tzinfo=berlin)
    end_dt = dt.datetime.combine(termin.datum, termin.uhrzeit_ende).replace(tzinfo=berlin)

    # start_dt = datetime.datetime.combine(termin.datum, termin.uhrzeit_start).astimezone(datetime.timezone(datetime.timedelta(hours=2)))
    # end_dt = datetime.datetime.combine(termin.datum, termin.uhrzeit_ende).astimezone(datetime.timezone(datetime.timedelta(hours=2)))

    # Titel = Teilnehmer
    summary = termin.teilnehmer

    # Beschreibung mit GUI-freundlichen Infos
    description_lines = [
        f"Coach: {termin.coach}",
        f"Teilnehmer: {termin.teilnehmer}",
        f"UE: {termin.ue}",
        f"Pause in Min: {termin.pause_min}",
        f"Coaching-Zeitraum: {termin.zeitraum_start.strftime('%d.%m.%Y')}–{termin.zeitraum_ende.strftime('%d.%m.%Y')}",
        f"UE-Gesamt: {termin.gesamt_ue}",
    ]

    # Maßnahme nur hinzufügen, wenn eine ausgewählt wurde.
    if getattr(termin, "massnahme_name", ""):
        description_lines.append(f"Maßnahme: {termin.massnahme_name}")
    if getattr(termin, "massnahme_nummer", ""):
        description_lines.append(f"Maßnahmenummer: {termin.massnahme_nummer}")

    description_lines.append(f"Bemerkungen: {termin.bemerkung or '–'}")
    description = "\n".join(description_lines)

    event = {
        'summary': summary,
        'description': description,
        'location': termin.ort,
        'start': {
            'dateTime': start_dt.isoformat(),
            'timeZone': 'Europe/Berlin',
        },
        'end': {
            'dateTime': end_dt.isoformat(),
            'timeZone': 'Europe/Berlin',
        },
    }

    # start_time = datetime.datetime(2025, 8, 1, 10, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=2)))  # CEST
    # create_event(service, calendar_id, "Teambesprechung", start_time, 135)

    created_event = service.events().insert(calendarId=calendar_id, body=event).execute()
    str_info_link = f"Event erstellt: {created_event.get('htmlLink')}"
    if constants.DEBUG:
        print(str_info_link)
    return str_info_link




def write_coaching_events_to_google_calendar(service, termine, calendar_id=None) -> str:
    """Insert multiple events using one Google HTTP batch request."""
    termine = list(termine)
    if not termine:
        return ""
    if calendar_id is None:
        calendar_name = termine[0].coach
        calendar_id = get_calendar_id_by_summary(service, calendar_name)
    if calendar_id is None:
        calendar_id = create_calendar(service, termine[0].coach)

    results = []
    batch = service.new_batch_http_request()

    for termin in termine:
        berlin = ZoneInfo("Europe/Berlin")
        start_dt = dt.datetime.combine(termin.datum, termin.uhrzeit_start).replace(tzinfo=berlin)
        end_dt = dt.datetime.combine(termin.datum, termin.uhrzeit_ende).replace(tzinfo=berlin)
        summary = termin.teilnehmer
        description_lines = [
            f"Coach: {termin.coach}",
            f"Teilnehmer: {termin.teilnehmer}",
            f"UE: {termin.ue}",
            f"Pause in Min: {termin.pause_min}",
            f"Coaching-Zeitraum: {termin.zeitraum_start.strftime('%d.%m.%Y')}–{termin.zeitraum_ende.strftime('%d.%m.%Y')}",
            f"UE-Gesamt: {termin.gesamt_ue}",
        ]
        if getattr(termin, "massnahme_name", ""):
            description_lines.append(f"Maßnahme: {termin.massnahme_name}")
        if getattr(termin, "massnahme_nummer", ""):
            description_lines.append(f"Maßnahmenummer: {termin.massnahme_nummer}")
        description_lines.append(f"Bemerkungen: {termin.bemerkung or '–'}")
        event = {
            'summary': summary,
            'description': "\n".join(description_lines),
            'location': termin.ort,
            'start': {'dateTime': start_dt.isoformat(), 'timeZone': 'Europe/Berlin'},
            'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'Europe/Berlin'},
        }
        batch.add(service.events().insert(calendarId=calendar_id, body=event), callback=lambda req_id, response, exception: results.append((response, exception)))

    batch.execute()
    for response, exception in results:
        if exception is None and response:
            return f"Event erstellt: {response.get('htmlLink')}"
    return ""



def dummy_write(service):
    coach = "Beispiel, Coach"
    datum = dt.date(2025, 1, 21)

    teilnehmer_liste = [
        "Sophie, Meier", "Max, Mustermann", "Lea, Schmidt",
        "Jonas, Müller", "Mira, Becker"
    ]
    random.shuffle(teilnehmer_liste)  # Zufällige Reihenfolge

    # Basiszeiten
    start_tag = "09:00"
    ende_tag = "17:00"

    # Hilfsfunktion für Event-Erstellung
    def add_event(start_hour, start_minute, dauer_minuten, teilnehmer):
        start = dt.time(start_hour, start_minute)
        ende_dt = (dt.datetime.combine(datum, start) + dt.timedelta(minutes=dauer_minuten)).time()
        termin = CoachingTermin(
            coach_vorname=coach.split(",")[0].strip(),
            coach_nachname=coach.split(",")[1].strip(),
            teilnehmer_vorname=teilnehmer.split(",")[0].strip(),
            teilnehmer_nachname=teilnehmer.split(",")[1].strip(),
            datum=datum,
            uhrzeit_start=start,
            ue=0,  # kann optional angepasst werden
            gesamt_ue=0,  # kann optional angepasst werden
            zeitraum_start=start_tag,
            zeitraum_ende=ende_tag,
            ort="Präsens",
            bemerkung="TestData"
        )
        termin.uhrzeit_ende = ende_dt
        write_coaching_event_to_google_calendar(service, termin)

    # Erstes Event wie im Beispiel (12:00 bis 13:45 bei 5 UE à 45min)
    add_event(12, 0, 3 * 45, teilnehmer_liste.pop())

    # Zweites Event am Vormittag (09:00 bis 10:30 → 90 Minuten Fenster danach bis 12:00)
    add_event(9, 0, 90, teilnehmer_liste.pop())

    # Drittes Event am Nachmittag (15:00 bis 16:15 → 90 Minuten Fenster davor von 13:45 bis 15:00)
    add_event(15, 0, 75, teilnehmer_liste.pop())


def delete_event_by_id(service, calendar_id: str, event_id: str):
    """Löscht ein einzelnes Event anhand der Kalender-ID und Event-ID."""
    try:
        service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
        print(f"✔️ Event gelöscht: {event_id}")
    except Exception as e:
        print(f"❌ Fehler beim Löschen von {event_id}: {e}")

def delete_all_testdata_events(service):
    """Durchsucht alle Kalender nach Events mit 'TestData' in der Beschreibung und löscht sie."""
    calendars = service.calendarList().list().execute().get('items', [])

    for cal in calendars:
        cal_id = cal['id']
        cal_name = cal.get('summary', '[Unbenannt]')
        print(f"\n🔍 Kalender: {cal_name} ({cal_id})")

        events = service.events().list(
            calendarId=cal_id,
            timeMin="2000-01-01T00:00:00Z",  # alles ab Jahr 2000
            maxResults=2500,
            singleEvents=True,
            orderBy='startTime'
        ).execute().get('items', [])

        for event in events:
            description = event.get("description", "")
            if "TestData" in description:
                event_id = event["id"]
                summary = event.get("summary", "[Kein Titel]")
                # print(f"→ Lösche Event: {summary} ({event_id})")
                delete_event_by_id(service, cal_id, event_id)

def termine_ohne_pruefung_eintragen_testdaten_zufaellig(service):

    vornamen = ["Max", "Sophie", "Jonas", "Mira", "Lukas", "Lea"]
    nachnamen = ["Muster", "Becker", "Schmidt", "Nguyen", "Müller", "Meier"]

    coach_vorname = "Beispiel"
    coach_nachname ="Coach"

    teilnehmer_vorname = random.choice(vornamen)
    teilnehmer_nachname = random.choice(nachnamen)

    gesamt_ue = random.choice([40, 80, 120])


    # startdatum = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 30))
    # self.zeitraum_start.insert(0, startdatum.strftime("%d.%m.%Y"))
    startdatum = dt.date(2024, 12, 20)
    enddatum = dt.date(2025, 12, 31)

    zeit_min = dt.datetime.strptime("09:00", "%H:%M")  # gibt 1900-01-01 09:00 zurück
    zeit_max = dt.datetime.strptime("17:00", "%H:%M")


    if gesamt_ue == 40:
        ue_range = (3, 4)
    elif gesamt_ue == 80:
        ue_range = (4, 5)
    else:
        ue_range = (5, 5)

    ue_von = str(ue_range[0])
    ue_bis = str(ue_range[1])

    # coach_vorname = "Beispiel"
    # coach_nachname ="Coach"
    # teilnehmer_vorname = random.choice(vornamen)
    # teilnehmer_nachname = random.choice(nachnamen)
    ue_fuer_tag = random.choice(ue_range)
    coaching_tag = zufaelliger_tag(startdatum, enddatum)
    # zeit_min  datetime
    # zeit_max  datetime

    uhrzeit_start = None
    uhrzeit_end = None

    while uhrzeit_start is None:

        uhrzeit_start = zufaellige_zeit(zeit_min, zeit_max)
        uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))

        if uhrzeit_start.day != uhrzeit_end.day:
            uhrzeit_start = None
        elif zeit_max < uhrzeit_end:
            uhrzeit_start = None
        else:
            # Nur Uhrzeit-Objekte behalten
            uhrzeit_start = uhrzeit_start.time()
            # uhrzeit_end = uhrzeit_end.time()



    coach = coach_vorname + ", " + coach_nachname
    teilnehmer = teilnehmer_vorname + ", " + teilnehmer_nachname
    mein_termin = CoachingTermin(
        coach_vorname=coach.split(",")[0].strip(),
        coach_nachname=coach.split(",")[1].strip(),
        teilnehmer_vorname=teilnehmer.split(",")[0].strip(),
        teilnehmer_nachname=teilnehmer.split(",")[1].strip(),
        datum=coaching_tag,
        uhrzeit_start=uhrzeit_start,
        ue=ue_fuer_tag,
        gesamt_ue=gesamt_ue,
        zeitraum_start=startdatum,
        zeitraum_ende=enddatum,
        ort="Präsenz",
        bemerkung="TestData"
    )

    write_coaching_event_to_google_calendar(service, mein_termin)



def termine_ohne_pruefung_eintragen_testdaten_statisch(service, start_zeitraum="30.12.2024", end_zeitraum="31.12.2025", ganzer_tag_coaching=False):

    vornamen = ["Max", "Sophie", "Jonas", "Mira", "Lukas", "Lea"]
    nachnamen = ["Muster", "Becker", "Schmidt", "Nguyen", "Müller", "Meier"]

    coach_vorname = "Beispiel"
    coach_nachname ="Coach"

    teilnehmer_vorname = random.choice(vornamen)
    teilnehmer_nachname = random.choice(nachnamen)

    # gesamt_ue = random.choice([40, 80, 120, 160])
    gesamt_ue = random.choice([40, 80, 120])


    # startdatum = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 30))
    # self.zeitraum_start.insert(0, startdatum.strftime("%d.%m.%Y"))
    zeitraum_arr = start_zeitraum.split(".")
    year, month, day = int(zeitraum_arr[-1]), int(zeitraum_arr[-2]), int(zeitraum_arr[-3])
    startdatum = dt.date(year, month, day)

    zeitraum_arr = end_zeitraum.split(".")
    year, month, day = int(zeitraum_arr[-1]), int(zeitraum_arr[-2]), int(zeitraum_arr[-3])
    enddatum = dt.date(year, month, day)

    zeit_min = dt.datetime.strptime("09:00", "%H:%M")  # gibt 1900-01-01 09:00 zurück
    zeit_max = dt.datetime.strptime("17:00", "%H:%M")


    if gesamt_ue == 40:
        ue_range = (3, 4)
    elif gesamt_ue == 80:
        ue_range = (4, 5)
    else:
        ue_range = (5, 5)

    ue_von = str(ue_range[0])
    ue_bis = str(ue_range[1])
    ue = random.choice(ue_range)

    # coach_vorname = "Beispiel"
    # coach_nachname ="Coach"
    # teilnehmer_vorname = random.choice(vornamen)
    # teilnehmer_nachname = random.choice(nachnamen)
    ue_fuer_tag = random.choice(ue_range)
    coaching_tag = zufaelliger_tag(startdatum, enddatum)
    # zeit_min  datetime
    # zeit_max  datetime

    uhrzeit_start = None
    uhrzeit_end = None

    while uhrzeit_start is None:

        uhrzeit_start = zufaellige_zeit(zeit_min, zeit_max)
        uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))

        if uhrzeit_start.day != uhrzeit_end.day:
            uhrzeit_start = None
        elif zeit_max < uhrzeit_end:
            uhrzeit_start = None
        else:
            # Nur Uhrzeit-Objekte behalten
            uhrzeit_start = uhrzeit_start.time()
            # uhrzeit_end = uhrzeit_end.time()

    if ganzer_tag_coaching:
        coach = coach_vorname + ", " + coach_nachname
        teilnehmer = teilnehmer_vorname + ", " + teilnehmer_nachname
        mein_termin = CoachingTermin(
            coach_vorname=coach.split(",")[0].strip(),
            coach_nachname=coach.split(",")[1].strip(),
            teilnehmer_vorname=teilnehmer.split(",")[0].strip(),
            teilnehmer_nachname=teilnehmer.split(",")[1].strip(),
            datum=coaching_tag,
            uhrzeit_start=uhrzeit_start,
            ue=-1,
            gesamt_ue=gesamt_ue,
            zeitraum_start=startdatum,
            zeitraum_ende=enddatum,
            ort="Präsenz",
            bemerkung="TestData"
        )
    else:
        coach = coach_vorname + ", " + coach_nachname
        teilnehmer = teilnehmer_vorname + ", " + teilnehmer_nachname
        mein_termin = CoachingTermin(
            coach_vorname=coach.split(",")[0].strip(),
            coach_nachname=coach.split(",")[1].strip(),
            teilnehmer_vorname=teilnehmer.split(",")[0].strip(),
            teilnehmer_nachname=teilnehmer.split(",")[1].strip(),
            datum=coaching_tag,
            uhrzeit_start=uhrzeit_start,
            ue=ue,
            gesamt_ue=gesamt_ue,
            zeitraum_start=startdatum,
            zeitraum_ende=enddatum,
            ort="Präsenz",
            bemerkung="TestData"
        )

    write_coaching_event_to_google_calendar(service, mein_termin)


def generate_x_test_data_for_GUI(x: int,
                                 start_zeitraum: str = "30.12.2024",
                                 end_zeitraum: str = "30.12.2025",
                                 ganzer_tag_coaching = False):
    service = authenticate()


    for i in range(x):
        # termine_ohne_pruefung_eintragen_testdaten_zufaellig(service)
        termine_ohne_pruefung_eintragen_testdaten_statisch(service, start_zeitraum, end_zeitraum, ganzer_tag_coaching)


def main():
    service = authenticate()
    # dummy_write(service)
    # delete_all_testdata_events(service


    # # default zeitraum fürs debugging
    # start_zeitraum = "30.12.2024"
    # end_zeitraum = "30.12.2025"

    # ganzer_tage_coaching = False
    # day = 11
    # for i in range(0, 4, 1):
    #     start_zeitraum = f"{(i+day)}.01.2025"
    #     end_zeitraum = f"{(i+day)}.01.2025"
    #     generate_x_test_data_for_GUI(1+i, start_zeitraum, end_zeitraum, ganzer_tage_coaching)

    # nur einmal ausführen # Done
    # start_zeitraum = f"16.01.2025"
    # end_zeitraum = f"16.01.2025"
    # exclude_a_time = False
    # ue = 40
    # test_calculate_non_overlapping_termine_am_gleichen_tag(service, start_zeitraum, end_zeitraum, ue, exclude_a_time)

    # nur einmal ausführen # Done
    # start_zeitraum = f"17.01.2025"
    # end_zeitraum = f"17.01.2025"
    # exclude_a_time = True
    # ue = 40
    # test_calculate_non_overlapping_termine_am_gleichen_tag(service, start_zeitraum, end_zeitraum, ue, exclude_a_time)

    # nur einmal ausführen # Done
    # start_zeitraum = f"15.01.2025"
    # end_zeitraum = f"15.01.2025"
    # exclude_a_time = True
    # ue = 40
    # test_calculate_non_overlapping_termine_am_gleichen_tag(service, start_zeitraum, end_zeitraum, ue, exclude_a_time)




def test_calculate_non_overlapping_termine_am_gleichen_tag(
                                service,
                                 start_zeitraum: str = "30.12.2024",
                                 end_zeitraum: str = "30.12.2025",
                                gesamt_ue: int = 40,
                                exclude_a_time=False):
    """
    bei 40 UE 3 termein am gleichen tag -
    1ter bis 2ter termin direkt nebeneinander,
    2 bis 3ter termin mit abstand von 1 stund 35 minuten
    3 bis 4ter tmerin mit überschneidung der coaching zeiträume


    :param x:
    :param start_zeitraum:
    :param end_zeitraum:
    :param ue:
    :return:
    """

    vornamen = ["Max", "Sophie", "Jonas", "Mira", "Lukas", "Lea"]
    nachnamen = ["Muster", "Becker", "Schmidt", "Nguyen", "Müller", "Meier"]

    coach_vorname = "Beispiel"
    coach_nachname = "Coach"

    teilnehmer_vorname = random.choice(vornamen)
    teilnehmer_nachname = random.choice(nachnamen)


    # startdatum = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 30))
    # self.zeitraum_start.insert(0, startdatum.strftime("%d.%m.%Y"))
    zeitraum_arr = start_zeitraum.split(".")
    year, month, day = int(zeitraum_arr[-1]), int(zeitraum_arr[-2]), int(zeitraum_arr[-3])
    startdatum = dt.date(year, month, day)

    zeitraum_arr = end_zeitraum.split(".")
    year, month, day = int(zeitraum_arr[-1]), int(zeitraum_arr[-2]), int(zeitraum_arr[-3])
    enddatum = dt.date(year, month, day)




    zeit_min = dt.datetime.strptime("09:00", "%H:%M")  # gibt 1900-01-01 09:00 zurück
    zeit_max = dt.datetime.strptime("17:00", "%H:%M")

    if gesamt_ue == 40:
        ue = 3

        # coach_vorname = "Beispiel"
        # coach_nachname ="Coach"
        # teilnehmer_vorname = random.choice(vornamen)
        # teilnehmer_nachname = random.choice(nachnamen)
        ue_fuer_tag = ue
        coaching_tag = zufaelliger_tag(startdatum, enddatum)
        # zeit_min  datetime
        # zeit_max  datetime

        coaching_zeiten = []

        # termin 1 außerhalb erlaubter coaching zeiten:
        # uhrzeit_start = dt.datetime.strptime("03:00", "%H:%M")
        # uhrzeit_start_str = uhrzeit_start.time()    # debugging
        # uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))    # 05:15
        # uhrzeit_end_str = uhrzeit_end.time()    # debugging
        # coaching_zeiten.append((uhrzeit_start, uhrzeit_end))

        # termin 2 außerhalb überschneiden mit erlaubten zeitraum
        uhrzeit_start = dt.datetime.strptime("09:00", "%H:%M")
        uhrzeit_start_str = uhrzeit_start.time()    # debugging     # 08:30
        uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))    # 05:15
        uhrzeit_end_str = uhrzeit_end.time()    # debugging
        coaching_zeiten.append((uhrzeit_start, uhrzeit_end))

        # termin 3 direkt nach termin 2 ohne pause
        uhrzeit_start = uhrzeit_end
        uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))    # 05:15
        uhrzeit_end_str = uhrzeit_end.time()    # debugging
        coaching_zeiten.append((uhrzeit_start, uhrzeit_end))

        if not exclude_a_time:
            # termin 4 1:13 nach termin 3
            uhrzeit_start = uhrzeit_end + dt.timedelta(minutes=73)
            uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))    # 05:15
            uhrzeit_end_str = uhrzeit_end.time()    # debugging
            coaching_zeiten.append((uhrzeit_start, uhrzeit_end))

        # termin 5 überschneidet sich mit termin 4 un außerhalb von 17:00
        uhrzeit_start = dt.datetime.strptime("16:03", "%H:%M")
        # uhrzeit_start = uhrzeit_end - dt.timedelta(minutes=25)
        uhrzeit_end = uhrzeit_start + dt.timedelta(minutes=get_ue_in_minuten(ue_fuer_tag))    # 05:15
        uhrzeit_end_str = uhrzeit_end.time()    # debugging
        coaching_zeiten.append((uhrzeit_start, uhrzeit_end))

        for coaching_zeit in coaching_zeiten:
            uhrzeit_start, uhrzeit_end = coaching_zeit
            # print(f"{uhrzeit_start.time()} - {uhrzeit_end.time()}")


            coach = coach_vorname + ", " + coach_nachname
            teilnehmer = teilnehmer_vorname + ", " + teilnehmer_nachname
            mein_termin = CoachingTermin(
                coach_vorname=coach.split(",")[0].strip(),
                coach_nachname=coach.split(",")[1].strip(),
                teilnehmer_vorname=teilnehmer.split(",")[0].strip(),
                teilnehmer_nachname=teilnehmer.split(",")[1].strip(),
                datum=coaching_tag,
                uhrzeit_start=uhrzeit_start.time(),
                ue=ue,
                gesamt_ue=gesamt_ue,
                zeitraum_start=startdatum,
                zeitraum_ende=enddatum,
                ort="Präsenz",
                bemerkung="TestData"
            )
            write_coaching_event_to_google_calendar(service, mein_termin)
        else:
            print("gesamt_ue != 40 noch nicht implementiert")


def parse_date_de(s: str) -> dt.date:
    return dt.datetime.strptime(s.strip(), "%d.%m.%Y").date()

def parse_time_hm(s: str) -> dt.time:
    s = s.strip().replace(".", ":")
    if s.isdigit() and len(s) == 4:  # "0900" -> "09:00"
        s = f"{s[:2]}:{s[2:]}"
    return dt.datetime.strptime(s, "%H:%M").time()



if __name__ == "__main__":
    main()
