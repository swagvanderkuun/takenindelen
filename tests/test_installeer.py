"""Installeren van het pictogram (Mac en Windows) en het venster."""
import base64
import os
import plistlib
import subprocess
import sys

import pytest

from taken import installeer as I
from taken import start as S
from taken import venster as V
from tests.test_start import Vreemd, vreemd_programma, vrije_poort  # noqa: F401

alleen_mac = pytest.mark.skipif(sys.platform != "darwin", reason="alleen op een Mac")


def test_keuze_per_systeem(monkeypatch, tmp_path):
    gekozen = []
    monkeypatch.setattr(I, "installeer_mac", lambda **k: gekozen.append("mac") or [])
    monkeypatch.setattr(I, "installeer_windows", lambda: gekozen.append("windows") or [])
    for map_ in ("bin", "Scripts"):
        (tmp_path / ".venv" / map_).mkdir(parents=True)
    (tmp_path / ".venv" / "bin" / "python").touch()
    (tmp_path / ".venv" / "Scripts" / "pythonw.exe").touch()
    monkeypatch.setattr(S, "PROJECT", tmp_path)
    I.installeer("darwin")
    I.installeer("win32")
    assert gekozen == ["mac", "windows"]
    with pytest.raises(I.InstallatieFout, match="alleen op Mac en Windows"):
        I.installeer("linux")


@alleen_mac
def test_mac_app_maken_en_vervangen(tmp_path):
    project = tmp_path / "map met spatie én accent"
    I.installeer_mac(tmp_path, projectmap=project)
    app = tmp_path / "Takenindeling.app"
    inhoud = app / "Contents"
    with open(inhoud / "Info.plist", "rb") as f:
        plist = plistlib.load(f)
    assert plist["CFBundleIdentifier"] == I.BUNDEL and plist["OSAAppletStayOpen"]
    assert (inhoud / "Resources" / "applet.icns").read_bytes() == (I.PICTOGRAM / "takenindeling.icns").read_bytes()
    bron = subprocess.run(["osadecompile", str(app)], capture_output=True, check=True).stdout.decode()
    assert "map met spatie én accent" in bron
    subprocess.run(["codesign", "--verify", "--deep", str(app)], check=True)

    (inhoud / "oud").touch()
    I.installeer_mac(tmp_path, projectmap=project)
    assert app.exists() and not (inhoud / "oud").exists()


@alleen_mac
def test_mac_andere_app_blijft_staan(tmp_path):
    ander = tmp_path / "Takenindeling.app" / "Contents"
    ander.mkdir(parents=True)
    with open(ander / "Info.plist", "wb") as f:
        plistlib.dump({"CFBundleIdentifier": "com.voorbeeld.anders"}, f)
    with pytest.raises(I.InstallatieFout, match="ongemoeid"):
        I.installeer_mac(tmp_path)
    assert I._bundel_id(ander.parent) == "com.voorbeeld.anders"


def test_windows_opdracht(tmp_path):
    project = tmp_path / "Anne's map én ‘meer’"
    opdrachten = []
    uit = I.installeer_windows(project, draai=lambda o: opdrachten.append(o) or "Geplaatst: x\r\n\r\n")
    assert uit == ["Geplaatst: x"]
    assert opdrachten[0][0] == "powershell" and opdrachten[0][-2] == "-EncodedCommand"
    script = base64.b64decode(opdrachten[0][-1]).decode("utf-16-le")
    assert "Anne''s map én ‘‘meer’’" in script
    for deel in ("GetFolderPath('Desktop')", "GetFolderPath('Programs')", "pythonw.exe",
                 "-m taken.venster", "takenindeling.ico,0"):
        assert deel in script
    # een snelkoppeling van iets anders wordt overgeslagen
    assert f"Description -ne '{I.MERK}'" in script and "continue" in script


def test_venster_opent_alleen_wat_al_draait(monkeypatch):
    monkeypatch.setattr(S, "poortstatus", lambda p: "eigen")
    geopend, meldingen = [], []
    V.main(["--poort", "1234"], openen=geopend.append, melding=meldingen.append)
    assert geopend == [S.adres(1234)] and meldingen == []


def test_venster_meldt_bezette_poort(vreemd_programma):
    geopend, meldingen = [], []
    V.main(["--poort", str(vreemd_programma)], openen=geopend.append, melding=meldingen.append)
    assert geopend == [] and "in gebruik" in meldingen[0]


def test_installatiebestanden_in_de_hoofdmap():
    bat = (S.PROJECT / "Installeren.bat").read_bytes()
    assert bat.isascii() and b"\n" not in bat.replace(b"\r\n", b"")  # Windows-regeleinden
    command = S.PROJECT / "Installeren.command"
    assert b"\r" not in command.read_bytes()
    if os.name != "nt":
        assert os.access(command, os.X_OK)
        subprocess.run(["bash", "-n", str(command)], check=True)
    for tekst in (bat.decode(), command.read_text(encoding="utf-8")):
        assert "-m taken.installeer" in tekst and "requirements.txt" in tekst
        assert "rmdir" not in tekst and "rm -" not in tekst  # niets wissen
