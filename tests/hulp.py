"""Verzonnen testgegevens; nooit echte namen."""
import io
from pathlib import Path

from openpyxl import Workbook

from taken import config as C
from taken.dienst import Dienst
from taken.opslag import Opslag

CONFIG = C.laad(Path(__file__).parent.parent / "config.toml")
KOP = ["Naam", "Team", "Bankspeler", "Taken"]


def excel(rijen, kop=KOP):
    boek = Workbook()
    blad = boek.active
    blad.title = "Leden"
    blad.append(kop)
    for r in rijen:
        blad.append(r)
    uit = io.BytesIO()
    boek.save(uit)
    return uit.getvalue()


def lid(naam, team, bank="", taken=True, eerdere=0.0, regel=2):
    from taken.leden import naamsleutel
    from taken.teams import sleutel
    return {"regel": regel, "naam": naam, "sleutel": naamsleutel(naam), "team_naam": team,
            "team": sleutel(team), "bank_naam": bank, "bank": sleutel(bank),
            "taken": taken, "eerdere": eerdere, "eerdere_geldig": True}


def wed(id, team, tijd="15:00", datum="2027-01-09", thuis=True, status="Planned", veld="Veld 1"):
    return {"id": str(id), "datum": datum, "tijd": tijd, "thuis": thuis, "team": team,
            "tegenstander": "Elders " + team, "locatie": "Sporthal", "veld": veld, "status": status}


def api_item(w, organisatie=CONFIG["vereniging"]["organisatie_id"]):
    ons, zij = {"id": organisatie, "name": "BV Lisse"}, {"id": "x", "name": "Elders"}
    thuis = w["thuis"]
    return {"id": int(w["id"]), "date": w["datum"] + "T00:00:00Z", "startTime": w["tijd"] + ":00",
            "status": w["status"], "fieldName": w["veld"], "accommodationName": w["locatie"],
            "homeOrganisation": ons if thuis else zij, "awayOrganisation": zij if thuis else ons,
            "homeTeamName": w["team"] if thuis else "Z1", "awayTeamName": "Z1" if thuis else w["team"]}


class Bron:
    """Nagebootste API die in delen van `deel` levert en verzoeken onthoudt."""

    def __init__(self, wedstrijden, deel=100):
        self.wedstrijden, self.deel, self.verzoeken, self.fout = wedstrijden, deel, [], None

    def __call__(self, url, headers):
        from urllib.parse import parse_qs, urlparse
        self.verzoeken.append((url, headers))
        if self.fout:
            raise self.fout
        skip = int(parse_qs(urlparse(url).query)["skipCount"][0])
        return {"totalCount": len(self.wedstrijden),
                "items": [api_item(w) for w in self.wedstrijden[skip:skip + self.deel]]}


def dienst(tmp_path, rijen, wedstrijden, kop=KOP, start="2027-01-01", eind="2027-12-31"):
    bron = Bron(wedstrijden)
    d = Dienst(CONFIG, Opslag(tmp_path / "t.db"), http=bron)
    d.lees_leden(excel(rijen, kop))
    d.haal_wedstrijden(start, eind)
    return d, bron
