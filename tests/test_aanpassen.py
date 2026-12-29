"""Wedstrijden verplaatsen en de zwaarte van taken instellen."""
import copy
import random

import pytest

from taken import regels as R
from taken import solver as S
from taken.dienst import Dienst, Gebruikersfout
from taken.opslag import Opslag
from taken.web import maak_app
from tests.hulp import CONFIG, dienst, lid, wed
from tests.test_regels import regels, score

RIJEN = [[f"Senior {n}", "MSE-1", "", "Ja"] for n in "abcd"] + [[f"Jeugd {n}", "X14-1", "", "Ja"] for n in "abcd"]
WEDS = [wed(1, "X12-1"), wed(2, "X12-1", datum="2027-02-06"),
        wed(3, "MSE-1", "19:00", thuis=False), wed(4, "X14-1", "00:00", thuis=False, datum="2027-02-06")]


def maak(tmp_path, weds=WEDS):
    d, bron = dienst(tmp_path, RIJEN, weds, start="2027-01-01", eind="2027-03-31")
    return d, bron


def w(d, wid):
    return next(x for x in d.staat()["wedstrijden"] if x["id"] == wid)


def plek(d, pid):
    return next(p for p in d.staat()["plekken"] if p["id"] == pid)


def haal(d):
    d.haal_wedstrijden("2027-01-01", "2027-03-31")


# ---------- wedstrijden ----------
def test_verplaatsen_geldt_bij_indelen_en_overleeft_herstart(tmp_path):
    d, bron = maak(tmp_path)
    d.zet_wedstrijd("1", "2027-01-09", "18:00")
    d = Dienst(CONFIG, Opslag(tmp_path / "t.db"), http=bron)
    assert w(d, "1")["tijd"] == "18:00" and w(d, "1")["aangepast"] == {"datum": "2027-01-09", "tijd": "15:00"}
    assert d.staat()["plekken"][0]["tijd"] == "18:00"
    d.maak_voorstel()
    # MSE-1 speelt om 19:00 uit: rond 18:00 zijn zij nu bezet, dus niemand kan fluiten
    assert plek(d, "1:F1")["lid"] is None
    d.zet_wedstrijd("3", "2027-02-20", "19:00")  # uitwedstrijd naar een andere dag
    d.maak_voorstel()
    assert plek(d, "1:F1")["lid"].startswith("senior")


def test_onbekende_tijd_invullen(tmp_path):
    d, _ = maak(tmp_path)
    d.maak_voorstel()
    assert not [p for p in d.staat()["plekken"] if p["wedstrijd"] == "2" and str(p["lid"]).startswith("jeugd")]
    d.zet_wedstrijd("4", "2027-02-06", "09:00")
    assert any(not r["redenen"] for r in d.keuzelijst("2:T1") if r["sleutel"].startswith("jeugd"))


def test_publicatie_toont_nieuwe_tijd(tmp_path):
    d, _ = maak(tmp_path)
    d.zet_wedstrijd("1", "2027-01-16", "11:30")
    d.maak_voorstel()
    d.maak_definitief(["2027-01-16"], bevestigd=True)
    web = maak_app(d).test_client()
    for pad in ("/publicatie/2027-01-16.svg", "/publicatie/totaal?dagen=2027-01-16"):
        assert "11:30" in web.get(pad).get_data(as_text=True)


@pytest.mark.parametrize("wid,datum,tijd,melding", [
    ("1", "2027-13-01", "15:00", "datum"), ("1", "20270109", "15:00", "datum"), ("1", None, "15:00", "datum"),
    ("1", "2027-01-09", "24:00", "tijd"), ("1", "2027-01-09", "9:00", "tijd"), ("1", "2027-01-09", "", "tijd"),
    ("1", "2027-04-01", "15:00", "ruimere periode"), ("1", "2026-12-31", "15:00", "ruimere periode"),
    ("99", "2027-01-09", "15:00", "Onbekende"), ("5", "2027-01-09", "15:00", "al gespeeld"),
])
def test_weigeringen(tmp_path, wid, datum, tijd, melding):
    d, _ = maak(tmp_path, WEDS + [wed(5, "X12-1", datum="2027-01-02", status="Final")])
    with pytest.raises(Gebruikersfout, match=melding):
        d.zet_wedstrijd(wid, datum, tijd)
    assert not d._verplaatsingen()


def test_definitieve_dag_eerst_heropenen(tmp_path):
    d, _ = maak(tmp_path)
    d.zet_wedstrijd("1", "2027-01-09", "14:00")
    d.maak_voorstel()
    d.maak_definitief(["2027-02-06"], bevestigd=True)
    for actie in (lambda: d.zet_wedstrijd("2", "2027-02-13", "15:00"),
                  lambda: d.zet_wedstrijd("1", "2027-02-06", "15:00")):
        with pytest.raises(Gebruikersfout, match="2027-02-06 is definitief"):
            actie()
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    with pytest.raises(Gebruikersfout, match="definitief"):
        d.herstel_wedstrijd("1")
    d.heropen("2027-01-09")
    d.herstel_wedstrijd("1")
    assert w(d, "1")["tijd"] == "15:00"


def test_opnieuw_ophalen(tmp_path):
    d, bron = maak(tmp_path)
    d.maak_voorstel()
    d.zet_wedstrijd("1", "2027-01-09", "17:00")
    haal(d)  # bron ongewijzigd
    assert w(d, "1")["tijd"] == "17:00" and d.wedstrijd_meldingen() == [] and d.staat()["meldingen"] == []

    bron.wedstrijden = [wed(1, "X12-1", "13:00"), *WEDS[1:]]  # bron naar iets anders
    haal(d)
    melding = d.wedstrijd_meldingen()
    assert w(d, "1")["tijd"] == "17:00" and "13:00" in melding[0]["tekst"] and "17:00" in melding[0]["tekst"]
    assert d.staat()["meldingen"] == []  # voor de app is er niets verplaatst

    bron.wedstrijden = [wed(1, "X12-1", "17:00"), *WEDS[1:]]  # bron haalt ons in
    haal(d)
    assert "aangepast" not in w(d, "1") and not d._verplaatsingen() and d.staat()["meldingen"] == []


def test_afgelast_andere_periode_en_verdwenen(tmp_path):
    d, bron = maak(tmp_path)
    d.maak_voorstel()
    d.zet_wedstrijd("1", "2027-03-20", "15:00")
    d.haal_wedstrijden("2027-01-01", "2027-02-28")  # nieuwe datum valt erbuiten
    assert "1" not in {x["id"] for x in d.staat()["wedstrijden"]}
    assert "buiten de opgehaalde periode" in d.wedstrijd_meldingen()[0]["tekst"]
    haal(d)
    assert w(d, "1")["datum"] == "2027-03-20"
    bron.wedstrijden = [wed(1, "X12-1", status="Cancelled"), *WEDS[1:]]
    haal(d)
    assert not [p for p in d.staat()["plekken"] if p["wedstrijd"] == "1"]
    assert d.staat()["meldingen"][0]["tekst"].startswith("Afgelast")
    bron.wedstrijden = WEDS[1:]
    haal(d)
    assert d.wedstrijd_meldingen() == [] and "1" in d._verplaatsingen()  # bewaard voor als zij terugkomt
    bron.wedstrijden = WEDS
    haal(d)
    assert w(d, "1")["datum"] == "2027-03-20"


def test_toewijzingen_blijven_en_voorstel_is_verouderd(tmp_path):
    d, _ = maak(tmp_path)
    d.maak_voorstel()
    voor = {p["id"]: p["lid"] for p in d.staat()["plekken"]}
    assert not d.staat()["voorstel"]["verouderd"]
    d.zet_wedstrijd("1", "2027-01-09", "18:00")
    s = d.staat()
    assert {p["id"]: p["lid"] for p in s["plekken"]} == voor
    assert s["voorstel"]["verouderd_door"] == ["wedstrijdtijden"]
    assert any("MSE-1 speelt uit" in r for r in plek(d, "1:F1")["afwijkingen"])
    d.herstel_wedstrijd("1")
    assert not d.staat()["voorstel"]["verouderd"] and not plek(d, "1:F1")["afwijkingen"]


# ---------- zwaarte ----------
def punten(zwaarte, l, doel, extra=(), soort="F"):
    weds = [doel, *extra]
    config = copy.deepcopy(CONFIG)
    for s, v, x in zwaarte:
        config["punten"][s][v] = x
    p = next(p for p in R.plekken([doel]) if p["soort"] == soort)
    return R.punten(l, p, R.Programma(weds, config))


def test_puntentelling_met_toeslagen():
    a, doel = lid("A", "MU22-1"), wed(1, "X12-1", "15:00")
    half = [("F", "niet_aansluitend", 50)]
    laat = wed(2, "M22-1", "19:00")  # 2 uur na de taak: niet aansluitend
    assert sum(punten(half, a, doel, [laat]).values()) == 150
    assert sum(punten(half, a, doel, [laat], soort="T").values()) == 100  # alleen fluiten
    grens = wed(2, "M22-1", "18:00")  # precies 60 minuten ertussen: aansluitend
    assert sum(punten(half, a, doel, [grens]).values()) == 100
    assert sum(punten(half, a, doel, [wed(2, "M22-1", "18:01")]).values()) == 150
    assert punten(half, a, doel) == {"basis": 100, "speciaal komen": 50}  # geen dubbele toeslag
    kind = lid("K", "X12-1")
    assert punten([("T", "niet_aansluitend", 100)], kind, doel, soort="T") == {"basis": 100}  # eigen wedstrijd
    assert punten([("F", "geen_thuiswedstrijd", 100), ("F", "ouder_team", 0)], a, wed(1, "MSE-1")) == {
        "basis": 100, "speciaal komen": 100}
    # samen nooit meer dan 3
    zwaar = [("F", "geen_thuiswedstrijd", 200), ("F", "ouder_team", 200)]
    assert punten(zwaar, a, wed(1, "MSE-1")) == {"basis": 100, "speciaal komen": 200, "ouder team": 200,
                                                "maximum 3": -200}


def test_zwaarte_instellen(tmp_path):
    d, bron = maak(tmp_path)
    d.maak_voorstel()
    s = d.staat()
    assert s["zwaarte"]["F"] == {"geen_thuiswedstrijd": 1.5, "niet_aansluitend": 1, "ouder_team": 1.5}
    assert s["zwaarte"]["T"] == {"geen_thuiswedstrijd": 1.5, "niet_aansluitend": 1}
    assert not s["zwaarte_aangepast"]
    voor = {p["id"]: p["lid"] for p in s["plekken"]}
    d.zet_zwaarte("F", "geen_thuiswedstrijd", 2)
    d = Dienst(CONFIG, Opslag(tmp_path / "t.db"), http=bron)
    s = d.staat()
    assert s["voorstel"]["verouderd_door"] == ["zwaarte"] and s["zwaarte_aangepast"]
    assert {p["id"]: p["lid"] for p in s["plekken"]} == voor
    assert plek(d, "1:F1")["punten"] == 200 and plek(d, "1:T1")["punten"] == 150
    d.herstel_zwaarte()
    assert not d.staat()["voorstel"]["verouderd"] and plek(d, "1:F1")["punten"] == 150


def test_onbruikbare_opgeslagen_zwaarte_telt_niet(tmp_path):
    d, _ = maak(tmp_path)
    d.opslag.schrijf(zwaarte={"F": {"basis": 4, "geen_thuiswedstrijd": 1.25}, "X": {"a": 1}})
    assert not d.staat()["zwaarte_aangepast"]


def test_definitieve_punten_blijven(tmp_path):
    d, _ = maak(tmp_path)
    d.maak_voorstel()
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    d.zet_zwaarte("F", "geen_thuiswedstrijd", 3)
    p = plek(d, "1:F1")
    assert p["punten"] == 150 and p["opbouw"] == {"vastgelegd": 150}
    assert plek(d, "2:F1")["punten"] > 150


@pytest.mark.parametrize("waarde", [0, 0.5, 1.25, 3.5, 4, None, "2", True, float("nan")])
def test_ongeldige_zwaarte(tmp_path, waarde):
    d, _ = maak(tmp_path)
    with pytest.raises(Gebruikersfout, match="Kies een zwaarte"):
        d.zet_zwaarte("F", "ouder_team", waarde)
    for soort, veld in (("T", "ouder_team"), ("F", "basis")):
        with pytest.raises(Gebruikersfout, match="Onbekende"):
            d.zet_zwaarte(soort, veld, 2)
    assert not d.staat()["zwaarte_aangepast"]


@pytest.mark.parametrize("zaad", range(6))
def test_solver_met_andere_zwaarten(zaad):
    toeval = random.Random(100 + zaad)
    config = copy.deepcopy(CONFIG)
    for soort, velden in config["punten"].items():
        for veld in velden:
            velden[veld] = toeval.choice([0, 50, 100, 150, 200])
    teams = ["X12-1", "M18-1", "M22-1", "MSE-1"]
    leden = [lid(f"L{i}", toeval.choice(teams)) for i in range(5)]
    weds = [wed(1, "X12-1", "13:00"), wed(2, toeval.choice(teams[1:]), "19:00")]
    prog = R.Programma(weds, config, config["punten"])
    plekken = R.plekken(weds)[:5]
    lr = {l["sleutel"]: regels(l) for l in leden}
    volgorde = S.standaard_prioriteiten()
    volgorde.sort(key=lambda p: p["id"] != "eerlijk")  # eerlijk bovenaan, daar tellen de zwaarten
    uit, optimaal = S.bereken(leden, lr, plekken, prog, volgorde)

    def alle(i, gekozen):
        if i == len(plekken):
            yield dict(gekozen)
            return
        p = plekken[i]
        for k in [None] + [l["sleutel"] for l in leden]:
            if k:
                l = next(l for l in leden if l["sleutel"] == k)
                if R.overtredingen(l, lr[k], p, prog) or any(
                        x == k and R.botst(p, q, prog) for q in plekken for pid, x in gekozen.items() if q["id"] == pid):
                    continue
            gekozen[p["id"]] = k
            yield from alle(i + 1, gekozen)
            del gekozen[p["id"]]

    beste = min(score(u, leden, plekken, prog, lr, volgorde, {}) for u in alle(0, {}))
    assert optimaal and score(uit, leden, plekken, prog, lr, volgorde, {}) == beste
