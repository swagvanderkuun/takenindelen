"""Starten van de app: vaste paden, herkennen wat er al draait, wachten en stoppen.

Gebruikt alleen de standaardbibliotheek, zodat de pictogram-app snel antwoord krijgt.

    python -m taken.start --ouder PID

start de server op de achtergrond en schrijft één regel als uitkomst:
"gestart PID", "eigen", "bezet" of "mislukt: uitleg".
"""
import argparse
import http.client
import json
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

APP = "takenindeling"
PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data" / "taken.db"
LOG = PROJECT / "data" / "app.log"
POORT = 5050
WACHTTIJD = 90


def adres(poort):
    return f"http://127.0.0.1:{poort}"


def poortstatus(poort):
    """'vrij', 'eigen' (Takenindeling antwoordt) of 'bezet' (iets anders)."""
    try:
        socket.create_connection(("127.0.0.1", poort), timeout=2).close()
    except OSError:
        return "vrij"
    # rechtstreeks, dus nooit via een ingestelde proxy
    verbinding = http.client.HTTPConnection("127.0.0.1", poort, timeout=3)
    try:
        verbinding.request("GET", "/api/wie")
        antwoord = verbinding.getresponse()
        if antwoord.status == 200 and json.loads(antwoord.read(1000)).get("app") == APP:
            return "eigen"
    except (OSError, ValueError, AttributeError, http.client.HTTPException):
        pass
    finally:
        verbinding.close()
    return "bezet"


def wacht_op_server(poort, leeft=lambda: True, wachttijd=WACHTTIJD):
    """True zodra de app antwoordt; False als zij stopt of te lang wegblijft."""
    eind = time.monotonic() + wachttijd
    while time.monotonic() < eind and leeft():
        if poortstatus(poort) == "eigen":
            return True
        time.sleep(0.2)
    return False


def open_als_klaar(poort, openen=webbrowser.open, wachttijd=WACHTTIJD):
    """Opent de browser op de achtergrond, maar pas als de server antwoordt."""
    def taak():
        if wacht_op_server(poort, wachttijd=wachttijd):
            openen(adres(poort))
    draad = threading.Thread(target=taak, daemon=True)
    draad.start()
    return draad


def proces_bestaat(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def bewaak_ouder(pid, stoppen=lambda: os._exit(0), pauze=1.0):
    """Stopt de server als het proces dat haar startte verdwijnt (alleen Mac/Linux)."""
    if os.name == "nt":  # os.kill zou het proces op Windows beëindigen
        raise RuntimeError("--ouder wordt op Windows niet gebruikt")

    def taak():
        while proces_bestaat(pid):
            time.sleep(pauze)
        stoppen()
    threading.Thread(target=taak, daemon=True).start()


def logregels(pad):
    """Het einde van het logbestand, voor een foutmelding."""
    try:
        tekst = Path(pad).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return " ".join(r.strip() for r in tekst.split("\n") if r.strip())[-400:]


def start_op_achtergrond(poort=POORT, data=DATA, ouder=None, openen=webbrowser.open,
                         browser=True, log=LOG, wachttijd=WACHTTIJD):
    status = poortstatus(poort)
    if status == "eigen":
        if browser:
            openen(adres(poort))
        return "eigen"
    if status == "bezet":
        return "bezet"
    log = Path(log)
    log.parent.mkdir(parents=True, exist_ok=True)
    opdracht = [sys.executable, "-m", "taken", "--poort", str(poort), "--data", str(data),
                "--geen-browser"]
    if ouder:
        opdracht += ["--ouder", str(ouder)]
    with open(log, "wb") as uit:
        proces = subprocess.Popen(
            opdracht, cwd=PROJECT, stdin=subprocess.DEVNULL, stdout=uit, stderr=subprocess.STDOUT,
            env={**os.environ, "PYTHONUTF8": "1"}, start_new_session=True)
    if wacht_op_server(poort, lambda: proces.poll() is None, wachttijd):
        if browser:
            openen(adres(poort))
        return f"gestart {proces.pid}"
    if proces.poll() is None:
        proces.kill()
    return "mislukt: " + (logregels(log) or "de app antwoordde niet op tijd")


def main(argv=None):
    p = argparse.ArgumentParser(description="Start Takenindeling op de achtergrond")
    p.add_argument("--poort", type=int, default=POORT)
    p.add_argument("--data", default=str(DATA))
    p.add_argument("--ouder", type=int)
    p.add_argument("--geen-browser", action="store_true")
    a = p.parse_args(argv)
    try:
        uit = start_op_achtergrond(a.poort, a.data, a.ouder, browser=not a.geen_browser)
    except OSError as e:
        uit = f"mislukt: {e}"
    print(uit)


if __name__ == "__main__":
    main()
