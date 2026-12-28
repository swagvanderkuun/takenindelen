import io
import re
import xml.etree.ElementTree as ET

import pytest

from taken import publicatie as P
from taken.web import maak_app
from tests.hulp import dienst, excel, wed

NAMEN = ["Maximiliaan Alexander van der Lange-Achternaam " + l for l in "abcd"]
RIJEN = [[n, "MSE-1", "", "Ja"] for n in NAMEN] + [[f"Jan Jeugd{l}", "X14-1", "", "Ja"] for l in "abcdefgh"]
TEAMS = ["X12-1", "M16-1*", "X14-1", "X12-1", "M16-1*", "X14-1"]
TIJDEN = ["10:00", "10:00", "13:00", "13:00", "16:00", "16:00"]
ZES = [wed(i + 1, t, TIJDEN[i], veld=f"Veld {i % 2 + 1}") for i, t in enumerate(TEAMS)]
K = {"X-Taken": "1"}


@pytest.fixture
def app(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, ZES)
    d.maak_voorstel()
    return d, maak_app(d).test_client()


def test_alleen_definitief(app):
    d, c = app
    r = c.get("/publicatie/2027-01-09.svg")
    assert r.status_code == 400 and "definitieve" in r.json["fout"]


def test_svg_zes_wedstrijden(app):
    d, c = app
    d.zet_plek("1:F1", None)
    d.zet_plek("1:F2", "jan jeugda")  # afwijking: mag niet in de publicatie
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    r = c.get("/publicatie/2027-01-09.svg")
    boom = ET.fromstring(r.data)
    teksten = [t.text for t in boom.iter("{http://www.w3.org/2000/svg}text")]
    assert boom.get("width") == "1240"
    assert sum(" – " in t for t in teksten) == 6 and "Gezocht! Meld je aan" in teksten
    assert not re.search(r"\bpt\b|punten|beginstand|afwijk|mag niet|vrijgesteld", " ".join(teksten), re.I)
    tijden = [t for t in teksten if re.fullmatch(r"\d\d:\d\d", t)]
    assert tijden == sorted(tijden)
    onder = max(float(e.get("y", 0)) + float(e.get("height", 0)) for e in boom.iter("{http://www.w3.org/2000/svg}rect"))
    assert onder <= 1754
    pagina = c.get("/publicatie/afdruk?dagen=2027-01-09").get_data(as_text=True)
    assert pagina.count('class="pagina"') == 1 and "size:A4" in pagina


def test_verkorte_namen():
    uit = P.verkorte_namen(["Jan Jansen", "Jan Jacobs", "Piet van Dam", "Cher", "Kim Bos", "Kim Bosman"])
    assert uit["Jan Jansen"] == "Jan Jan." and uit["Jan Jacobs"] == "Jan Jac."
    assert uit["Piet van Dam"] == "Piet D." and uit["Cher"] == "Cher"
    assert len(set(uit.values())) == len(uit)
    assert P.verkorte_namen(["Jan Jansen"])["Jan Jansen"] == "Jan J."


def test_namen_worden_geescaped():
    g = {"plekken": {"1:F1": {"naam": "<script>", "soort": "F", "nr": 1}}, "wedstrijden": {"1": ZES[0]}}
    assert "<script>" not in P.svg("2027-01-09", g, "BV & Co")


def test_beveiliging_en_upload(app):
    _, c = app
    assert c.post("/api/voorstel", json={}).status_code == 403
    assert c.get("/api/staat", headers={"Host": "kwaad.example"}).status_code == 403
    r = c.post("/api/leden", headers=K, data={"bestand": (io.BytesIO(excel(RIJEN)), "l.xlsx")})
    assert r.status_code == 200 and r.json["ledenbestand"] == "l.xlsx"
    assert c.get("/").status_code == 200 and c.get("/static/app.js").status_code == 200


# ---------- totaaloverzicht ----------
def dag(wid, tijd, veld, namen, team="X12-1"):
    """namen: vier namen of None (F1, F2, T1, T2)."""
    plekken = {f"{wid}:{s}{n}": {"lid": naam and naam.casefold(), "naam": naam, "soort": s, "nr": n, "punten": 150}
               for naam, (s, n) in zip(namen, [("F", 1), ("F", 2), ("T", 1), ("T", 2)])}
    return {"plekken": plekken, "wedstrijden": {str(wid): wed(wid, team, tijd, veld=veld)}}


def samen(*gegevens):
    return {k: {a: b for g in gegevens for a, b in g[k].items()} for k in ("plekken", "wedstrijden")}


DAGEN_T = [("2027-02-06", dag(3, "15:00", "Veld 1", ["Jan Jacobs", "Bo Els", None, "Anna Bos"])),
           ("2027-01-09", samen(dag(2, "17:00", "Veld 1", ["Jan Jansen", "Anna Bos", "Cor Dijk", "Bo Els"], "X14-1"),
                                dag(1, "15:00", "Veld 2", ["Jan Jansen", "Bo Els", "Cor Dijk", "Anna Bos"])))]


def delen(html):
    wedstrijden, leden = html.split('<section class="leden">')
    return wedstrijden, leden


def test_totaal_per_wedstrijd():
    deel = delen(P.totaal(DAGEN_T, "BV Test"))[0]
    koppen = re.findall(r"<h3>(.*?)</h3>", deel)
    assert [k.split(" · ")[0] for k in koppen] == ["15:00", "17:00", "15:00"]  # per datum op tijd
    assert deel.index("9 januari") < deel.index("6 februari") and deel.count("<h2>") == 2
    assert deel.count("Gezocht!") == 1


def test_totaal_per_lid_en_beide_delen_kloppen():
    wedstrijden, leden = delen(P.totaal(DAGEN_T, "BV Test"))
    namen = re.findall(r"<h3>(.*?)</h3>", leden)
    assert namen == sorted(namen) == ["Anna Bos", "Bo Els", "Cor Dijk", "Jan Jacobs", "Jan Jansen"]
    anna = leden.split("<h3>Anna Bos</h3>")[1].split("</div>")[0]
    assert anna.index("za 9 jan</td><td>15:00") < anna.index("za 9 jan</td><td>17:00") < anna.index("za 6 feb")
    ingevuld = sum(bool(p["naam"]) for _, g in DAGEN_T for p in g["plekken"].values())
    in_wedstrijden = sum(len([n for n in c.split(", ") if "Gezocht" not in n])
                         for c in re.findall(r"<td>(.*?)</td>", wedstrijden))
    assert ingevuld == in_wedstrijden == leden.count("<tr>") == 11
    for naam in namen:
        assert sum(c.split(", ").count(naam) for c in re.findall(r"<td>(.*?)</td>", wedstrijden)) == \
            leden.split(f"<h3>{naam}</h3>")[1].split("</div>")[0].count("<tr>")


def test_totaal_verkorte_namen_en_geen_punten():
    html = P.totaal(DAGEN_T, "BV Test", kort=True)
    namen = re.findall(r"<h3>(.*?)</h3>", delen(html)[1])
    assert "Jan Jac." in namen and "Jan Jan." in namen and len(set(namen)) == len(namen)
    assert "Jacobs" not in html and "Jansen" not in html
    zichtbaar = re.sub(r"<style>.*?</style>|<[^>]+>", " ", html, flags=re.S)
    assert not re.search(r"\bpt\b|punten|beginstand|afwijk|mag niet|vrijgesteld|\b150\b", zichtbaar, re.I)


def test_totaal_escapet_namen():
    g = dag(1, "15:00", "Veld 1", ["<script>x", None, None, None])
    html = P.totaal([("2027-01-09", g)], "BV & Co")
    assert "<script>x" not in html and "BV &amp; Co" in html


def test_totaal_route(app):
    d, c = app
    r = c.get("/publicatie/totaal?dagen=2027-01-09")
    assert r.status_code == 400 and "definitieve" in r.json["fout"]
    assert c.get("/publicatie/totaal?dagen=").status_code == 400
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    html = c.get("/publicatie/totaal?dagen=2027-01-09").get_data(as_text=True)
    assert "Taken per wedstrijd" in html and "Taken per lid" in html and html.count("<h3>X") == 0


def test_korte_datum():
    assert P._korte_datum("2027-03-13") == "za 13 mrt"
