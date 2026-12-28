import itertools
import random

import pytest

from taken import regels as R, solver as S
from tests.hulp import CONFIG, lid, wed

TEAMS = R.teamregels(CONFIG)


def regels(l, eigen=None):
    return R.geldende_regels(l, TEAMS, eigen)[0]


def mag(l, wedstrijden, soort="F", i=0, eigen=None):
    prog = R.Programma(wedstrijden, CONFIG)
    w = wedstrijden[i]
    plek = next(p for p in R.plekken([w]) if p["soort"] == soort)
    return R.overtredingen(l, regels(l, eigen), plek, prog)


# ---------- drie lagen ----------
def test_standaard_en_herkomst():
    r, h = R.geldende_regels(lid("A", "MU18-1"), TEAMS)
    assert r["fluiten"] == ["12-1", "14-1", "16-1"] and set(h.values()) == {"team"}
    assert set(TEAMS["22-1"]["fluiten"]) == {"12-1", "14-1", "16-1", "18-1", "SE-1"}
    assert [t for t, v in TEAMS.items() if v["eigen_tafelen"]] == ["12-1"]


def test_excel_en_eigen_voorrang():
    l = lid("A", "MU16-1", bank="MU18-1", taken=False)
    r, h = R.geldende_regels(l, TEAMS)
    assert not r["doet_taken"] and r["bezet"] == ["16-1", "18-1"] and r["fluiten"] == []
    assert h["doet_taken"] == h["bezet"] == "excel"
    eigen = {"a": {"naam": "A", "waarden": {"doet_taken": True, "fluiten": ["12-1"]}}}
    r, h = R.geldende_regels(l, TEAMS, eigen)
    assert r["doet_taken"] and h["doet_taken"] == "eigen" and r["fluiten"] == ["12-1"]


def test_teamwijziging_werkt_door_behalve_eigen():
    teams = R.teamregels(CONFIG, {"16-1": {"fluiten": ["12-1"]}})
    eigen = {"b": {"naam": "B", "waarden": {"fluiten": []}}}
    assert R.geldende_regels(lid("A", "MU16-1"), teams, eigen)[0]["fluiten"] == ["12-1"]
    assert R.geldende_regels(lid("B", "MU16-1"), teams, eigen)[0]["fluiten"] == []


# ---------- elke regel ----------
def test_alleen_toegestane_taken():
    assert "mag niet fluiten bij X12-1" in mag(lid("A", "X14-1"), [wed(1, "X12-1")])
    assert mag(lid("A", "X14-1"), [wed(1, "X12-1")], "T") == []
    assert "doet geen taken" in mag(lid("A", "MSE-1", taken=False), [wed(1, "X12-1")])


def test_oudere_teams():
    for team in ("M22-1", "MSE-1"):
        assert mag(lid("A", "MU18-1"), [wed(1, team)])
    assert mag(lid("A", "MU22-1"), [wed(1, "MSE-1")]) == []
    eigen = {"a": {"naam": "A", "waarden": {"fluiten": ["12-1"]}}}
    assert mag(lid("A", "MU16-1"), [wed(1, "X12-1")], eigen=eigen) == []
    assert mag(lid("B", "MU16-1"), [wed(1, "X12-1")], eigen=eigen)


def test_bezet():
    w = [wed(1, "X12-1", "19:00"), wed(2, "MSE-1", "19:00", veld="Veld 2")]
    assert any("bezet" in r for r in mag(lid("A", "MSE-1"), w))
    aansluitend = [wed(1, "X12-1", "17:00"), wed(2, "MSE-1", "15:00")]
    assert mag(lid("A", "MSE-1"), aansluitend) == []
    bank = lid("A", "MU22-1", bank="MSE-1")
    assert mag(bank, w)


def test_reistijd():
    w = [wed(1, "M22-1", "17:00"), wed(2, "MSE-1", "18:30", thuis=False)]
    assert any("speelt uit" in r for r in mag(lid("A", "MSE-1"), w))
    w[1]["tijd"] = "20:30"
    assert mag(lid("A", "MSE-1"), w) == []
    w[1]["tijd"] = "00:00"
    assert mag(lid("A", "MSE-1"), w)


def test_eigen_wedstrijd():
    assert mag(lid("A", "X12-1"), [wed(1, "X12-1")], "T") == []
    assert "speelt zelf" in mag(lid("A", "X14-1"), [wed(1, "X14-1")], "T")
    assert mag(lid("A", "X12-1"), [wed(1, "X12-1")], "F")


def test_punten():
    speel = wed(2, "M22-1", "19:00")
    doel = wed(1, "MSE-1", "15:00")

    def totaal(l, wedstrijden, soort):
        plek = next(p for p in R.plekken([wedstrijden[0]]) if p["soort"] == soort)
        return sum(R.punten(l, plek, R.Programma(wedstrijden, CONFIG)).values())

    a = lid("A", "MU22-1")
    assert totaal(a, [wed(1, "X12-1"), speel], "T") == 100
    assert totaal(a, [wed(1, "X12-1")], "T") == 150
    assert totaal(a, [doel, speel], "F") == 150
    assert totaal(a, [doel], "F") == 200


# ---------- solver ----------
def reken(leden, wedstrijden, volgorde=None, **kw):
    prog = R.Programma(wedstrijden, CONFIG)
    plekken = R.plekken(wedstrijden)
    lr = {l["sleutel"]: regels(l) for l in leden}
    pr = volgorde or S.standaard_prioriteiten()
    uit, optimaal = S.bereken(leden, lr, plekken, prog, pr, **kw)
    return uit, optimaal, plekken, prog, lr


def score(uit, leden, plekken, prog, lr, volgorde, begin):
    op = {l["sleutel"]: l for l in leden}
    totaal = {k: begin.get(k, 0) for k in op}
    dagen, goed, fout, open_ = {}, 0, 0, 0
    for p in plekken:
        k = uit.get(p["id"])
        if not k:
            open_ += 1
            continue
        totaal[k] += sum(R.punten(op[k], p, prog).values())
        dagen[k, p["datum"]] = dagen.get((k, p["datum"]), 0) + 1
        goed += R.aansluitend(op[k], p, prog)
        fout += R.wijkt_van_voorkeur(lr[k], p)
    waarde = {"eerlijk": sum(t * t for t in totaal.values()),
              "dag": sum(n - 1 for n in dagen.values()), "aansluitend": -goed, "voorkeur": fout}
    return (open_, *[waarde[p["id"]] for p in volgorde if p["aan"]])


@pytest.mark.parametrize("zaad", range(6))
def test_gelijk_aan_alles_uitproberen(zaad):
    toeval = random.Random(zaad)
    teams = ["X12-1", "M18-1", "M22-1", "MSE-1"]
    leden = [lid(f"L{i}", toeval.choice(teams)) for i in range(5)]
    # alleen tafelplekken van twee wedstrijden: klein genoeg om alles uit te proberen
    weds = [wed(1, toeval.choice(teams), "15:00"), wed(2, toeval.choice(teams), "17:00")]
    volgorde = S.standaard_prioriteiten()
    toeval.shuffle(volgorde)
    begin = {l["sleutel"]: toeval.choice([0, 100, 200]) for l in leden}
    prog = R.Programma(weds, CONFIG)
    plekken = [p for p in R.plekken(weds) if p["soort"] == "T" or p["nr"] == 1]
    lr = {l["sleutel"]: regels(l) for l in leden}
    uit, optimaal = S.bereken(leden, lr, plekken, prog, volgorde, beginstand=begin)
    assert optimaal
    keuzes = [[None] + [l["sleutel"] for l in leden if not R.overtredingen(l, lr[l["sleutel"]], p, prog)]
              for p in plekken]
    beste = None
    for combi in itertools.product(*keuzes):
        if any(a and a == b and R.botst(plekken[i], plekken[j], prog)
               for (i, a), (j, b) in itertools.combinations(enumerate(combi), 2)):
            continue
        s = score({p["id"]: k for p, k in zip(plekken, combi)}, leden, plekken, prog, lr, volgorde, begin)
        beste = s if beste is None or s < beste else beste
    assert score(uit, leden, plekken, prog, lr, volgorde, begin) == beste


JEUGD = [lid(f"J{i}", "X14-1") for i in range(4)] + [lid(f"S{i}", "MSE-1") for i in range(4)]


def test_volle_wedstrijd_en_herhaalbaar():
    a = reken(JEUGD, [wed(1, "X12-1")])[0]
    assert len(set(a.values())) == 4 and None not in a.values()
    assert a == reken(JEUGD, [wed(1, "X12-1")])[0]


def test_lager_totaal_gaat_voor():
    leden = [lid("A", "X14-1"), lid("B", "X14-1"), lid("C", "X14-1")]
    uit = reken(leden, [wed(1, "X12-1")], beginstand={"a": 200, "b": 100, "c": 100})[0]
    assert sorted(v for v in uit.values() if v) == ["b", "c"]


def test_vast_en_gesloten():
    uit = reken(JEUGD, [wed(1, "X12-1")], vast={"1:F1": "j0"})[0]
    assert uit["1:F1"] == "j0"  # handmatige afwijking blijft staan
    assert [k for k in uit.values()].count("j0") == 1
    assert reken(JEUGD, [wed(1, "X12-1")], gesloten={"1:T1"})[0]["1:T1"] is None


def test_uitgezette_prioriteit_telt_niet():
    pr = [{**p, "aan": p["id"] == "voorkeur"} for p in S.standaard_prioriteiten()]
    leden = [lid("A", "MSE-1"), lid("B", "MSE-1")]
    uit = reken(leden, [wed(1, "X12-1")], pr)[0]
    assert uit["1:F1"] and uit["1:F2"]
    pr = [{**p, "aan": False} for p in S.standaard_prioriteiten()]
    assert sum(bool(k) for k in reken(leden, [wed(1, "X12-1")], pr)[0].values()) == 2


def test_reden_open():
    leden = [lid("A", "MSE-1"), lid("B", "MU18-1")]
    w = [wed(1, "M22-1", "17:00"), wed(2, "MSE-1", "18:30", thuis=False)]
    uit, _, plekken, prog, lr = reken(leden, w)
    fluit = [p for p in plekken if p["soort"] == "F"]
    assert all(uit[p["id"]] is None for p in fluit)
    reden = S.reden_open(fluit[0], leden, lr, prog)
    assert "Alleen MSE-1 mag fluiten" in reden and "speelt uit" in reden


def test_standaardvolgorde():
    assert S.standaard_prioriteiten() == [
        {"id": p, "aan": True} for p in ("dag", "aansluitend", "eerlijk", "voorkeur")]
