import pytest

from taken.dienst import Dienst, Gebruikersfout
from taken.opslag import Opslag
from tests.hulp import CONFIG, dienst, excel, wed

RIJEN = [[f"Senior {n}", "MSE-1", "", "Ja"] for n in "abcd"] + [[f"Jeugd {n}", "X14-1", "", "Ja"] for n in "abcd"]
WEDS = [wed(1, "X12-1"), wed(2, "X12-1", datum="2027-02-06")]


def maak(tmp_path):
    d, bron = dienst(tmp_path, RIJEN, WEDS)
    d.maak_voorstel()
    return d, bron


def plek(d, pid):
    return next(p for p in d.staat()["plekken"] if p["id"] == pid)


def totalen_kloppen(d):
    s = d.staat()
    for r in s["overzicht"]:
        eigen = sum(p["punten"] for p in s["plekken"] if p["lid"] == r["sleutel"])
        assert r["totaal"] == r["beginstand"] + eigen / 100
    return {r["sleutel"]: r["totaal"] for r in s["overzicht"]}


def herstart(tmp_path, bron):
    return Dienst(CONFIG, Opslag(tmp_path / "t.db"), http=bron)


def test_herstart_en_opnieuw_inlezen(tmp_path):
    d, bron = maak(tmp_path)
    d.wijzig_team("14-1", "tafelen", False)
    d.wijzig_lid("jeugd a", "tafelen", True)
    d.zet_prioriteiten(list(reversed(d.prioriteiten())))
    voor = d.staat()
    d = herstart(tmp_path, bron)
    assert d.staat() == voor and voor["voorstel"]["verouderd"]
    d.lees_leden(excel(RIJEN))
    assert next(l for l in d.staat()["leden"] if l["sleutel"] == "jeugd a")["herkomst"]["tafelen"] == "eigen"
    d.wijzig_lid("jeugd a", "tafelen", None)
    l = next(l for l in d.staat()["leden"] if l["sleutel"] == "jeugd a")
    assert l["herkomst"]["tafelen"] == "team" and l["regels"]["tafelen"] is False


def test_regelwijziging_markeert_en_laat_staan(tmp_path):
    d, _ = maak(tmp_path)
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    voor = {p["id"]: p["lid"] for p in d.staat()["plekken"]}
    d.wijzig_team("SE-1", "fluiten", [])
    s = d.staat()
    assert {p["id"]: p["lid"] for p in s["plekken"]} == voor
    assert plek(d, "2:F1")["afwijkingen"] == ["mag niet fluiten bij X12-1"]
    d.maak_voorstel()
    assert all(p["lid"] == voor[p["id"]] for p in d.staat()["plekken"] if p["datum"] == "2027-01-09")
    d.lees_leden(excel(RIJEN[1:]))
    d.wijzig_lid("senior b", "doet_taken", False)
    d.lees_leden(excel(RIJEN[2:]))
    assert any("niet in de lijst" in b["uitleg"] and b["naam"] == "Senior b" for b in d.bevindingen())


def test_bewerken_en_ongedaan(tmp_path):
    d, _ = maak(tmp_path)
    begin = {p["id"]: p["lid"] for p in d.staat()["plekken"]}
    stappen = [lambda: d.zet_plek("1:F1", "jeugd a"), lambda: d.zet_plek("1:F2", None),
               lambda: d.wissel("1:F1", "2:T1"), lambda: d.zet_vast("1:T1", True),
               lambda: d.zet_vast("2:T1", False)]
    for stap in stappen:
        stap()
        totalen_kloppen(d)
    assert plek(d, "2:T1")["lid"] == "jeugd a" and not plek(d, "2:T1")["vast"]
    for _ in stappen:
        d.ongedaan()
        totalen_kloppen(d)
    assert {p["id"]: p["lid"] for p in d.staat()["plekken"]} == begin
    with pytest.raises(Gebruikersfout):
        d.ongedaan()


def test_keuzelijst_en_vast(tmp_path):
    d, _ = maak(tmp_path)
    lijst = d.keuzelijst("1:F1")
    redenen = [bool(r["redenen"]) for r in lijst]
    assert redenen == sorted(redenen)
    assert "mag niet fluiten bij X12-1" in next(r for r in lijst if r["sleutel"] == "jeugd a")["redenen"]
    d.zet_plek("1:F1", "jeugd a")
    assert plek(d, "1:F1")["vast"] and plek(d, "1:F1")["afwijkingen"]
    d.maak_voorstel()
    assert plek(d, "1:F1")["lid"] == "jeugd a"
    v = d.vergelijking()
    assert set(v["nieuw"]) == {"open", "laagste", "hoogste", "aansluitend"}
    voor_vorig = d.opslag.lees("vorig")
    d.kies_voorstel("vorig")
    assert d.opslag.lees("voorstel") == voor_vorig and d.vergelijking() is None


def test_definitief_heropenen_en_doortellen(tmp_path):
    d, bron = maak(tmp_path)
    d.zet_plek("1:F1", None)
    punten = d.maak_definitief(["2027-01-09"])
    assert punten and "Open plek" in punten[0] and d.staat()["definitief"] == []
    assert d.maak_definitief(["2027-01-09"], bevestigd=True) == []
    with pytest.raises(Gebruikersfout, match="definitief"):
        d.zet_plek("1:F2", None)
    eerste = {p["lid"]: 0 for p in d.staat()["plekken"] if p["datum"] == "2027-01-09" and p["lid"]}
    for p in d.staat()["plekken"]:
        if p["datum"] == "2027-01-09" and p["lid"]:
            eerste[p["lid"]] += p["punten"] / 100
    voor = totalen_kloppen(d)
    d.maak_voorstel()  # zelfde periode: niet dubbel tellen
    totalen_kloppen(d)
    # volgende periode: punten van de definitieve dag tellen als beginstand
    bron.wedstrijden = [WEDS[1]]
    d.haal_wedstrijden("2027-02-01", "2027-02-28")
    d.maak_voorstel()
    for r in d.staat()["overzicht"]:
        assert r["beginstand"] == eerste.get(r["sleutel"], 0)
    d.heropen("2027-01-09")
    assert d.staat()["definitief"] == [] and voor
    for r in d.staat()["overzicht"]:
        assert r["beginstand"] == 0


def test_verplaatste_definitieve_wedstrijd_en_verdwenen_lid(tmp_path):
    d, bron = maak(tmp_path)
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    bron.wedstrijden = [wed(1, "X12-1", datum="2027-01-16"), WEDS[1]]
    d.haal_wedstrijden("2027-01-01", "2027-12-31")
    d.zet_plek("1:F1", "senior a")
    assert plek(d, "1:F1")["lid"] == "senior a" and not plek(d, "1:F1")["definitief"]
    d.lees_leden(excel(RIJEN[1:]))
    assert any("niet meer in de ledenlijst" in m for m in d.staat()["leden_meldingen"])
    d.maak_voorstel()
    assert plek(d, "1:F1")["lid"] != "senior a" and not plek(d, "1:F1")["vast"]


def test_alles_in_een_keer_definitief(tmp_path):
    d, _ = maak(tmp_path)
    d.zet_plek("1:F1", None)
    d.zet_plek("2:F1", None)
    dagen = ["2027-01-09", "2027-02-06"]
    punten = d.maak_definitief(dagen)  # zonder bevestiging: niets wijzigt
    assert len(punten) == 2 and d.staat()["definitief"] == []
    assert d.maak_definitief(dagen, bevestigd=True) == [] and d.staat()["definitief"] == dagen


def test_al_definitieve_dagen_blijven_gelijk(tmp_path):
    d, _ = maak(tmp_path)
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    eerste = d.opslag.lees("definitief")["2027-01-09"]
    d.maak_definitief(["2027-01-09", "2027-02-06"], bevestigd=True)
    assert d.opslag.lees("definitief")["2027-01-09"] == eerste
    assert d.staat()["definitief"] == ["2027-01-09", "2027-02-06"]
    tweede = d.opslag.lees("definitief")["2027-02-06"]
    d.heropen("2027-01-09")
    assert d.opslag.lees("definitief") == {"2027-02-06": tweede}
