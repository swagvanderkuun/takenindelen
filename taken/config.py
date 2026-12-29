"""Inlezen en controleren van config.toml."""
import tomllib
from pathlib import Path

from .teams import sleutel

REGELVELDEN = ("doet_taken", "tafelen", "fluiten", "voorkeur", "eigen_tafelen")
VOORKEUREN = ("fluiten", "tafelen", "geen")
# Zwaarte van een taak per situatie, apart voor fluiten (F) en tafelen (T).
# Elke taak telt minstens 1 en hoogstens 3.
ZWAARTEVELDEN = {"F": ("geen_thuiswedstrijd", "niet_aansluitend", "ouder_team"),
                 "T": ("geen_thuiswedstrijd", "niet_aansluitend")}
ZWAARTEN = (1, 1.5, 2, 2.5, 3)
BASIS, MAXIMUM = 100, 300  # in honderdsten
SOORTNAMEN = {"F": "fluiten", "T": "tafelen"}

class ConfigFout(ValueError):
    pass


def _haal(d, pad):
    huidig = d
    for deel in pad.split("."):
        if not isinstance(huidig, dict) or deel not in huidig:
            raise ConfigFout(f"config.toml: '{pad}' ontbreekt")
        huidig = huidig[deel]
    return huidig


def controleer_waarde(veld, waarde):
    if veld in ("doet_taken", "tafelen", "eigen_tafelen"):
        if not isinstance(waarde, bool):
            raise ConfigFout(f"'{veld}' moet waar of onwaar zijn")
    elif veld == "voorkeur":
        if waarde not in VOORKEUREN:
            raise ConfigFout("'voorkeur' moet fluiten, tafelen of geen zijn")
    elif veld in ("fluiten", "bezet"):
        if not isinstance(waarde, list) or not all(isinstance(t, str) for t in waarde):
            raise ConfigFout(f"'{veld}' moet een lijst teams zijn")
    else:
        raise ConfigFout(f"Onbekende regel '{veld}'")


def controleer_zwaarte(waarde):
    if isinstance(waarde, bool) or waarde not in ZWAARTEN:
        raise ConfigFout("Kies een zwaarte van 1, 1,5, 2, 2,5 of 3")


def toeslag(zwaarte):
    """Wat een situatie boven de basis van 1 punt telt, in honderdsten."""
    return round(zwaarte * 100) - BASIS


STANDAARD = Path(__file__).resolve().parent.parent / "config.toml"


def laad(pad=STANDAARD):
    try:
        with open(Path(pad), "rb") as f:
            ruw = tomllib.load(f)
    except FileNotFoundError:
        raise ConfigFout(f"{pad} niet gevonden")
    except tomllib.TOMLDecodeError as e:
        raise ConfigFout(f"{pad} is niet leesbaar: {e}")
    return verwerk(ruw)


def _zwaarte(ruw, soort, veld):
    pad = f"punten.{SOORTNAMEN[soort]}.{veld}"
    waarde = _haal(ruw, pad)
    try:
        controleer_zwaarte(waarde)
    except ConfigFout as e:
        raise ConfigFout(f"config.toml: '{pad}': {e}")
    return toeslag(waarde)


def verwerk(ruw):
    uitz = ruw.get("teamnamen", {})
    volgorde_namen = _haal(ruw, "leeftijdsvolgorde")
    volgorde = [sleutel(n, uitz) for n in volgorde_namen]
    if len(set(volgorde)) != len(volgorde):
        raise ConfigFout("config.toml: dubbele teams in leeftijdsvolgorde")
    teamnamen = dict(zip(volgorde, volgorde_namen))

    teams = {}
    for naam, waarden in _haal(ruw, "teams").items():
        k = sleutel(naam, uitz)
        if k not in volgorde:
            raise ConfigFout(f"config.toml: team '{naam}' staat niet in leeftijdsvolgorde")
        regel = {}
        for veld in REGELVELDEN:
            if veld not in waarden:
                raise ConfigFout(f"config.toml: 'teams.{naam}.{veld}' ontbreekt")
            controleer_waarde(veld, waarden[veld])
            regel[veld] = waarden[veld]
        regel["fluiten"] = [sleutel(t, uitz) for t in regel["fluiten"]]
        onbekend = [t for t in regel["fluiten"] if t not in volgorde]
        if onbekend:
            raise ConfigFout(f"config.toml: onbekend team in teams.{naam}.fluiten")
        teams[k] = regel

    def getal(pad, minimum=0):
        w = _haal(ruw, pad)
        if isinstance(w, bool) or not isinstance(w, (int, float)) or w < minimum:
            raise ConfigFout(f"config.toml: '{pad}' moet een getal van {minimum} of hoger zijn")
        return w

    return {
        "vereniging": {
            "naam": _haal(ruw, "vereniging.naam"),
            "organisatie_id": _haal(ruw, "vereniging.organisatie_id"),
            "bond_id": _haal(ruw, "vereniging.bond_id"),
        },
        "volgorde": volgorde,
        "teamnamen": teamnamen,
        "uitzonderingen": uitz,
        "teams": teams,
        "tijden": {
            "duur": int(getal("tijden.wedstrijdduur_minuten", 1)),
            "reistijd": int(getal("tijden.reistijd_minuten")),
            "aansluitend": int(getal("tijden.aansluitend_minuten")),
            "rekentijd": float(getal("tijden.rekentijd_seconden", 1)),
            "knopen": int(getal("tijden.max_knopen", 1)),
        },
        # toeslagen boven de basis, in honderdsten
        "punten": {soort: {veld: _zwaarte(ruw, soort, veld) for veld in velden}
                   for soort, velden in ZWAARTEVELDEN.items()},
    }
