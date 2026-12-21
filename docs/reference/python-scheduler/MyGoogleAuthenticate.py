# Backend/MyGoogleAuthenticate.py
from pathlib import Path
import sys, os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]  # passe ggf. an

def _app_root() -> Path:
    # Ordner der EXE bzw. des Skripts
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    # Datei liegt in Backend/, daher eine Ebene hoch = Projektroot
    return Path(__file__).resolve().parent.parent

def _credentials_path() -> Path:
    """
    Suche credentials.json:
    1) neben der EXE (oder Projektroot)        -> <root>/credentials.json
    2) fallback: in Backend/ (Dev-Phase)       -> <root>/Backend/credentials.json
    """
    candidates = [
        _app_root() / "credentials.json",
        _app_root() / "Backend" / "credentials.json",
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError("credentials.json nicht gefunden. Erwartet in:\n" +
                            "\n".join(str(c) for c in candidates))

def _token_path() -> Path:
    """
    Ort für das persistente Token (schreibbar!):
    %APPDATA%/PBTeamGoogleCalendar/token.json  (Windows)
    """
    base = Path(os.getenv("APPDATA", Path.home() / ".pbteamgc")) / "PBTeamGoogleCalendar"
    base.mkdir(parents=True, exist_ok=True)
    return base / "token.json"

def authenticate():
    token_path = _token_path()
    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            cred_file = _credentials_path()            # <- hier liegt dein client_secret
            flow = InstalledAppFlow.from_client_secrets_file(str(cred_file), SCOPES)
            # Öffnet Browser zur Einwilligung; port=0 nimmt einen freien Port
            creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json(), encoding="utf-8")

    return build("calendar", "v3", credentials=creds)


# import os
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from googleapiclient.discovery import build
#
# SCOPES = ['https://www.googleapis.com/auth/calendar']
#
# # Hole den Pfad zum Ordner, in dem dieses Skript liegt
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#
# def authenticate():
#     creds = None
#
#     token_path = os.path.join(BASE_DIR, "token.json")
#     credentials_path = os.path.join(BASE_DIR, "credentials.json")
#
#     # Prüfen, ob ein gespeichertes Token existiert
#     if os.path.exists(token_path):
#         creds = Credentials.from_authorized_user_file(token_path, SCOPES)
#
#     # Falls kein Token vorhanden oder nicht mehr gültig
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
#             creds = flow.run_local_server(port=0)
#
#         # Token speichern
#         with open(token_path, "w") as token_file:
#             token_file.write(creds.to_json())
#
#     return build("calendar", "v3", credentials=creds)
