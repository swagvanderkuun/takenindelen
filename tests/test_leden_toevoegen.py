"""Leden toevoegen en verwijderen in de app."""
import pytest

from taken.dienst import Dienst, Gebruikersfout
from taken.opslag import Opslag
from taken.web import maak_app
from tests.hulp import CONFIG, dienst, excel, wed

RIJEN = [[f"Senior {n}", "MSE-1", "", "Ja"] for n in "abcd"] + [[f"Jeugd {n}", "X14-1", "", "Ja"] for n in "abc"]
WEDS = [wed(1, "X12-1"), wed(2, "X12-1", datum="2027-02-06")]


def lid(d, sleutel):
    return next((l for l in d.staat()["leden"] if l["sleutel"] == sleutel), None)


def test_teamsleutel_voor_de_volgorde(tmp_path):
    d, _ = dienst(tmp_path, [["A", "MU16-1", "", "Ja"], ["B", "XU12-1", "", "Ja"]], WEDS)
    # Excel noemt teams anders dan de instellingen; het scherm sorteert op de sleutel
    assert {l["team"]: l["team_sleutel"] for l in d.staat()["leden"]} == {"MU16-1": "16-1", "XU12-1": "12-1"}


def test_toevoegen_overleeft_herstart_en_inlezen_en_doet_mee(tmp_path):
    d, bron = dienst(tmp_path, RIJEN, WEDS)
    d.voeg_lid_toe("  Nieuw   Lid ", "14-1", eerdere="1,5")
    d = Dienst(CONFIG, Opslag(tmp_path / "t.db"), http=bron)
    d.lees_leden(excel(RIJEN))
    l = lid(d, "nieuw lid")
    assert l["naam"] == "Nieuw Lid" and l["team"] == "X14-1" and l["bron"] == "app"
    assert set(l["herkomst"].values()) == {"team"}
    assert d.staat()["per_team"]["X14-1"] == {"leden": 4, "taken": 4}
    d.maak_voorstel()
    assert any(p["lid"] == "nieuw lid" for p in d.staat()["plekken"])
    assert next(r for r in d.staat()["overzicht"] if r["sleutel"] == "nieuw lid")["beginstand"] == 1.5


def test_bestaand_voorstel_blijft_en_nieuw_lid_is_te_kiezen(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    d.maak_voorstel()
    voor = [p["lid"] for p in d.staat()["plekken"]]
    d.voeg_lid_toe("Nieuw Lid", "14-1")
    assert [p["lid"] for p in d.staat()["plekken"]] == voor
    assert any(r["sleutel"] == "nieuw lid" for r in d.keuzelijst("1:T1"))


def test_uitzondering_bij_toevoegen(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    d.voeg_lid_toe("Nieuw Lid", "14-1", bank="SE-1", taken=False)
    l = lid(d, "nieuw lid")
    assert l["herkomst"]["doet_taken"] == l["herkomst"]["bezet"] == "app"
    assert l["regels"]["bezet"] == ["14-1", "SE-1"] and not l["regels"]["doet_taken"]


@pytest.mark.parametrize("invoer,melding", [
    (("", "14-1"), "naam"), (("   ", "14-1"), "naam"), (("X", "99-9"), "team"),
    (("X", ""), "team"), (("X", "14-1", "14-1"), "eigen team"), (("X", "14-1", "99-9"), "Onbekend"),
    (("X", "14-1", "", True, "-1"), "Eerdere"), (("X", "14-1", "", True, "veel"), "Eerdere"),
    (("X", "14-1", "", True, "nan"), "Eerdere"), (("X", "14-1", "", "Ja"), "Ja of Nee"),
    (("Jeugd a", "SE-1"), "Jeugd a staat al bij X14-1"), (("  JEUGD   A ", "SE-1"), "staat al bij"),
])
def test_weigeringen(tmp_path, invoer, melding):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    with pytest.raises(Gebruikersfout, match=melding):
        d.voeg_lid_toe(*invoer)
    assert len(d.staat()["leden"]) == len(RIJEN)


def test_twee_keer_toevoegen_en_gelijkende_naam(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    d.voeg_lid_toe("Jan Jansen", "14-1")
    with pytest.raises(Gebruikersfout):
        d.voeg_lid_toe("jan jansen", "SE-1")
    d.voeg_lid_toe("Jan Janssen", "14-1")
    b = next(b for b in d.staat()["bevindingen"] if "gelijkende" in b["uitleg"])
    assert b["uitleg"].count("in de app toegevoegd") == 2 and "None" not in b["uitleg"]
    assert b["bron"] == "app" and b["regel"] is None


def test_excel_gaat_voor(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    d.voeg_lid_toe("Nieuw Lid", "14-1", eerdere=3)
    d.wijzig_lid("nieuw lid", "tafelen", False)
    d.lees_leden(excel(RIJEN + [["nieuw  lid", "MSE-1", "", "Ja"]]))
    s = d.staat()
    assert [l for l in s["leden"] if l["sleutel"] == "nieuw lid"] == [lid(d, "nieuw lid")]
    l = lid(d, "nieuw lid")
    assert l["bron"] == "excel" and l["team"] == "MSE-1" and l["herkomst"]["tafelen"] == "eigen"
    assert len(s["leden_info"]) == 1 and not [b for b in s["bevindingen"] if b["ernst"] == "fout"]
    d.lees_leden(excel(RIJEN))  # niet meer in Excel: het toegevoegde lid komt niet terug
    assert lid(d, "nieuw lid") is None and d.staat()["leden_info"] == []


def test_verwijderen(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    d.voeg_lid_toe("Nieuw Lid", "14-1")
    d.wijzig_lid("nieuw lid", "tafelen", True)
    d.maak_voorstel()
    d.zet_plek("1:T1", "nieuw lid")
    d.zet_plek("2:T1", "nieuw lid")
    d.maak_definitief(["2027-01-09"], bevestigd=True)
    vast = next(p for p in d.staat()["plekken"] if p["id"] == "1:T1")
    with pytest.raises(Gebruikersfout):
        d.verwijder_lid("senior a")
    d.verwijder_lid("nieuw lid")
    assert lid(d, "nieuw lid") is None and "nieuw lid" not in d._aanpassingen()
    na = {p["id"]: p for p in d.staat()["plekken"]}
    assert na["1:T1"]["naam"] == "Nieuw Lid" and na["1:T1"]["punten"] == vast["punten"]
    assert na["2:T1"]["naam"] == "Nieuw Lid"
    assert na["2:T1"]["afwijkingen"] == ["staat niet meer in de ledenlijst"]
    d.maak_voorstel()
    assert all(p["lid"] != "nieuw lid" for p in d.staat()["plekken"] if p["datum"] == "2027-02-06")


def test_via_de_webinterface(tmp_path):
    d, _ = dienst(tmp_path, RIJEN, WEDS)
    web = maak_app(d).test_client()
    kop = {"X-Taken": "1"}
    invoer = {"naam": "Zoë Lid", "team": "14-1", "bank": "", "taken": True, "eerdere": ""}
    assert web.post("/api/lid", json=invoer).status_code == 403
    assert web.post("/api/lid", json=invoer, headers=kop).status_code == 200
    antwoord = web.post("/api/lid", json=invoer, headers=kop)
    assert antwoord.status_code == 400 and "staat al bij" in antwoord.json["fout"]
    assert web.post("/api/lid/verwijder", json={"lid": "zoë lid"}, headers=kop).status_code == 200
