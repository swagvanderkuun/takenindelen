"""Starten: vaste paden, herkennen van de poort, browser openen en meestoppen."""
import http.server
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from taken import __main__ as M
from taken import config as C
from taken import start as S


def vrije_poort():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def server(poort, data, *extra, cwd=S.PROJECT):
    omgeving = {**os.environ, "PYTHONPATH": str(S.PROJECT)}
    return subprocess.Popen(
        [sys.executable, "-m", "taken", "--poort", str(poort), "--data", str(data),
         "--geen-browser", *extra],
        cwd=cwd, env=omgeving, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stop(proces):
    if proces.poll() is None:
        proces.kill()
    proces.wait(timeout=10)


def test_standaardpaden_hangen_niet_van_de_map_af(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert Path(M.argumenten([]).data) == S.PROJECT / "data" / "taken.db"
    assert M.argumenten(["--data", "x.db"]).data == "x.db"
    assert C.laad()["vereniging"]["naam"]


def test_starten_vanuit_een_andere_map(tmp_path):
    poort = vrije_poort()
    p = server(poort, "eigen.db", cwd=tmp_path)
    try:
        assert S.wacht_op_server(poort, lambda: p.poll() is None, 60)
        assert (tmp_path / "eigen.db").exists()
    finally:
        stop(p)


class Vreemd(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'["iets anders"]')

    def log_message(self, *a):
        pass


@pytest.fixture
def vreemd_programma():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Vreemd)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def test_poort_vrij_eigen_en_bezet(tmp_path, vreemd_programma):
    poort = vrije_poort()
    assert S.poortstatus(poort) == "vrij"
    assert S.poortstatus(vreemd_programma) == "bezet"
    p = server(poort, tmp_path / "t.db")
    try:
        assert S.wacht_op_server(poort, lambda: p.poll() is None, 60)
        assert S.poortstatus(poort) == "eigen"
    finally:
        stop(p)


def test_achtergrondstart(tmp_path, vreemd_programma):
    geopend = []
    assert S.start_op_achtergrond(vreemd_programma, openen=geopend.append) == "bezet"
    assert geopend == []
    poort, log = vrije_poort(), tmp_path / "app.log"
    uit = S.start_op_achtergrond(poort, tmp_path / "t.db", openen=geopend.append, log=log)
    soort, pid = uit.split()
    try:
        assert soort == "gestart" and geopend == [S.adres(poort)]
        assert S.start_op_achtergrond(poort, openen=geopend.append) == "eigen"
        assert len(geopend) == 2
    finally:
        os.kill(int(pid), 9)
        os.waitpid(int(pid), 0)


def test_mislukte_start_geeft_de_reden(tmp_path):
    kapot = tmp_path / "bestand"
    kapot.write_text("x", encoding="utf-8")
    uit = S.start_op_achtergrond(vrije_poort(), kapot / "t.db", openen=lambda u: None,
                                 log=tmp_path / "app.log")
    assert uit.startswith("mislukt: ") and "bestand" in uit


def test_browser_pas_als_de_server_antwoordt(tmp_path):
    poort, geopend = vrije_poort(), []
    draad = S.open_als_klaar(poort, openen=geopend.append, wachttijd=60)
    time.sleep(1.5)
    assert geopend == []
    p = server(poort, tmp_path / "t.db")
    try:
        draad.join(60)
        assert geopend == [S.adres(poort)]
    finally:
        stop(p)


@pytest.mark.skipif(os.name == "nt", reason="alleen voor de Mac-app")
def test_server_stopt_met_het_bewaakte_proces(tmp_path):
    ouder = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"])
    poort, los = vrije_poort(), vrije_poort()
    bewaakt = server(poort, tmp_path / "a.db", "--ouder", str(ouder.pid))
    vrij = server(los, tmp_path / "b.db")
    try:
        assert S.wacht_op_server(poort, lambda: bewaakt.poll() is None, 60)
        assert S.wacht_op_server(los, lambda: vrij.poll() is None, 60)
        stop(ouder)
        bewaakt.wait(timeout=5)
        assert S.poortstatus(poort) == "vrij" and vrij.poll() is None
    finally:
        for p in (ouder, bewaakt, vrij):
            stop(p)
