"""Geldende regels per lid, overtredingen per plek en punten.

Dit is de enige plek waar de indelingsregels staan: solver, keuzelijst en
markeringen gebruiken allemaal deze functies.
"""
from .config import BASIS, MAXIMUM
from .teams import sleutel as teamsleutel

VELDEN = ("doet_taken", "tafelen", "fluiten", "voorkeur", "eigen_tafelen", "bezet")
ONBEKEND_TEAM = {"doet_taken": True, "tafelen": True, "fluiten": [],
                 "voorkeur": "geen", "eigen_tafelen": False}
DAG = 24 * 60


def teamregels(config, eigen_teaminstellingen=None):
    """Teaminstellingen: beginwaarden uit config, overschreven door de app."""
    uit = {k: dict(v) for k, v in config["teams"].items()}
    for team, waarden in (eigen_teaminstellingen or {}).items():
        uit.setdefault(team, dict(ONBEKEND_TEAM)).update(waarden)
    return uit


def geldende_regels(lid, teams, aanpassingen=None):
    """(regels, herkomst): eigen aanpassing gaat voor Excel (of app), die voor team."""
    regels = dict(teams.get(lid["team"], ONBEKEND_TEAM))
    regels["bezet"] = [lid["team"]]
    herkomst = {v: "team" for v in VELDEN}
    bron = lid.get("bron", "excel")  # "app" voor een in de app toegevoegd lid
    if lid["taken"] is False:
        regels["doet_taken"], herkomst["doet_taken"] = False, bron
    if lid["bank"] and lid["bank"] != lid["team"]:
        regels["bezet"], herkomst["bezet"] = [lid["team"], lid["bank"]], bron
    eigen = (aanpassingen or {}).get(lid["sleutel"], {}).get("waarden", {})
    for veld, waarde in eigen.items():
        regels[veld], herkomst[veld] = waarde, "eigen"
    return regels, herkomst


def minuten(tijd):
    u, m = tijd.split(":")
    return int(u) * 60 + int(m)


def tijd_bekend(w):
    return w["tijd"] != "00:00"


def speelinterval(w, config):
    """Wanneer een team bezet is door deze wedstrijd (minuten op die dag)."""
    if not tijd_bekend(w):
        return (0, 3 * DAG)
    t = minuten(w["tijd"])
    reis = 0 if w["thuis"] else config["tijden"]["reistijd"]
    return (t - reis, t + config["tijden"]["duur"] + reis)


def overlapt(a, b):
    return a[0] < b[1] and b[0] < a[1]


class Programma:
    """De wedstrijden, geordend per datum en team."""

    def __init__(self, wedstrijden, config, zwaarte=None):
        self.config = config
        self.zwaarte = zwaarte or config["punten"]
        self.wedstrijden = {w["id"]: w for w in wedstrijden}
        self.per_dag = {}
        for w in wedstrijden:
            if w["status"] != "Cancelled":
                k = teamsleutel(w["team"], config["uitzonderingen"])
                self.per_dag.setdefault(w["datum"], []).append((k, w))

    def team(self, w):
        return teamsleutel(w["team"], self.config["uitzonderingen"])

    def thuis_op(self, datum, team):
        return [w for k, w in self.per_dag.get(datum, []) if k == team and w["thuis"]]


def plekken(wedstrijden):
    """Vier plekken per thuiswedstrijd die niet is afgelast."""
    uit = []
    for w in sorted(wedstrijden, key=lambda w: (w["datum"], w["tijd"], w["veld"], w["id"])):
        if w["thuis"] and w["status"] != "Cancelled":
            for soort in "FT":
                for nr in (1, 2):
                    uit.append({"id": f"{w['id']}:{soort}{nr}", "wedstrijd": w["id"],
                                "soort": soort, "nr": nr, "datum": w["datum"], "tijd": w["tijd"]})
    return uit


def taakinterval(w, config):
    t = minuten(w["tijd"])
    return (t, t + config["tijden"]["duur"])


def overtredingen(lid, regels, plek, programma):
    """Lijst redenen waarom dit lid deze plek niet mag (leeg = mag).

    Botsingen met andere taken staan los, zie botst().
    """
    w = programma.wedstrijden[plek["wedstrijd"]]
    team = programma.team(w)
    naam = w["team"]
    redenen = []
    if not regels["doet_taken"]:
        redenen.append("doet geen taken")
    if plek["soort"] == "T" and not regels["tafelen"]:
        redenen.append("mag niet tafelen")
    if plek["soort"] == "F" and team not in regels["fluiten"]:
        redenen.append(f"mag niet fluiten bij {naam}")
    eigen_tafelen = plek["soort"] == "T" and team == lid["team"] and regels["eigen_tafelen"]
    if team == lid["team"] and not eigen_tafelen:
        redenen.append("speelt zelf")
    if not tijd_bekend(w):
        redenen.append("tijd van de wedstrijd nog niet bekend")
        return redenen
    taak = taakinterval(w, programma.config)
    for k, ander in programma.per_dag.get(w["datum"], []):
        if k not in regels["bezet"] or (eigen_tafelen and ander["id"] == w["id"]):
            continue
        if overlapt(taak, speelinterval(ander, programma.config)):
            waar = "thuis" if ander["thuis"] else "uit"
            wanneer = ander["tijd"] if tijd_bekend(ander) else "tijd onbekend"
            reden = f"bezet: {ander['team']} speelt {waar} ({wanneer})"
            if not (k == team and ander["id"] == w["id"] and "speelt zelf" in redenen):
                redenen.append(reden)
    return redenen


def botst(plek_a, plek_b, programma):
    """Twee plekken die één lid niet allebei kan doen."""
    if plek_a["datum"] != plek_b["datum"]:
        return False
    if plek_a["wedstrijd"] == plek_b["wedstrijd"]:
        return True
    wa = programma.wedstrijden[plek_a["wedstrijd"]]
    wb = programma.wedstrijden[plek_b["wedstrijd"]]
    if not (tijd_bekend(wa) and tijd_bekend(wb)):
        return False
    return overlapt(taakinterval(wa, programma.config), taakinterval(wb, programma.config))


def punten(lid, plek, programma):
    """Opbouw in honderdsten: basis en eventuele toeslagen."""
    w = programma.wedstrijden[plek["wedstrijd"]]
    zwaarte = programma.zwaarte[plek["soort"]]
    opbouw = {"basis": BASIS}
    if not programma.thuis_op(w["datum"], lid["team"]):
        if zwaarte["geen_thuiswedstrijd"]:
            opbouw["speciaal komen"] = zwaarte["geen_thuiswedstrijd"]
    elif zwaarte["niet_aansluitend"] and not aansluitend(lid, plek, programma):
        opbouw["niet aansluitend"] = zwaarte["niet_aansluitend"]
    volgorde, team = programma.config["volgorde"], programma.team(w)
    if (plek["soort"] == "F" and zwaarte["ouder_team"] and team in volgorde and lid["team"] in volgorde
            and volgorde.index(team) > volgorde.index(lid["team"])):
        opbouw["ouder team"] = zwaarte["ouder_team"]
    if (teveel := sum(opbouw.values()) - MAXIMUM) > 0:
        opbouw["maximum 3"] = -teveel
    return opbouw


def aansluitend(lid, plek, programma):
    w = programma.wedstrijden[plek["wedstrijd"]]
    if not tijd_bekend(w):
        return False
    taak = taakinterval(w, programma.config)
    for eigen in programma.thuis_op(w["datum"], lid["team"]):
        if tijd_bekend(eigen):
            spel = taakinterval(eigen, programma.config)
            if max(0, max(taak[0], spel[0]) - min(taak[1], spel[1])) <= programma.config["tijden"]["aansluitend"]:
                return True
    return False


def wijkt_van_voorkeur(regels, plek):
    wens = {"fluiten": "F", "tafelen": "T"}.get(regels["voorkeur"])
    return wens is not None and plek["soort"] != wens
