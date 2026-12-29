import copy
import tomllib
import urllib.error
from pathlib import Path

import pytest

from taken import config as C, foys, leden as L
from taken.dienst import Gebruikersfout
from taken.teams import sleutel
from tests.hulp import CONFIG, Bron, dienst, excel, lid, wed

RUW = tomllib.loads((Path(__file__).parent.parent / "config.toml").read_text(encoding="utf-8"))
V = CONFIG["vereniging"]


@pytest.mark.parametrize("breek, tekst", [
    (lambda c: c.pop("punten"), "punten.fluiten.geen_thuiswedstrijd"),
    (lambda c: c["punten"]["tafelen"].update(geen_thuiswedstrijd=0.5), "punten.tafelen.geen_thuiswedstrijd"),
    (lambda c: c["punten"]["fluiten"].update(ouder_team=3.5), "punten.fluiten.ouder_team"),
    (lambda c: c["tijden"].update(reistijd_minuten=-1), "reistijd"),
    (lambda c: c["teams"]["M18-1"].pop("fluiten"), "fluiten"),
    (lambda c: c["teams"]["M18-1"].update(voorkeur="soms"), "voorkeur"),
    (lambda c: c["teams"]["M18-1"].update(fluiten=["M99-9"]), "onbekend team"),
])
def test_ongeldige_config(breek, tekst):
    c = copy.deepcopy(RUW)
    breek(c)
    with pytest.raises(C.ConfigFout, match=tekst):
        C.verwerk(c)


def test_teamnamen():
    assert sleutel("M16-1*") == sleutel("MU16-1") == "16-1"
    assert sleutel("X12-1") == sleutel("XU12-1") == "12-1"
    assert sleutel("MSE-1") == "SE-1"
    assert sleutel("Rolstoel") == "ROLSTOEL"
    assert sleutel("Heren 1", {"Heren 1": "MSE-1"}) == "SE-1"


# ---------- wedstrijden ----------
def test_alle_delen_en_geen_ledengegevens():
    bron = Bron([wed(i, "M18-1") for i in range(1, 8)], deel=3)
    uit = foys.haal_wedstrijden(V, "2027-01-01", "2027-12-31", http=bron)
    assert len(uit) == 7 and len(bron.verzoeken) == 3
    url, headers = bron.verzoeken[0]
    assert headers["X-FederationID"] == V["bond_id"]
    from urllib.parse import parse_qs, urlparse
    assert set(parse_qs(urlparse(url).query)) == {
        "organisationId", "startDate", "endDate", "skipCount", "maxResultCount", "sorting"}


def test_uit_en_thuis_en_voorbeeldantwoord():
    uit = foys.haal_wedstrijden(V, "2027-01-01", "2027-12-31",
                                http=Bron([wed(1, "MSE-1", thuis=False), wed(2, "X12-1")]))
    assert [(w["team"], w["thuis"]) for w in uit] == [("MSE-1", False), ("X12-1", True)]


@pytest.mark.parametrize("antwoord", [{}, {"totalCount": 1, "items": [{"id": 1}]}, {"totalCount": 5, "items": []}])
def test_onbegrijpelijk_antwoord(antwoord):
    with pytest.raises(foys.BronFout):
        foys.haal_wedstrijden(V, "2027-01-01", "2027-02-01", http=lambda u, h: antwoord)


def test_storing_en_leeg_antwoord_behouden_oude(tmp_path):
    d, bron = dienst(tmp_path, [["A", "MSE-1", "", "Ja"]], [wed(1, "X12-1")])
    bron.fout = urllib.error.URLError("weg")
    with pytest.raises(Gebruikersfout, match="behouden"):
        d.haal_wedstrijden("2027-01-01", "2027-12-31")
    bron.fout, bron.wedstrijden = None, []
    with pytest.raises(Gebruikersfout, match="eerder wel"):
        d.haal_wedstrijden("2027-01-01", "2027-12-31")
    assert len(d.staat()["wedstrijden"]) == 1


def test_ongeldige_periode(tmp_path):
    d, bron = dienst(tmp_path, [["A", "MSE-1", "", "Ja"]], [])
    n = len(bron.verzoeken)
    with pytest.raises(Gebruikersfout, match="einddatum"):
        d.haal_wedstrijden("2027-02-01", "2027-01-01")
    assert len(bron.verzoeken) == n


def test_afgelast_en_tijd_onbekend(tmp_path):
    rijen = [[f"Lid {n}", "MSE-1", "", "Ja"] for n in "abcdefgh"]
    d, _ = dienst(tmp_path, rijen, [wed(1, "X12-1", status="Cancelled"), wed(2, "X14-1", tijd="00:00")])
    d.maak_voorstel()
    plekken = d.staat()["plekken"]
    assert {p["wedstrijd"] for p in plekken} == {"2"}
    assert all(p["lid"] is None and "tijd" in p["open_reden"] for p in plekken)


def test_wijzigingen_na_opnieuw_ophalen(tmp_path):
    rijen = [[f"Lid {n}", "MSE-1", "", "Ja"] for n in "abcdefghij"]
    d, bron = dienst(tmp_path, rijen, [wed(1, "X12-1"), wed(2, "X14-1", datum="2027-01-16"),
                                       wed(3, "M16-1*", datum="2027-01-23")])
    d.maak_voorstel()
    bron.wedstrijden = [wed(1, "X12-1", tijd="17:00"), wed(2, "X14-1", datum="2027-01-16", status="Cancelled")]
    d.haal_wedstrijden("2027-01-01", "2027-12-31")
    teksten = " | ".join(m["tekst"] for m in d.staat()["meldingen"])
    assert "Verplaatst" in teksten and "15:00 → 2027-01-09 17:00" in teksten
    assert "Afgelast" in teksten and "Verdwenen" in teksten


# ---------- ledenlijst ----------
def test_inlezen():
    data = excel([["Jan  Jansen", "MU16-1", "", "Ja", None], ["Piet Puk", "MSE-1", "MU22-1", "nee", 3]],
                 kop=["Naam", "Team", "Bankspeler", "Taken", "Eerdere beurten"])
    a, b = L.lees(data)
    assert (a["naam"], a["team"], a["taken"], a["eerdere"]) == ("Jan Jansen", "16-1", True, 0)
    assert (b["bank"], b["taken"], b["eerdere"]) == ("22-1", False, 3)
    assert L.lees(excel([["A", "MSE-1", "", "Ja"]]))[0]["eerdere"] == 0


def test_ontbrekende_kolom():
    with pytest.raises(L.LedenFout, match="Bankspeler"):
        L.lees(excel([], kop=["Naam", "Team", "Taken"]))
    with pytest.raises(L.LedenFout):
        L.lees(b"geen excel")


def controle(leden, **kw):
    return L.controleer(leden, CONFIG["volgorde"], **kw)


def teksten(uit, ernst):
    return [b["uitleg"] for b in uit if b["ernst"] == ernst]


SCHOON = [lid("Anna Bos", "MSE-1", regel=2), lid("Cor Dijk", "MSE-1", regel=3)]


def test_geen_bevindingen():
    assert controle(SCHOON) == []


def test_fouten():
    fout = SCHOON + [
        lid("Jan Smit", "XU14-1", regel=4), lid("jan  smit", "MU16-1", regel=5),
        lid("", "MSE-1", regel=6), lid("Zonder Team", "", regel=7),
        lid("Leeg Taken", "MSE-1", taken=None, regel=8),
        {**lid("Min Een", "MSE-1", regel=9), "eerdere_geldig": False},
    ]
    uit = controle(fout)
    f = " | ".join(teksten(uit, "fout"))
    for stuk in ("regel 4 (XU14-1), regel 5 (MU16-1)", "Naam ontbreekt", "Team ontbreekt", "Ja of Nee", "0 of hoger"):
        assert stuk in f
    assert [b["ernst"] for b in uit] == sorted((b["ernst"] for b in uit), key=lambda e: e != "fout")


def test_waarschuwingen():
    extra = [lid("Eigen Bank", "MSE-1", bank="MSE-1", regel=4),
             lid("Jonge Bank", "MSE-1", bank="MU18-1", regel=5),
             lid("Weg Bank", "MSE-1", bank="MU22-1", regel=6),
             lid("Jan Jansen", "MU18-1", regel=7), lid("Jan Janssen", "MU18-1", regel=8)]
    w = " | ".join(teksten(controle(SCHOON + extra), "waarschuwing"))
    for stuk in ("eigen team", "jonger team", "niet in de ledenlijst", "gelijkende namen"):
        assert stuk in w
    assert teksten(controle(SCHOON + extra), "fout") == []


def test_waarschuwingen_teams_en_aanpassingen():
    leden = SCHOON + [lid("Solo", "MU16-1", regel=4), lid("Vrij", "MU16-1", taken=False, regel=5)]
    w = " | ".join(teksten(controle(
        leden, programma_teams={"SE-1": "MSE-1", "14-9": "X14-9"},
        aanpassingen={"oud lid": {"naam": "Oud Lid", "waarden": {"tafelen": False}}},
        eerder_ingedeeld={"anna boss": "Anna Boss"}), "waarschuwing"))
    for stuk in ("MU16-1 heeft maar 1", "MU16-1 heeft geen wedstrijden", "'X14-9'",
                 "tafelen=False", "Anna Boss"):
        assert stuk in w


def test_fouten_blokkeren_voorstel(tmp_path):
    d, _ = dienst(tmp_path, [["A", "MSE-1", "", "Ja"], ["a", "MSE-1", "", "Ja"]], [wed(1, "X12-1")])
    with pytest.raises(Gebruikersfout, match="regel 2"):
        d.maak_voorstel()
    d.lees_leden(excel([["A", "MSE-1", "", "Ja"]]))  # alleen waarschuwingen
    d.maak_voorstel()
