"""Ledenlijst inlezen uit Excel en controleren op merkwaardigheden."""
import difflib
import io
import re

from openpyxl import load_workbook

from .teams import sleutel as teamsleutel

VERPLICHT = ("Naam", "Team", "Bankspeler", "Taken")
OPTIONEEL = "Eerdere beurten"


class LedenFout(ValueError):
    pass


def naamsleutel(naam):
    return " ".join(str(naam or "").split()).casefold()


def _tekst(waarde):
    return "" if waarde is None else " ".join(str(waarde).split())


def getal(waarde):
    """Eerdere beurten: (getal, geldig). Leeg telt als 0."""
    if not _tekst(waarde):
        return 0.0, True
    try:
        n = float(str(waarde).replace(",", "."))
    except ValueError:
        return 0.0, False
    return (n, True) if 0 <= n < 10000 else (0.0, False)


def lees(inhoud, uitzonderingen=None):
    """Geeft een lijst leden terug. Het bronbestand wordt niet aangepast."""
    try:
        boek = load_workbook(io.BytesIO(inhoud), read_only=True, data_only=True)
    except Exception:
        raise LedenFout("Dit is geen leesbaar Excel-bestand (.xlsx)")
    blad = boek["Leden"] if "Leden" in boek.sheetnames else boek.worksheets[0]
    rijen = blad.iter_rows(values_only=True)
    kop = [_tekst(c).casefold() for c in next(rijen, [])]
    ontbreekt = [k for k in VERPLICHT if k.casefold() not in kop]
    if ontbreekt:
        raise LedenFout("Ontbrekende kolom: " + ", ".join(ontbreekt))
    index = {k: kop.index(k.casefold()) for k in (*VERPLICHT, OPTIONEEL) if k.casefold() in kop}

    leden = []
    for regel, rij in enumerate(rijen, start=2):
        def cel(k):
            i = index.get(k)
            return rij[i] if i is not None and i < len(rij) else None

        if not any(_tekst(cel(k)) for k in index):
            continue
        naam, team, bank = _tekst(cel("Naam")), _tekst(cel("Team")), _tekst(cel("Bankspeler"))
        taken = {"ja": True, "nee": False}.get(_tekst(cel("Taken")).casefold())
        eerdere, geldig = getal(cel(OPTIONEEL))
        leden.append({
            "regel": regel, "naam": naam, "sleutel": naamsleutel(naam),
            "team_naam": team, "team": teamsleutel(team, uitzonderingen),
            "bank_naam": bank, "bank": teamsleutel(bank, uitzonderingen),
            "taken": taken, "eerdere": eerdere, "eerdere_geldig": geldig,
        })
    boek.close()
    return leden


def _waar(lid):
    return f"regel {lid['regel']}" if lid["regel"] else "in de app toegevoegd"


def _bevinding(ernst, uitleg, lid=None, regel=None, naam=None):
    return {"ernst": ernst, "uitleg": uitleg, "bron": (lid or {}).get("bron", "excel"),
            "regel": regel if regel is not None else (lid or {}).get("regel"),
            "naam": naam if naam is not None else (lid or {}).get("naam", "")}


def _lijkt_op(a, b):
    """Waarschijnlijk een typefout: hooguit een klein verschil."""
    if a == b:
        return False
    if re.sub(r"\W", "", a) == re.sub(r"\W", "", b):
        return True
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.92


def controleer(leden, volgorde, programma_teams=None, doet_taken=None,
               aanpassingen=None, eerder_ingedeeld=()):
    """Alle bevindingen, fouten bovenaan.

    programma_teams: {teamsleutel: naam} uit de opgehaalde wedstrijden of None.
    doet_taken: functie lid -> bool volgens de geldende regels.
    """
    uit = []
    groepen = {}
    for lid in leden:
        if lid["sleutel"]:
            groepen.setdefault(lid["sleutel"], []).append(lid)
    for groep in groepen.values():
        if len(groep) > 1:
            waar = ", ".join(f"{_waar(l)} ({l['team_naam'] or 'geen team'})" for l in groep)
            uit.append(_bevinding("fout", f"Dubbel lid: {waar}", groep[0]))

    teams_in_lijst = {l["team"] for l in leden if l["team"]}
    for lid in leden:
        if not lid["naam"]:
            uit.append(_bevinding("fout", "Naam ontbreekt", lid))
        if not lid["team"]:
            uit.append(_bevinding("fout", "Team ontbreekt", lid))
        elif lid["team"] not in volgorde:
            uit.append(_bevinding("waarschuwing", f"Onbekend team '{lid['team_naam']}': geen teaminstelling", lid))
        if lid["taken"] is None:
            uit.append(_bevinding("fout", "Kolom Taken moet Ja of Nee zijn", lid))
        if not lid["eerdere_geldig"]:
            uit.append(_bevinding("fout", "Eerdere beurten moet een getal van 0 of hoger zijn", lid))
        bank = lid["bank"]
        if bank:
            if bank == lid["team"]:
                uit.append(_bevinding("waarschuwing", "Bankspeler bij het eigen team", lid))
            elif bank not in teams_in_lijst:
                uit.append(_bevinding("waarschuwing", f"Bankspeler bij '{lid['bank_naam']}', dat niet in de ledenlijst voorkomt", lid))
            elif bank in volgorde and lid["team"] in volgorde and volgorde.index(bank) < volgorde.index(lid["team"]):
                uit.append(_bevinding("waarschuwing", f"Bankspeler bij een jonger team ({lid['bank_naam']})", lid))

    namen = sorted(groepen)
    for i, a in enumerate(namen):
        for b in namen[i + 1:]:
            if _lijkt_op(a, b):
                x, y = groepen[a][0], groepen[b][0]
                uit.append(_bevinding("waarschuwing",
                    f"Sterk gelijkende namen: '{x['naam']}' ({_waar(x)}) en '{y['naam']}' ({_waar(y)})", x))
    for oud_sleutel, oud_naam in dict(eerder_ingedeeld).items():
        if oud_sleutel in groepen:
            continue
        for a in namen:
            if _lijkt_op(a, oud_sleutel):
                uit.append(_bevinding("waarschuwing",
                    f"Lijkt op eerder ingedeeld lid '{oud_naam}': bij een naamswijziging tellen eerdere punten niet mee", groepen[a][0]))

    per_team = {}
    for lid in leden:
        if lid["team"]:
            per_team.setdefault(lid["team"], []).append(lid)
    for team, groep in sorted(per_team.items()):
        naam = groep[0]["team_naam"]
        aantal = sum(1 for l in groep if (doet_taken(l) if doet_taken else l["taken"]))
        if aantal < 2:
            uit.append(_bevinding("waarschuwing", f"Team {naam} heeft maar {aantal} lid/leden met taken", naam=naam))
        if programma_teams is not None and team not in programma_teams:
            uit.append(_bevinding("waarschuwing", f"Team {naam} heeft geen wedstrijden in de gekozen periode", naam=naam))
    if programma_teams is not None:
        for team, naam in sorted(programma_teams.items()):
            if team not in per_team:
                uit.append(_bevinding("waarschuwing", f"Team '{naam}' uit het programma is niet aan de ledenlijst te koppelen", naam=naam))

    for k, a in sorted((aanpassingen or {}).items()):
        if k not in groepen:
            wat = ", ".join(f"{v}={w}" for v, w in a["waarden"].items())
            uit.append(_bevinding("waarschuwing", f"Eigen aanpassing voor een lid dat niet in de lijst staat ({wat})", naam=a["naam"]))

    uit.sort(key=lambda b: (b["ernst"] != "fout", b["regel"] or 10**6, b["uitleg"]))
    return uit
