"""Zet het pictogram "Takenindeling" op deze computer: python -m taken.installeer

Mac: een app in ~/Applications. Windows: snelkoppelingen op het bureaublad en in
het Startmenu. Beide verwijzen naar deze projectmap en de bijbehorende .venv.
"""
import argparse
import base64
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import start as S

NAAM = "Takenindeling"
BUNDEL = "nl.takenindeling.app"
MERK = "Takenindeling (lokale app)"
PICTOGRAM = Path(__file__).resolve().parent / "pictogram"


class InstallatieFout(Exception):
    pass


# ---------- Mac ----------
APPLESCRIPT = '''property projectmap : {projectmap}
property poort : {poort}
property gegevens : {gegevens}
property extra : {extra}
property serverpid : ""

on run
    my openen()
end run

on reopen
    my openen()
end reopen

on quit
    my stoppen()
    continue quit
end quit

on openen()
    try
        do shell script "test -x " & quoted form of (projectmap & "/.venv/bin/python") & " && test -f " & quoted form of (projectmap & "/taken/start.py")
    on error
        my melding("De projectmap is niet gevonden:" & return & projectmap & return & return & "Is de map verplaatst? Installeer Takenindeling dan opnieuw vanuit de nieuwe map met: python -m taken.installeer")
        quit
        return
    end try
    try
        -- $PPID is deze app: verdwijnt zij, dan stopt de server
        set uitkomst to do shell script "cd " & quoted form of projectmap & " && PYTHONUTF8=1 .venv/bin/python -m taken.start --ouder $PPID --poort " & poort & " --data " & quoted form of gegevens & extra
    on error fouttekst
        set uitkomst to "mislukt: " & fouttekst
    end try
    if uitkomst starts with "gestart " then
        set serverpid to text 9 thru -1 of uitkomst
    else if uitkomst is "bezet" then
        my melding("Poort " & poort & " is in gebruik door een ander programma." & return & return & "Draait er nog een eerder gestarte Takenindeling in de terminal, stop die dan eerst met Ctrl+C.")
        if serverpid is "" then quit
    else if uitkomst is not "eigen" then
        if uitkomst is "" then set uitkomst to "Geen uitleg ontvangen. Kijk in data/app.log of start via de terminal: python -m taken"
        my melding("Takenindeling kan niet starten." & return & return & uitkomst)
        if serverpid is "" then quit
    end if
end openen

on stoppen()
    if serverpid is "" then return
    try
        do shell script "if ps -p " & serverpid & " -o command= | grep -q -- '-m taken'; then kill " & serverpid & "; for i in 1 2 3 4 5 6 7 8 9 10; do kill -0 " & serverpid & " 2>/dev/null || break; sleep 0.2; done; fi"
    end try
    set serverpid to ""
end stoppen

on melding(tekst)
    activate
    display dialog tekst with title "Takenindeling" buttons {{"OK"}} default button "OK" with icon caution
end melding
'''


def _as_tekst(waarde):
    return '"' + str(waarde).replace("\\", "\\\\").replace('"', '\\"') + '"'


def applescript(projectmap=S.PROJECT, poort=S.POORT, gegevens=S.DATA, browser=True):
    return APPLESCRIPT.format(
        projectmap=_as_tekst(projectmap), poort=_as_tekst(int(poort)), gegevens=_as_tekst(gegevens),
        extra=_as_tekst("" if browser else " --geen-browser"))


def _bundel_id(app):
    try:
        with open(app / "Contents" / "Info.plist", "rb") as f:
            return plistlib.load(f).get("CFBundleIdentifier")
    except (OSError, plistlib.InvalidFileException):
        return None


def _draai(opdracht):
    r = subprocess.run(opdracht, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise InstallatieFout(f"{opdracht[0]} mislukte: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def installeer_mac(map_=None, **instellingen):
    map_ = Path(map_) if map_ else Path.home() / "Applications"
    doel = map_ / f"{NAAM}.app"
    if (doel.exists() or doel.is_symlink()) and (doel.is_symlink() or _bundel_id(doel) != BUNDEL):
        raise InstallatieFout(f"{doel} is een andere app en blijft ongemoeid. Verplaats die eerst.")
    map_.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tijdelijk:
        bron = Path(tijdelijk) / "app.applescript"
        bron.write_text(applescript(**instellingen), encoding="utf-16")
        app = Path(tijdelijk) / f"{NAAM}.app"
        _draai(["osacompile", "-s", "-o", str(app), str(bron)])  # -s: blijft open

        inhoud = app / "Contents"
        shutil.copyfile(PICTOGRAM / "takenindeling.icns", inhoud / "Resources" / "applet.icns")
        (inhoud / "Resources" / "Assets.car").unlink(missing_ok=True)  # gaat anders voor
        with open(inhoud / "Info.plist", "rb") as f:
            plist = plistlib.load(f)
        plist.pop("CFBundleIconName", None)
        plist.update(CFBundleIdentifier=BUNDEL, CFBundleName=NAAM, CFBundleIconFile="applet")
        with open(inhoud / "Info.plist", "wb") as f:
            plistlib.dump(plist, f)
        _draai(["codesign", "--force", "--deep", "--sign", "-", str(app)])

        if doel.exists():
            shutil.rmtree(doel)  # hierboven vastgesteld: eerdere versie van deze app
        shutil.move(app, doel)
    return [f"Geïnstalleerd: {doel}",
            "Open Takenindeling via Launchpad of Spotlight; sleep het pictogram naar het Dock."]


# ---------- Windows ----------
def _ps_tekst(waarde):
    tekst = str(waarde)
    for teken in "'\u2018\u2019\u201a\u201b":  # PowerShell ziet deze allemaal als aanhalingsteken
        tekst = tekst.replace(teken, teken * 2)
    return f"'{tekst}'"


def powershell_script(projectmap=S.PROJECT):
    p = Path(projectmap)
    return f"""$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$shell = New-Object -ComObject WScript.Shell
foreach ($map in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) {{
    $pad = Join-Path $map {_ps_tekst(NAAM + '.lnk')}
    if ((Test-Path -LiteralPath $pad) -and ($shell.CreateShortcut($pad).Description -ne {_ps_tekst(MERK)})) {{
        Write-Output "Ongemoeid gelaten, dit is een andere snelkoppeling: $pad"
        continue
    }}
    $s = $shell.CreateShortcut($pad)
    $s.TargetPath = {_ps_tekst(p / '.venv' / 'Scripts' / 'pythonw.exe')}
    $s.Arguments = '-m taken.venster'
    $s.WorkingDirectory = {_ps_tekst(p)}
    $s.IconLocation = {_ps_tekst(str(p / 'taken' / 'pictogram' / 'takenindeling.ico') + ',0')}
    $s.Description = {_ps_tekst(MERK)}
    $s.Save()
    Write-Output "Geplaatst: $pad"
}}
"""


def installeer_windows(projectmap=S.PROJECT, draai=_draai):
    code = base64.b64encode(powershell_script(projectmap).encode("utf-16-le")).decode("ascii")
    uit = draai(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", code])
    return [r for r in uit.splitlines() if r.strip()]


# ---------- keuze ----------
def installeer(systeem=None, **instellingen):
    systeem = systeem or sys.platform
    if systeem not in ("darwin", "win32"):
        raise InstallatieFout("Een pictogram kan alleen op Mac en Windows. "
                              "Start hier via de terminal: python -m taken")
    python = S.PROJECT / ".venv" / ("Scripts/pythonw.exe" if systeem == "win32" else "bin/python")
    if not python.exists():
        raise InstallatieFout(f"{python} ontbreekt. Maak eerst de .venv aan (zie README.md).")
    return installeer_mac(**instellingen) if systeem == "darwin" else installeer_windows()


def main(argv=None):
    p = argparse.ArgumentParser(description="Installeer het pictogram van Takenindeling")
    p.add_argument("--map", help="(Mac) andere doelmap, voor testen")
    p.add_argument("--poort", type=int, default=S.POORT)
    p.add_argument("--data", default=str(S.DATA))
    p.add_argument("--geen-browser", action="store_true")
    a = p.parse_args(argv)
    instellingen = {}
    if sys.platform == "darwin":
        instellingen = {"map_": a.map, "poort": a.poort, "gegevens": Path(a.data).resolve(),
                        "browser": not a.geen_browser}
    try:
        print("\n".join(installeer(**instellingen)))
    except InstallatieFout as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
