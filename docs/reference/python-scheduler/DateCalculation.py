import itertools
from datetime import datetime, timedelta
from dataclasses import dataclass

@dataclass
class Day:
    datum: str              # z.B. "30.12.2025"
    relative_woche: int     # Relativer Wert 1
    freie_zeitraueme_mit_minuten_non_strict = []      # immer None für den Datentyp Day
    max_freie_minuten_non_strict = -1

    wochentag: str      # z.B. "Dienstag"
    max_freie_ue_non_strict = None


def tage_im_zeitraum(start: str, ende: str) -> list[Day]:
    datum_format = "%d.%m.%Y"
    wochentage_deutsch = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]

    start_datum = datetime.strptime(start, datum_format)
    end_datum = datetime.strptime(ende, datum_format)

    # Berechne das Ende der ersten Woche (nächster Sonntag nach start_datum)
    start_wochentag = start_datum.weekday()  # Montag = 0, Sonntag = 6
    tage_bis_sonntag = (6 - start_wochentag)  # Anzahl Tage bis Sonntag
    erste_woche_ende = start_datum + timedelta(days=tage_bis_sonntag)

    tage = []
    aktuelles_datum = start_datum

    while aktuelles_datum <= end_datum:
        if aktuelles_datum <= erste_woche_ende:
            relative_woche = 1
        else:
            # Berechne vollständige Kalenderwochen seit dem Montag nach der ersten Woche
            erster_montag = erste_woche_ende + timedelta(days=1)
            tage_seit_erstem_montag = (aktuelles_datum - erster_montag).days
            relative_woche = 2 + (tage_seit_erstem_montag // 7)

        tag = Day(
            datum=aktuelles_datum.strftime(datum_format),
            wochentag=wochentage_deutsch[aktuelles_datum.weekday()],
            relative_woche=relative_woche
        )

        tage.append(tag)
        aktuelles_datum += timedelta(days=1)

    return tage


class TerminVerteiler:

    @staticmethod
    def sortierte_kombis(tage: list[str], tage_index: dict[str, int], n: int) -> list[tuple[str]]:
        def bewertung(kombi):
            indices = sorted(tage_index[tag] for tag in kombi)

            # Spezialfall: nur ein Termin (Mittwoch optimal)
            if len(indices) == 1:
                return 2.5 - abs(indices[0] - 2)  # Index 2 = Mittwoch

            # Abstände berechnen
            abstaende = [indices[i+1] - indices[i] for i in range(len(indices)-1)]

            # Bewertung: min-Abstand hoch + etwas Gewicht auf Gleichmäßigkeit
            return min(abstaende) + (sum(abstaende) / len(abstaende)) * 0.1

        # Alle Kombinationen erzeugen
        kombis = list(itertools.combinations(tage, n))

        # Nach Bewertung sortieren (beste zuerst)
        kombis.sort(key=bewertung, reverse=True)
        return kombis


def test_wochentag_verteilung():
    tage = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"]
    woche_= 1
    wochen_tage = ["1", "2", "3", "4", "5"]
    tage_index = {tag: i for i, tag in enumerate(tage)}

    for n in range(1, 6):
        print(f"\nBeste Kombinationen für {n} Termin(e):")
        top_kombis = TerminVerteiler.sortierte_kombis(tage, tage_index, n)
        for k in top_kombis:
            print(" ", k)

def test_tage_im_zeitraum():
    tage = tage_im_zeitraum("01.08.2025", "15.08.2025")

    for tag in tage:  # tage[:5]: Nur die ersten 5 Tage ausgeben
        print(tag)

if __name__ == "__main__":
    test_tage_im_zeitraum()
