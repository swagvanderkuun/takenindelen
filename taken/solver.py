"""Indeling berekenen als geheeltallig model (SCIP via OR-Tools), prioriteit voor prioriteit."""
import math

from ortools.linear_solver import pywraplp

from . import regels as R

# in de standaardvolgorde
PRIORITEITEN = {
    "dag": "Hooguit één taak per lid per dag",
    "aansluitend": "Taak aansluitend op de eigen thuiswedstrijd",
    "eerlijk": "Punten eerlijk verdelen",
    "voorkeur": "Voorkeur voor fluiten of tafelen volgen",
}


def standaard_prioriteiten():
    return [{"id": p, "aan": True} for p in PRIORITEITEN]


def bereken(leden, lidregels, plekken, programma, prioriteiten,
            vast=None, gesloten=(), beginstand=None):
    """Berekent een indeling.

    leden: lijst leden; lidregels: {sleutel: geldende regels}
    vast: {plek_id: sleutel} blijft staan (ook als het van de regels afwijkt)
    gesloten: plek-ids die niet meer gevuld mogen worden (definitief)
    beginstand: {sleutel: punten in honderdsten}
    Geeft (toewijzing {plek_id: sleutel|None}, optimaal: bool).
    """
    config = programma.config
    leden = sorted({l["sleutel"]: l for l in leden}.values(), key=lambda l: l["sleutel"])
    op_sleutel = {l["sleutel"]: l for l in leden}
    plek_op_id = {p["id"]: p for p in plekken}
    vast = {p: k for p, k in (vast or {}).items() if p in plek_op_id and k in op_sleutel}
    gesloten = set(gesloten)
    beginstand = beginstand or {}
    vrij = [p for p in plekken if p["id"] not in vast and p["id"] not in gesloten]

    vaste_per_lid = {}
    for pid, k in vast.items():
        vaste_per_lid.setdefault(k, []).append(plek_op_id[pid])

    model = pywraplp.Solver.CreateSolver("SCIP")
    model.SetSolverSpecificParametersAsString(
        f"randomization/randomseedshift = 1\nlimits/nodes = {config['tijden']['knopen']}\n")
    x = {}
    for lid in leden:
        k = lid["sleutel"]
        for p in vrij:
            if R.overtredingen(lid, lidregels[k], p, programma):
                continue
            if any(R.botst(p, v, programma) for v in vaste_per_lid.get(k, [])):
                continue
            x[k, p["id"]] = model.BoolVar(f"x_{len(x)}")

    per_plek, per_lid = {}, {}
    for (k, pid), var in x.items():
        per_plek.setdefault(pid, []).append(var)
        per_lid.setdefault(k, []).append((plek_op_id[pid], var))
    for vars_ in per_plek.values():
        model.Add(model.Sum(vars_) <= 1)
    for lijst in per_lid.values():
        groepen = set()
        for p, _ in lijst:
            groep = tuple(i for i, (q, _v) in enumerate(lijst) if q is p or R.botst(p, q, programma))
            if len(groep) > 1:
                groepen.add(groep)
        for groep in sorted(groepen):
            model.Add(model.Sum([lijst[i][1] for i in groep]) <= 1)

    def waarde(k, p):
        return sum(R.punten(op_sleutel[k], p, programma).values())

    # ---- doelen: (naam, uitdrukking, maximaliseren) ----
    doelen = [("open", len(vrij) - model.Sum(list(x.values())), False)]
    for pr in prioriteiten:
        if not pr["aan"]:
            continue
        naam = pr["id"]
        if naam == "eerlijk":
            meedoen = [l["sleutel"] for l in leden if lidregels[l["sleutel"]]["doet_taken"]]
            punten = {k: [(waarde(k, p), v) for p, v in per_lid.get(k, [])] for k in meedoen}
            start = {k: beginstand.get(k, 0) + sum(waarde(k, p) for p in vaste_per_lid.get(k, []))
                     for k in meedoen}
            eenheid = math.gcd(*[start[k] for k in meedoen],
                               *[w for k in meedoen for w, _ in punten[k]], 0) or 1
            kwadraten = []
            for i, k in enumerate(meedoen):
                laag = start[k] // eenheid
                hoog = laag + sum(w // eenheid for w, _ in punten[k])
                t = model.IntVar(laag, hoog, f"t{i}")
                model.Add(t == laag + model.Sum([w // eenheid * v for w, v in punten[k]]))
                q = model.NumVar(laag * laag, hoog * hoog, f"q{i}")
                # raaklijnen aan de kwadraatfunctie: exact op gehele waarden
                for n in range(laag, max(hoog, laag + 1)):
                    model.Add(q >= (2 * n + 1) * t - n * (n + 1))
                kwadraten.append(q)
            doelen.append((naam, model.Sum(kwadraten), False))
        elif naam == "dag":
            dagen = {}
            for k, lijst in sorted(per_lid.items()):
                for p, v in lijst:
                    dagen.setdefault((k, p["datum"]), []).append(v)
            extra = []
            for i, ((k, datum), vars_) in enumerate(sorted(dagen.items(), key=lambda i: i[0])):
                al = sum(1 for p in vaste_per_lid.get(k, []) if p["datum"] == datum)
                e = model.NumVar(0, len(vars_) + al, f"e{i}")
                model.Add(e >= model.Sum(vars_) + al - 1)
                extra.append(e)
            doelen.append((naam, model.Sum(extra), False))
        elif naam == "aansluitend":
            doelen.append((naam, model.Sum([v for (k, pid), v in x.items()
                           if R.aansluitend(op_sleutel[k], plek_op_id[pid], programma)]), True))
        elif naam == "voorkeur":
            doelen.append((naam, model.Sum([v for (k, pid), v in x.items()
                           if R.wijkt_van_voorkeur(lidregels[k], plek_op_id[pid])]), False))

    model.SetTimeLimit(int(config["tijden"]["rekentijd"] * 1000))  # vangnet per stap
    optimaal, oplossing = True, {}
    for _, doel, maximaliseer in doelen:
        (model.Maximize if maximaliseer else model.Minimize)(doel)
        status = model.Solve()
        if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            # limiet zonder oplossing: houd de vorige stap aan
            optimaal = False
            break
        optimaal = optimaal and status == pywraplp.Solver.OPTIMAL
        oplossing = {s: v.solution_value() > 0.5 for s, v in x.items()}
        beste = round(model.Objective().Value())
        model.Add(doel >= beste - 0.001 if maximaliseer else doel <= beste + 0.001)

    toewijzing = {p["id"]: vast.get(p["id"]) for p in plekken}
    for (k, pid), gekozen in oplossing.items():
        if gekozen:
            toewijzing[pid] = k
    return toewijzing, optimaal


def reden_open(plek, leden, lidregels, programma):
    """Uitleg waarom een plek niet gevuld kon worden."""
    w = programma.wedstrijden[plek["wedstrijd"]]
    if not R.tijd_bekend(w):
        return "De tijd van de wedstrijd is nog niet bekend"
    taak = "fluiten" if plek["soort"] == "F" else "tafelen"
    mag, kan = [], False
    for lid in leden:
        redenen = R.overtredingen(lid, lidregels[lid["sleutel"]], plek, programma)
        if not redenen:
            kan = True
        if all(r.startswith("bezet") or r == "speelt zelf" for r in redenen):
            mag.append((lid, redenen))
    if kan:
        return "Alle geschikte leden hebben al een taak op dit tijdstip"
    if not mag:
        return f"Geen enkel lid mag hier {taak}"
    teams = sorted({l["team_naam"] for l, _ in mag})
    waarom = sorted({r for _, rs in mag for r in rs})
    return f"Alleen {', '.join(teams)} mag {taak}, en die zijn niet beschikbaar ({'; '.join(waarom)})"
