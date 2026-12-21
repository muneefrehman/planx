import pickle
import datetime
import os

from Backend.MyDataReader import get_teilnehmer_alle_termine


def backup_calendar_events(events, backup_dir="../Backups"):
    """
    Speichert eine Liste von CoachingTermin-Objekten als Binärdatei (Pickle).
    """
    os.makedirs(backup_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"kalender_backup_{timestamp}.pkl"
    filepath = os.path.join(backup_dir, filename)

    with open(filepath, "wb") as f:
        pickle.dump(events, f)

    print(f"Backup erstellt: {filepath}")

    return filepath


def load_backup(filepath):
    """
    Lädt eine gespeicherte Backup-Datei und gibt die Liste von CoachingTermin-Objekten zurück.
    """
    with open(filepath, "rb") as f:
        return pickle.load(f)

def load_backup(filepath):
    """
    Lädt eine gespeicherte Backup-Datei und gibt die Liste von CoachingTermin-Objekten zurück.
    """
    with open(filepath, "rb") as f:
        return pickle.load(f)

def lade_letztes_backup(backup_dir="backups"):
    """
    Lädt das zuletzt erstellte Backup (Pickle-Datei) und gibt die Liste von CoachingTermin-Objekten zurück.
    """
    if not os.path.exists(backup_dir):
        print("Kein Backup-Ordner gefunden.")
        return None

    files = [f for f in os.listdir(backup_dir) if f.startswith("kalender_backup_") and f.endswith(".pkl")]
    if not files:
        print("Kein Backup gefunden.")
        return None

    # Neueste Datei finden (nach Dateiname sortiert – Zeitstempel ist im Namen)
    files.sort()
    latest_file = files[-1]
    latest_path = os.path.join(backup_dir, latest_file)

    with open(latest_path, "rb") as f:
        data = pickle.load(f)

    print(f"Backup geladen: {latest_path}")
    return data


def lösche_letztes_backup(backup_dir="backups"):
    """
    Löscht das zuletzt erstellte Backup (Pickle-Datei).
    """
    if not os.path.exists(backup_dir):
        print("Kein Backup-Ordner gefunden.")
        return False

    files = [f for f in os.listdir(backup_dir) if f.startswith("kalender_backup_") and f.endswith(".pkl")]
    if not files:
        print("Kein Backup gefunden.")
        return False

    files.sort()
    latest_file = files[-1]
    latest_path = os.path.join(backup_dir, latest_file)

    os.remove(latest_path)
    print(f"Backup gelöscht: {latest_path}")
    return True

def bereinige_backups(backup_dir="backups", keep=100):
    """
    Behält nur die neuesten 'keep' Backups und löscht alle älteren.
    :param backup_dir: Verzeichnis, in dem die Backups liegen.
    :param keep: Anzahl der Backups, die behalten werden sollen.
    """
    if not os.path.exists(backup_dir):
        print("Kein Backup-Ordner gefunden.")
        return

    # Alle Backups finden
    files = [os.path.join(backup_dir, f) for f in os.listdir(backup_dir)
             if f.startswith("kalender_backup_") and f.endswith(".pkl")]

    if len(files) <= keep:
        print(f"Es gibt nur {len(files)} Backups – nichts zu löschen.")
        return

    # Dateien nach Änderungsdatum sortieren (älteste zuerst)
    files.sort(key=os.path.getmtime)

    # Dateien, die gelöscht werden sollen (alle außer den letzten 'keep')
    to_delete = files[:-keep]

    # Löschen
    for file_path in to_delete:
        os.remove(file_path)
        print(f"Backup gelöscht: {file_path}")

    print(f"{len(to_delete)} alte Backups gelöscht. {keep} letzte bleiben erhalten.")

def lade_backup_vor_datum(before_day, backup_dir="backups"):
    """
    Lädt das neueste Backup, das vor before_day erstellt wurde.
    :param before_day: Datum im Format "DD.MM.YYYY"
    :param backup_dir: Verzeichnis mit den Backups
    :return: Liste von CoachingTermin-Objekten oder None
    """
    try:
        cutoff_date = datetime.datetime.strptime(before_day, "%d.%m.%Y")
    except ValueError:
        print("Ungültiges Datumsformat. Bitte DD.MM.YYYY verwenden.")
        return None

    if not os.path.exists(backup_dir):
        print("Kein Backup-Ordner gefunden.")
        return None

    # Alle Backup-Dateien mit Zeitstempel im Namen sammeln
    files = []
    for f in os.listdir(backup_dir):
        if f.startswith("kalender_backup_") and f.endswith(".pkl"):
            try:
                timestamp_str = f.replace("kalender_backup_", "").replace(".pkl", "")
                file_date = datetime.datetime.strptime(timestamp_str, "%Y-%m-%d_%H-%M-%S")
                if file_date < cutoff_date:
                    files.append((file_date, os.path.join(backup_dir, f)))
            except ValueError:
                continue  # Falls ein Dateiname nicht passt

    if not files:
        print("Kein Backup vor diesem Datum gefunden.")
        return None

    # Neueste Datei vor dem Stichtag auswählen
    files.sort(key=lambda x: x[0])
    latest_before_date = files[-1][1]

    with open(latest_before_date, "rb") as f:
        data = pickle.load(f)

    print(f"Backup geladen: {latest_before_date}")
    return data



if __name__ == "__main__":
    api_termine, manuell_eingetragene_termine = eingetragene_teilnehmer_termine = get_teilnehmer_alle_termine()

    termine = api_termine + manuell_eingetragene_termine


    f = backup_calendar_events(termine)
    print(f"Backup gespeichert {f}")

    termine = lade_letztes_backup()

    # bereinige_backups()

    lade_backup_vor_datum("01.01.2022")

    # print("termine nachher")
    # for t in termine:
    #     print(t)