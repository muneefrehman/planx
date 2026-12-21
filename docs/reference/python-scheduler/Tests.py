import math
import random
from datetime import datetime, timedelta
import re

# DummyField simuliert GUI-Textfelder (z. B. tkinter.Entry)
class DummyField:
    def __init__(self):
        self.value = None
    def insert(self, index, value):
        self.value = value
    def __repr__(self):
        return str(self.value)

# Berechnung der Endzeit auf Basis der Coachingtage und Termine pro Woche
def berechne_zeitraumende(startdatum_str, gesamt_ue, termine_pro_woche_str):
    startdatum = datetime.strptime(startdatum_str, "%d.%m.%Y")
    coaching_wochen = int(math.ceil(gesamt_ue / 12)) + 2

    # if "-" in termine_pro_woche_str:
    #     werte = list(map(int, re.findall(r"\d+", termine_pro_woche_str)))
    #     max_termine = max(werte)
    # else:
    #     max_termine = int(termine_pro_woche_str)
    #
    # wochen = -(-coaching_wochen // max_termine)  # CEIL ohne math.ceil
    enddatum = startdatum + timedelta(weeks=coaching_wochen)

    return coaching_wochen, enddatum.strftime("%d.%m.%Y")

# Hauptklasse für Testdaten-Generierung
class Formular:
    def __init__(self):
        self.coach_vorname = DummyField()
        self.coach_nachname = DummyField()
        self.teilnehmer_vorname = DummyField()
        self.teilnehmer_nachname = DummyField()
        self.zeitraum_start = DummyField()
        self.zeitraum_ende = DummyField()
        self.gesamt_ue = DummyField()
        self.termine_pro_woche = DummyField()
        self.ue_von = DummyField()
        self.ue_bis = DummyField()
        self.coaching_wochen = DummyField()

    def formularwerte_mit_testdaten_fuellen(self):
        vornamen = ["Max", "Sophie", "Jonas", "Mira", "Lukas", "Lea", "Paul", "Anna",
                    "Ben", "Marie", "Noah", "Lina", "Elias", "Laura", "Leon", "Mia",
                    "Finn", "Emilia", "Luis", "Clara", "Tim", "Nina", "Tom", "Lisa",
                    "Jan", "Sarah", "David", "Nele", "Philipp", "Johanna"]

        nachnamen = ["Muster", "Becker", "Schmidt", "Nguyen", "Müller", "Meier", "Weber", "Hofmann",
                     "Schneider", "Koch", "Richter", "Krause", "Hartmann", "Wagner", "Lorenz", "Baumann",
                     "Lang", "Krüger", "Brandt", "König", "Sommer", "Peters", "Voigt", "Böhm",
                     "Fuchs", "Herrmann", "Arnold", "Seidel", "Franke", "Keller"]

        self.coach_vorname.insert(0, "Beispiel")
        self.coach_nachname.insert(0, "Coach")

        # self.coach_vorname.insert(0, random.choice(vornamen))
        # self.coach_nachname.insert(0, random.choice(nachnamen))
        self.teilnehmer_vorname.insert(0, random.choice(vornamen))
        self.teilnehmer_nachname.insert(0, random.choice(nachnamen))

        gesamt_ue = random.choice([40, 80, 120, 160])
        self.gesamt_ue.insert(0, str(gesamt_ue))

        termine_werte = ["2", "3", "4", "2-3", "3-4", "2-4"]
        termine_pro_woche = random.choice(termine_werte)
        self.termine_pro_woche.insert(0, termine_pro_woche)

        # Startdatum zufällig wählen
        startdatum = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 30))
        self.zeitraum_start.insert(0, startdatum.strftime("%d.%m.%Y"))


        # UE von/bis abhängig von gesamt_ue
        if gesamt_ue == 40:
            ue_range = (3, 4)
        elif gesamt_ue == 80:
            ue_range = (4, 5)
        else:
            ue_range = (5, 5)

        self.ue_von.insert(0, str(ue_range[0]))
        self.ue_bis.insert(0, str(ue_range[1]))

        # Enddatum korrekt berechnen
        coaching_wochen, enddatum_str = berechne_zeitraumende(startdatum.strftime("%d.%m.%Y"), gesamt_ue, termine_pro_woche)
        self.coaching_wochen = coaching_wochen
        self.zeitraum_ende.insert(0, enddatum_str)







def test_formular():
    # i = int(math.ceil(1.00001))
    # print(f"{i}")

    # Testausgabe
    formular = Formular()
    formular.formularwerte_mit_testdaten_fuellen()

    print("Coach:        ", formular.coach_vorname.value, formular.coach_nachname.value)
    print("Teilnehmer:   ", formular.teilnehmer_vorname.value, formular.teilnehmer_nachname.value)
    print("Zeitraum:     ", formular.zeitraum_start.value, "bis", formular.zeitraum_ende.value)
    print("Coaching Wochen:     ", formular.coaching_wochen)
    print("Gesamt UE:    ", formular.gesamt_ue.value)
    print("Termine/Woche:", formular.termine_pro_woche.value)
    print("UE von/bis:   ", formular.ue_von.value, "-", formular.ue_bis.value)



class Dummy:
    def __init__(self, name, wert):
        self.name = name
        self.wert = wert

    def __repr__(self):
        return f"<Dummy name={self.name!r}, wert={self.wert}>"

def test_dummy_class():
    # Testliste
    dummies = [
        Dummy("A", 1),
        Dummy("B", 2),
        Dummy("C", 3),
    ]

    print(dummies)  # Ausgabe im Terminal prüfen

    # Jetzt im Debugger Haltepunkt setzen

def test_sort():


    # Beispiel-Daten (String-Format HH:MM)
    coaching_zeitraeume_am_tag = [
        ("14:30", "15:15"),
        ("09:00", "09:45"),
        ("14:30", "15:00"),  # Gleiche Startzeit, aber frühere Endzeit
        ("11:15", "12:00"),
        ("09:00", "10:30")  # Gleiche Startzeit wie zweiter Eintrag
    ]

    print(coaching_zeitraeume_am_tag)


    # Sortieren
    coaching_zeitraeume_am_tag.sort(key=lambda x: (x[0], x[1]))
    print(coaching_zeitraeume_am_tag)



class TestKlasse:
    def __init__(self):
        self.coaching_zeit_limit_start_str = "09:00"
        self.coaching_zeit_limit_ende_str = "17:00"
        self.coaching_zeitraeume_am_tag = [
            ("09:30", "10:15"),  # 45 Min
            ("11:00", "12:30"),  # 90 Min
            ("14:00", "15:00"),
            ("14:00", "15:30"),  # doppelt
            ("12:00", "12:15"),  # kleiner Teilzeitraum
            ("14:45", "16:30"),  # doppelt
        ]
        self.coaching_zeitraeume_am_tag_compact = []
        # self.coaching_zeitraeume_am_tag_compact = self.coaching_zeitraeume_am_tag.copy()
        self.freie_zeitraueme_in_minuten = []
        self.max_freie_minuten = 0


    @staticmethod
    def zeit_zu_minuten(zeit_str):
        stunden, minuten = map(int, zeit_str.split(':'))
        return stunden * 60 + minuten

    @staticmethod
    def minuten_zu_zeit(minuten):
        stunden = minuten // 60
        mins = minuten % 60
        return f"{stunden:02d}:{mins:02d}"

    def bereinige_zeitraeume(self):
        """
        Führt überlappende Zeiträume zusammen und entfernt Teilmengen.
        """
        zeiten = []
        for start, ende in self.coaching_zeitraeume_am_tag_compact:
            zeiten.append((self.zeit_zu_minuten(start), self.zeit_zu_minuten(ende)))

        # Sortieren
        zeiten.sort()

        bereinigt = []
        for start, ende in zeiten:
            if not bereinigt:
                bereinigt.append((start, ende))
            else:
                last_start, last_end = bereinigt[-1]
                if start <= last_end:
                    bereinigt[-1] = (last_start, max(last_end, ende))  # mergen
                elif any(start >= s and ende <= e for s, e in bereinigt):
                    continue  # kompletter Teilbereich
                else:
                    bereinigt.append((start, ende))

        # Rückkonvertieren
        self.coaching_zeitraeume_am_tag_compact = [
            (self.minuten_zu_zeit(start), self.minuten_zu_zeit(ende)) for start, ende in bereinigt
        ]

    def berechne_freie_zeitraeume(self):
        tag_start_minuten = self.zeit_zu_minuten(self.coaching_zeit_limit_start_str)
        tag_ende_minuten = self.zeit_zu_minuten(self.coaching_zeit_limit_ende_str)

        # Validierung
        for start_zeit, end_zeit in self.coaching_zeitraeume_am_tag_compact:
            start_min = self.zeit_zu_minuten(start_zeit)
            end_min = self.zeit_zu_minuten(end_zeit)

            if start_min < tag_start_minuten or end_min > tag_ende_minuten or start_min >= end_min:
                raise ValueError(f"Ungültiger Zeitraum: {start_zeit}-{end_zeit}")

        belegte_zeiten = []
        for start_zeit, end_zeit in self.coaching_zeitraeume_am_tag_compact:
            belegte_zeiten.append((self.zeit_zu_minuten(start_zeit), self.zeit_zu_minuten(end_zeit)))

        belegte_zeiten.sort()
        freie_zeitraeume = []
        aktuelle_zeit = tag_start_minuten

        for start_min, end_min in belegte_zeiten:
            if aktuelle_zeit < start_min:
                dauer = start_min - aktuelle_zeit
                freie_zeitraeume.append((
                    aktuelle_zeit,
                    start_min,
                    dauer
                ))
            aktuelle_zeit = max(aktuelle_zeit, end_min)

        if aktuelle_zeit < tag_ende_minuten:
            dauer = tag_ende_minuten - aktuelle_zeit
            freie_zeitraeume.append((
                aktuelle_zeit,
                tag_ende_minuten,
                dauer
            ))

        ergebnis = []
        for start_min, end_min, dauer in freie_zeitraeume:
            ergebnis.append((
                self.minuten_zu_zeit(start_min),
                self.minuten_zu_zeit(end_min),
                dauer
            ))

        return ergebnis

    def aktualisiere_freie_zeitraeume(self):
        self.coaching_zeitraeume_am_tag_compact = self.coaching_zeitraeume_am_tag.copy()

        try:
            self.bereinige_zeitraeume()
            self.freie_zeitraueme_in_minuten = self.berechne_freie_zeitraeume()
            # print(f"Freie Zeiträume berechnet: {len(self.freie_zeitraueme_in_minuten)} Slots gefunden")

            self.max_freie_minuten = 0
            for start, ende, dauer in self.freie_zeitraueme_in_minuten:
                # print(f"  Frei: {start}-{ende} ({dauer} Min)")
                if self.max_freie_minuten < dauer:
                    self.max_freie_minuten = dauer

        except ValueError as e:
            print(f"Fehler bei Zeitraum-Berechnung: {e}")
            self.freie_zeitraueme_in_minuten = []

def test_simple_class():

    # Ausführen
    test = TestKlasse()
    test.aktualisiere_freie_zeitraeume()

    print(f"{test.coaching_zeitraeume_am_tag}")
    print(f"{test.coaching_zeitraeume_am_tag_compact}")
    print(f"{test.freie_zeitraueme_in_minuten}")
    print(f"{test.max_freie_minuten}")
    print(f"{type(test.meinattribut)}")

def test_simple_loop_test():

    for x in range(0, 20, 1):
        for y in range(0, 20, 1):
            if y >= 10:
                break
            print(f"x: {x}, y: {y}")


    for i in range(0, 20, 1):
        print(f"{i} {x}")

# Optionaler Direktrun
if __name__ == "__main__":
    # test_simple_class()
    test_simple_loop_test()



