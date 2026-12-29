"""Alles wat de app doet, los van de webinterface."""
import copy
import datetime as dt
import re

from . import foys, leden as L, regels as R, solver as S
from .config import BASIS, ConfigFout, ZWAARTEVELDEN, controleer_waarde, controleer_zwaarte, toeslag
from .teams import sleutel as teamsleutel

MAX_ONGEDAAN = 100


class Gebruikersfout(ValueError):
    pass


class Dienst:
    def __init__(self, config, opslag, http=None):
        self.config = config
        self.opslag = opslag
        self.http = http or foys._http

    # ---------- basisgegevens ----------
    def _bron(self):
        """De wedstrijden zoals basketball.nl ze gaf."""
        return self.opslag.lees("wedstrijden", {"lijst": [], "opgehaald": None,
                                                "start": None, "eind": None, "meldingen": []})

    def _verplaatsingen(self):
        return self.opslag.lees("wedstrijd_aanpassingen", {})

    @staticmethod
    def _effectief(lijst, verplaatsingen):
        """De lijst met eigen datum en tijd eroverheen; 'aangepast' bewaart de oorspronkelijke."""
        uit = []
        for w in lijst:
            a = verplaatsingen.get(w["id"])
            if a:
                w = {**w, "datum": a["datum"], "tijd": a["tijd"],
                     "aangepast": {"datum": w["datum"], "tijd": w["tijd"]}}
            uit.append(w)
        return sorted(uit, key=lambda w: (w["datum"], w["tijd"], w["veld"], w["id"]))

    def _wedstrijden(self):
        """De wedstrijden waarmee de app werkt: bron plus aanpassingen."""
        bron = self._bron()
        lijst = self._effectief(bron["lijst"], self._verplaatsingen())
        # verplaatst tot buiten de opgehaalde periode: telt niet mee
        lijst = [w for w in lijst if "aangepast" not in w or bron["start"] <= w["datum"] <= bron["eind"]]
        return {**bron, "lijst": lijst}

    def wedstrijd_meldingen(self):
        bron = self._bron()
        per_id = {w["id"]: w for w in bron["lijst"]}
        uit = []
        for wid, a in self._verplaatsingen().items():
            w = per_id.get(wid)
            if not w:
                continue
            eigen, nu, toen = (a["datum"], a["tijd"]), (w["datum"], w["tijd"]), (a["bron_datum"], a["bron_tijd"])
            if nu != toen and nu != eigen:
                uit.append({"id": wid, "tekst":
                            f"{w['team']}: basketball.nl heeft nu {nu[0]} {nu[1]} (eerder {toen[0]} {toen[1]}); "
                            f"jouw aanpassing naar {eigen[0]} {eigen[1]} geldt nog"})
            if not bron["start"] <= a["datum"] <= bron["eind"]:
                uit.append({"id": wid, "tekst":
                            f"{w['team']}: verplaatst naar {eigen[0]}, buiten de opgehaalde periode; "
                            "deze wedstrijd telt nu niet mee"})
        return uit

    def _dag_vrij(self, *datums):
        definitief = self._definitief()
        for d in datums:
            if d in definitief:
                raise Gebruikersfout(f"Speeldag {d} is definitief; heropen die eerst op het tabblad Indeling")

    def _bronwedstrijd(self, wid):
        w = next((w for w in self._bron()["lijst"] if w["id"] == wid), None)
        if w is None:
            raise Gebruikersfout("Onbekende wedstrijd")
        return w

    def zet_wedstrijd(self, wid, datum, tijd):
        bron = self._bron()
        w = self._bronwedstrijd(wid)
        if w["status"] == "Final":
            raise Gebruikersfout("Deze wedstrijd is al gespeeld")
        try:
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", datum):
                raise ValueError
            dt.date.fromisoformat(datum)
        except (TypeError, ValueError):
            raise Gebruikersfout("Ongeldige datum")
        if not isinstance(tijd, str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", tijd):
            raise Gebruikersfout("Ongeldige tijd: gebruik uu:mm")
        if not bron["start"] <= datum <= bron["eind"]:
            raise Gebruikersfout(f"{datum} valt buiten de opgehaalde periode ({bron['start']} t/m {bron['eind']}); "
                                 "haal eerst een ruimere periode op")
        eigen = self._verplaatsingen()
        oud = eigen.get(wid, w)["datum"]
        self._dag_vrij(oud, datum)
        if (datum, tijd) == (w["datum"], w["tijd"]):
            eigen.pop(wid, None)
        else:
            eigen[wid] = {"datum": datum, "tijd": tijd, "bron_datum": w["datum"], "bron_tijd": w["tijd"]}
        self.opslag.schrijf(wedstrijd_aanpassingen=eigen)

    def herstel_wedstrijd(self, wid):
        w = self._bronwedstrijd(wid)
        eigen = self._verplaatsingen()
        if wid not in eigen:
            raise Gebruikersfout("Deze wedstrijd is niet aangepast")
        self._dag_vrij(eigen[wid]["datum"], w["datum"])
        del eigen[wid]
        self.opslag.schrijf(wedstrijd_aanpassingen=eigen)

    # ---------- zwaarte van taken ----------
    def _zwaarte(self):
        uit = {soort: dict(v) for soort, v in self.config["punten"].items()}
        opgeslagen = self.opslag.lees("zwaarte", {})
        for soort, velden in ZWAARTEVELDEN.items():
            for veld in velden:
                waarde = opgeslagen.get(soort, {}).get(veld)
                try:
                    controleer_zwaarte(waarde)
                except ConfigFout:
                    continue  # niet ingesteld: de beginwaarde geldt
                uit[soort][veld] = toeslag(waarde)
        return uit

    def zet_zwaarte(self, soort, veld, waarde):
        if soort not in ZWAARTEVELDEN or veld not in ZWAARTEVELDEN[soort]:
            raise Gebruikersfout("Onbekende zwaarte")
        try:
            controleer_zwaarte(waarde)
        except ConfigFout as e:
            raise Gebruikersfout(str(e))
        eigen = self.opslag.lees("zwaarte", {})
        eigen.setdefault(soort, {})[veld] = waarde
        self.opslag.schrijf(zwaarte=eigen)

    def herstel_zwaarte(self):
        self.opslag.schrijf(zwaarte={})

    def _leden(self):
        """Leden uit Excel, aangevuld met de in de app toegevoegde leden."""
        excel = self.opslag.lees("leden", [])
        namen = {l["sleutel"] for l in excel}
        return excel + [self._app_lid(e, excel) for e in self.opslag.lees("eigen_leden", [])
                        if L.naamsleutel(e["naam"]) not in namen]

    def _app_lid(self, e, excel):
        def teamnaam(k):  # zoals het team in Excel heet, anders zoals in config
            return next((l["team_naam"] for l in excel if l["team"] == k),
                        self.config["teamnamen"].get(k, k))
        return {"regel": None, "bron": "app", "naam": e["naam"], "sleutel": L.naamsleutel(e["naam"]),
                "team": e["team"], "team_naam": teamnaam(e["team"]),
                "bank": e["bank"], "bank_naam": teamnaam(e["bank"]) if e["bank"] else "",
                "taken": e["taken"], "eerdere": e["eerdere"], "eerdere_geldig": True}

    def _aanpassingen(self):
        return self.opslag.lees("aanpassingen", {})

    def _teamregels(self):
        return R.teamregels(self.config, self.opslag.lees("teaminstellingen", {}))

    def _lidregels(self, leden=None):
        teams, eigen = self._teamregels(), self._aanpassingen()
        return {l["sleutel"]: R.geldende_regels(l, teams, eigen)
                for l in (self._leden() if leden is None else leden)}

    def _definitief(self):
        return self.opslag.lees("definitief", {})

    def _voorstel(self):
        return self.opslag.lees("voorstel")

    def prioriteiten(self):
        return self.opslag.lees("prioriteiten") or S.standaard_prioriteiten()

    def _programma(self):
        return R.Programma(self._wedstrijden()["lijst"], self.config, self._zwaarte())

    def _plekken(self, programma=None):
        """Plekken van geplande thuiswedstrijden plus alles op definitieve dagen."""
        programma = programma or self._programma()
        definitief = self._definitief()
        voorstel = self._voorstel() or {"toewijzingen": {}}
        bezet = {pid.split(":")[0] for pid, t in voorstel["toewijzingen"].items() if t["lid"]}
        lijst = [w for w in programma.wedstrijden.values()
                 if w["status"] != "Final" or w["datum"] in definitief or w["id"] in bezet]
        return R.plekken(lijst)

    # ---------- wedstrijden ----------
    def haal_wedstrijden(self, start, eind):
        try:
            a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(eind)
        except (ValueError, TypeError):
            raise Gebruikersfout("Ongeldige periode: vul twee datums in")
        if b < a:
            raise Gebruikersfout("Ongeldige periode: de einddatum ligt voor de begindatum")
        oud = self._bron()
        had_eerder = [w for w in oud["lijst"] if start <= w["datum"] <= eind]
        try:
            nieuw = foys.haal_wedstrijden(self.config["vereniging"], start, eind, http=self.http)
            if not nieuw and had_eerder:
                raise foys.BronFout("De bron gaf geen wedstrijden terwijl die er eerder wel waren")
        except foys.BronFout as e:
            wanneer = f" De wedstrijden van {oud['opgehaald']} zijn behouden." if oud["lijst"] else ""
            raise Gebruikersfout(f"{e}.{wanneer}")
        eigen = self._verplaatsingen()
        oud_effectief = self._effectief(had_eerder, eigen)
        nu = {w["id"]: (w["datum"], w["tijd"]) for w in nieuw}
        # heeft de bron nu dezelfde datum en tijd, dan is de aanpassing niet meer nodig
        eigen = {k: a for k, a in eigen.items() if nu.get(k) != (a["datum"], a["tijd"])}
        meldingen = self._wijzigingen(oud_effectief, self._effectief(nieuw, eigen))
        self.opslag.schrijf(wedstrijd_aanpassingen=eigen, wedstrijden={
            "lijst": nieuw, "start": start, "eind": eind, "meldingen": meldingen,
            "opgehaald": dt.datetime.now().strftime("%d-%m-%Y %H:%M")})
        # regels controleren tegen het nieuwe programma
        for m in meldingen:
            m["vervallen"] = [f"{p['naam']}: {', '.join(p['afwijkingen'])}"
                              for p in self.ingevulde_plekken()
                              if p["wedstrijd"] == m["id"] and p["afwijkingen"]]
        w = self._bron()
        w["meldingen"] = meldingen
        self.opslag.schrijf(wedstrijden=w)

    def _wijzigingen(self, oud, nieuw):
        """Verplaatste, afgelaste en verdwenen wedstrijden die al ingedeeld zijn."""
        voorstel = self._voorstel() or {"toewijzingen": {}}
        ingedeeld = {p.split(":")[0] for p, t in voorstel["toewijzingen"].items() if t["lid"]}
        for dag in self._definitief().values():
            ingedeeld |= {p.split(":")[0] for p in dag["plekken"]}
        per_id = {w["id"]: w for w in nieuw}
        uit = []
        for w in oud:
            if w["id"] not in ingedeeld:
                continue
            n = per_id.get(w["id"])
            was = f"{w['team']} op {w['datum']} {w['tijd']}"
            if n is None:
                tekst = f"Verdwenen uit het programma: {was}"
            elif n["status"] == "Cancelled" and w["status"] != "Cancelled":
                tekst = f"Afgelast: {was}"
            elif (n["datum"], n["tijd"]) != (w["datum"], w["tijd"]):
                tekst = f"Verplaatst: {was} → {n['datum']} {n['tijd']}"
            else:
                continue
            uit.append({"id": w["id"], "tekst": tekst, "vervallen": []})
        return uit

    # ---------- leden en regels ----------
    def lees_leden(self, inhoud, bestandsnaam=""):
        try:
            leden = L.lees(inhoud, self.config["uitzonderingen"])
        except L.LedenFout as e:
            raise Gebruikersfout(str(e))
        # staat een toegevoegd lid nu ook in Excel, dan geldt Excel
        namen = {l["sleutel"] for l in leden}
        eigen = self.opslag.lees("eigen_leden", [])
        blijft = [e for e in eigen if L.naamsleutel(e["naam"]) not in namen]
        overgenomen = [f"{e['naam']} staat nu ook in Excel; de gegevens uit Excel gelden"
                       for e in eigen if L.naamsleutel(e["naam"]) in namen]
        self.opslag.schrijf(leden=leden, ledenbestand=bestandsnaam,
                            eigen_leden=blijft, leden_info=overgenomen)
        vervallen = [f"{p['datum']} {p['naam']}: {', '.join(p['afwijkingen'])}"
                     for p in self.ingevulde_plekken() if p["lid"] and p["afwijkingen"]]
        self.opslag.schrijf(leden_meldingen=vervallen)

    def voeg_lid_toe(self, naam, team, bank="", taken=True, eerdere=0):
        if not isinstance(naam, str) or not naam.strip():
            raise Gebruikersfout("Vul een naam in")
        naam = " ".join(naam.split())
        if len(naam) > 100:
            raise Gebruikersfout("De naam is te lang")
        if team not in self.config["volgorde"]:
            raise Gebruikersfout("Kies een team")
        if bank:
            self._bekende_teams([bank])
            if bank == team:
                raise Gebruikersfout("Het bankspelerteam is het eigen team")
        if not isinstance(taken, bool):
            raise Gebruikersfout("Taken moet Ja of Nee zijn")
        beurten, geldig = L.getal(eerdere)
        if not geldig:
            raise Gebruikersfout("Eerdere beurten moet een getal van 0 of hoger zijn")
        bestaat = next((l for l in self._leden() if l["sleutel"] == L.naamsleutel(naam)), None)
        if bestaat:
            raise Gebruikersfout(f"{bestaat['naam']} staat al bij {bestaat['team_naam'] or 'een lid zonder team'}")
        eigen = self.opslag.lees("eigen_leden", [])
        eigen = [e for e in eigen if L.naamsleutel(e["naam"]) != L.naamsleutel(naam)]
        eigen.append({"naam": naam, "team": team, "bank": bank or "", "taken": taken, "eerdere": beurten})
        self.opslag.schrijf(eigen_leden=eigen)

    def verwijder_lid(self, lid_sleutel):
        """Alleen voor in de app toegevoegde leden."""
        lid = next((l for l in self._leden() if l["sleutel"] == lid_sleutel), None)
        if lid is None or lid.get("bron") != "app":
            raise Gebruikersfout("Alleen een in de app toegevoegd lid kan worden verwijderd")
        eigen = [e for e in self.opslag.lees("eigen_leden", []) if L.naamsleutel(e["naam"]) != lid_sleutel]
        aanpassingen = self._aanpassingen()
        aanpassingen.pop(lid_sleutel, None)
        namen = self.opslag.lees("verwijderde_namen", {})
        namen[lid_sleutel] = lid["naam"]  # voor toewijzingen die blijven staan
        self.opslag.schrijf(eigen_leden=eigen, aanpassingen=aanpassingen, verwijderde_namen=namen)

    def bevindingen(self):
        leden = self._leden()
        if not leden:
            return []
        regels = self._lidregels(leden)
        programma = self._wedstrijden()
        teams = None
        if programma["lijst"]:
            teams = {}
            for w in programma["lijst"]:
                teams.setdefault(teamsleutel(w["team"], self.config["uitzonderingen"]), w["team"])
        eerder = {p["lid"]: p["naam"] for d in self._definitief().values()
                  for p in d["plekken"].values() if p["lid"]}
        uit = L.controleer(leden, self.config["volgorde"], teams,
                           lambda l: regels[l["sleutel"]][0]["doet_taken"],
                           self._aanpassingen(), eerder)
        if teams is not None:
            namen = {}
            for w in programma["lijst"]:
                namen.setdefault(teamsleutel(w["team"], self.config["uitzonderingen"]), set()).add(w["team"])
            for k, n in sorted(namen.items()):
                if len(n) > 1:
                    uit.append({"ernst": "waarschuwing", "regel": None, "naam": k,
                                "uitleg": f"Meerdere eigen teams lijken hetzelfde: {', '.join(sorted(n))}"})
        return uit

    def _bekende_teams(self, teams):
        onbekend = [t for t in teams if t not in self.config["volgorde"]]
        if onbekend:
            raise Gebruikersfout(f"Onbekend team: {', '.join(onbekend)}")

    def _controleer(self, veld, waarde):
        try:
            controleer_waarde(veld, waarde)
        except ConfigFout as e:
            raise Gebruikersfout(str(e))
        if veld in ("fluiten", "bezet"):
            self._bekende_teams(waarde)

    def wijzig_team(self, team, veld, waarde):
        self._bekende_teams([team])
        if veld == "bezet":
            raise Gebruikersfout("'bezet' is geen teaminstelling")
        self._controleer(veld, waarde)
        eigen = self.opslag.lees("teaminstellingen", {})
        eigen.setdefault(team, {})[veld] = waarde
        self.opslag.schrijf(teaminstellingen=eigen)

    def wijzig_lid(self, lid_sleutel, veld, waarde):
        """waarde None zet de regel terug naar Excel of team."""
        lid = next((l for l in self._leden() if l["sleutel"] == lid_sleutel), None)
        eigen = self._aanpassingen()
        if lid is None and lid_sleutel not in eigen:
            raise Gebruikersfout("Onbekend lid")
        if waarde is None:
            if lid_sleutel in eigen:
                eigen[lid_sleutel]["waarden"].pop(veld, None)
                if not eigen[lid_sleutel]["waarden"]:
                    del eigen[lid_sleutel]
        else:
            self._controleer(veld, waarde)
            naam = lid["naam"] if lid else eigen[lid_sleutel]["naam"]
            eigen.setdefault(lid_sleutel, {"naam": naam, "waarden": {}})["waarden"][veld] = waarde
        self.opslag.schrijf(aanpassingen=eigen)

    def verwijder_aanpassing(self, lid_sleutel):
        eigen = self._aanpassingen()
        eigen.pop(lid_sleutel, None)
        self.opslag.schrijf(aanpassingen=eigen)

    def zet_prioriteiten(self, lijst):
        ids = [p.get("id") for p in lijst]
        if sorted(ids) != sorted(S.PRIORITEITEN):
            raise Gebruikersfout("Ongeldige prioriteitenlijst")
        self.opslag.schrijf(prioriteiten=[{"id": p["id"], "aan": bool(p["aan"])} for p in lijst])

    # ---------- punten ----------
    def _beginstand(self, plek_ids):
        """Excel plus definitieve punten van buiten de huidige plekken (in honderdsten)."""
        stand = {l["sleutel"]: round(l["eerdere"] * 100) for l in self._leden()}
        for dag in self._definitief().values():
            for pid, p in dag["plekken"].items():
                if pid not in plek_ids and p["lid"]:
                    stand[p["lid"]] = stand.get(p["lid"], 0) + p["punten"]
        return stand

    def _toewijzingen(self):
        """Voorstel met daaroverheen de definitieve (vergrendelde) dagen."""
        voorstel = self._voorstel() or {"toewijzingen": {}}
        uit = {p: dict(t) for p, t in voorstel["toewijzingen"].items()}
        wedstrijden = {w["id"]: w for w in self._wedstrijden()["lijst"]}
        for datum, dag in self._definitief().items():
            for pid, p in dag["plekken"].items():
                nu = wedstrijden.get(pid.split(":")[0])
                if nu and nu["datum"] != datum:
                    continue  # verplaatst: de oude toewijzing geldt niet op de nieuwe dag
                uit[pid] = {"lid": p["lid"], "vast": True, "definitief": True}
        return uit

    # ---------- voorstel ----------
    def maak_voorstel(self):
        if not self._leden():
            raise Gebruikersfout("Lees eerst de ledenlijst in")
        if not self._wedstrijden()["lijst"]:
            raise Gebruikersfout("Haal eerst de wedstrijden op")
        fouten = [b for b in self.bevindingen() if b["ernst"] == "fout"]
        if fouten:
            regels = ", ".join(str(b["regel"] or b["naam"]) for b in fouten)
            raise Gebruikersfout(f"Los eerst de fouten in de ledenlijst op (regel {regels})")
        programma = self._programma()
        plekken = self._plekken(programma)
        if not plekken:
            raise Gebruikersfout("Er zijn geen geplande thuiswedstrijden in deze periode")
        leden = self._leden()
        lidregels = {k: r for k, (r, _) in self._lidregels(leden).items()}
        huidig = self._toewijzingen()
        definitief = self._definitief()
        gesloten = {p["id"] for p in plekken if p["datum"] in definitief}
        vast = {pid: t["lid"] for pid, t in huidig.items() if t["lid"] and t["vast"]}
        uitkomst, optimaal = S.bereken(
            leden, lidregels, plekken, programma, self.prioriteiten(), vast, gesloten,
            self._beginstand({p["id"] for p in plekken}))
        voorstel = {
            "toewijzingen": {p: {"lid": k, "vast": bool(k) and vast.get(p) == k}
                             for p, k in uitkomst.items() if p not in gesloten},
            "prioriteiten": self.prioriteiten(), "optimaal": optimaal, **self._gemaakt_met()}
        self.opslag.schrijf(voorstel=voorstel, vorig=self._voorstel(), ongedaan=[])

    def kies_voorstel(self, keuze):
        vorig = self.opslag.lees("vorig")
        if keuze not in ("nieuw", "vorig") or not vorig:
            raise Gebruikersfout("Er is niets te kiezen")
        if keuze == "vorig":
            self.opslag.schrijf(voorstel=vorig, vorig=None, ongedaan=[])
        else:
            self.opslag.schrijf(vorig=None)

    def _gemaakt_met(self):
        """Waarmee een voorstel is gemaakt, om te zien of het verouderd is."""
        return {"zwaarte": self._zwaarte(), "aangepast": sorted(self._verplaatsingen()),
                "tijden": {w["id"]: [w["datum"], w["tijd"]] for w in self._wedstrijden()["lijst"]}}

    def _verouderd_door(self, voorstel):
        door = []
        if voorstel.get("prioriteiten") != self.prioriteiten():
            door.append("volgorde")
        gebruikt = voorstel.get("zwaarte", self.config["punten"])
        if any(gebruikt.get(s, {}).get(v) != w for s, z in self._zwaarte().items() for v, w in z.items()):
            door.append("zwaarte")
        eigen = self._verplaatsingen()
        tijden = voorstel.get("tijden")
        if tijden is None:  # voorstel van voor deze mogelijkheid
            anders = bool(eigen)
        else:
            nu = self._gemaakt_met()["tijden"]
            anders = any(tijden.get(k) != nu.get(k) for k in set(voorstel.get("aangepast", [])) | set(eigen))
        if anders:
            door.append("wedstrijdtijden")
        return door

    # ---------- handmatig ----------
    def _bewerkbaar(self, *plek_ids):
        voorstel = self._voorstel()
        if not voorstel:
            raise Gebruikersfout("Er is nog geen voorstel")
        plekken = {p["id"]: p for p in self._plekken()}
        for pid in plek_ids:
            if pid not in plekken:
                raise Gebruikersfout("Onbekende plek")
            if plekken[pid]["datum"] in self._definitief():
                raise Gebruikersfout("Deze dag is definitief; heropen de dag om te wijzigen")
            voorstel["toewijzingen"].setdefault(pid, {"lid": None, "vast": False})
        return voorstel

    def _bewaar_wijziging(self, voorstel):
        stapel = self.opslag.lees("ongedaan", [])
        stapel.append(self._voorstel())
        self.opslag.schrijf(voorstel=voorstel, ongedaan=stapel[-MAX_ONGEDAAN:], vorig=None)

    def zet_plek(self, plek_id, lid_sleutel):
        voorstel = copy.deepcopy(self._bewerkbaar(plek_id))
        if lid_sleutel and lid_sleutel not in {l["sleutel"] for l in self._leden()}:
            raise Gebruikersfout("Onbekend lid")
        voorstel["toewijzingen"][plek_id] = {"lid": lid_sleutel or None, "vast": bool(lid_sleutel)}
        self._bewaar_wijziging(voorstel)

    def wissel(self, a, b):
        voorstel = copy.deepcopy(self._bewerkbaar(a, b))
        t = voorstel["toewijzingen"]
        la, lb = t[a]["lid"], t[b]["lid"]
        t[a] = {"lid": lb, "vast": bool(lb)}
        t[b] = {"lid": la, "vast": bool(la)}
        self._bewaar_wijziging(voorstel)

    def zet_vast(self, plek_id, vast):
        voorstel = copy.deepcopy(self._bewerkbaar(plek_id))
        t = voorstel["toewijzingen"][plek_id]
        t["vast"] = bool(vast) and bool(t["lid"])
        self._bewaar_wijziging(voorstel)

    def ongedaan(self):
        stapel = self.opslag.lees("ongedaan", [])
        if not stapel:
            raise Gebruikersfout("Er is niets om ongedaan te maken")
        voorstel = stapel.pop()
        # definitieve dagen blijven zoals ze zijn: die staan apart opgeslagen
        self.opslag.schrijf(voorstel=voorstel, ongedaan=stapel)

    # ---------- weergave ----------
    def ingevulde_plekken(self):
        """Elke plek met lid, punten en regelafwijkingen."""
        programma = self._programma()
        plekken = self._plekken(programma)
        toewijzingen = self._toewijzingen()
        definitief = self._definitief()
        leden = {l["sleutel"]: l for l in self._leden()}
        lidregels = {k: r for k, (r, _) in self._lidregels().items()}
        per_lid = {}
        for p in plekken:
            k = toewijzingen.get(p["id"], {}).get("lid")
            if k:
                per_lid.setdefault(k, []).append(p)
        verwijderd = self.opslag.lees("verwijderde_namen", {})
        uit = []
        for p in plekken:
            t = toewijzingen.get(p["id"], {"lid": None, "vast": False})
            k = t["lid"]
            vergrendeld = p["datum"] in definitief
            opgeslagen = definitief.get(p["datum"], {}).get("plekken", {}).get(p["id"])
            rij = {**p, "lid": k, "vast": t["vast"], "definitief": vergrendeld,
                   "naam": None, "afwijkingen": [], "punten": 0, "opbouw": {}, "open_reden": None}
            if k and k in leden:
                lid = leden[k]
                rij["naam"] = lid["naam"]
                rij["afwijkingen"] = R.overtredingen(lid, lidregels[k], p, programma)
                if any(q["id"] != p["id"] and R.botst(p, q, programma) for q in per_lid[k]):
                    rij["afwijkingen"].append("heeft tegelijk een andere taak")
                rij["opbouw"] = R.punten(lid, p, programma)
                rij["punten"] = sum(rij["opbouw"].values())
            elif k:
                rij["naam"] = (opgeslagen or {}).get("naam") or verwijderd.get(k, k)
                rij["afwijkingen"] = ["staat niet meer in de ledenlijst"]
            if opgeslagen and k:
                if rij["punten"] != opgeslagen["punten"]:  # zwaarte is sindsdien gewijzigd
                    rij["opbouw"] = {"vastgelegd": opgeslagen["punten"]}
                rij["punten"] = opgeslagen["punten"]
                rij["naam"] = opgeslagen["naam"]
            if not k and self._voorstel():
                rij["open_reden"] = S.reden_open(p, list(leden.values()), lidregels, programma) if leden else None
            uit.append(rij)
        return uit

    def puntenoverzicht(self, plekken=None):
        plekken = self.ingevulde_plekken() if plekken is None else plekken
        begin = self._beginstand({p["id"] for p in plekken})
        regels = self._lidregels()
        uit = []
        for lid in self._leden():
            eigen = [p for p in plekken if p["lid"] == lid["sleutel"]]
            if not eigen and not regels[lid["sleutel"]][0]["doet_taken"]:
                continue
            start = begin.get(lid["sleutel"], 0)
            uit.append({"sleutel": lid["sleutel"], "naam": lid["naam"], "team": lid["team_naam"],
                        "fluiten": sum(p["soort"] == "F" for p in eigen),
                        "tafelen": sum(p["soort"] == "T" for p in eigen),
                        "beginstand": start / 100,
                        "totaal": (start + sum(p["punten"] for p in eigen)) / 100})
        volgorde = self.config["volgorde"]
        rang = lambda t: volgorde.index(k) if (k := teamsleutel(t)) in volgorde else 99
        return sorted(uit, key=lambda r: (rang(r["team"]), r["naam"]))

    def keuzelijst(self, plek_id):
        """Toegestane leden eerst (laagste punten bovenaan), dan de rest met reden."""
        programma = self._programma()
        plekken = self._plekken(programma)
        plek = next((p for p in plekken if p["id"] == plek_id), None)
        if plek is None:
            raise Gebruikersfout("Onbekende plek")
        toew = self._toewijzingen()
        totaal = {r["sleutel"]: r["totaal"] for r in self.puntenoverzicht()}
        regels = self._lidregels()
        uit = []
        for lid in self._leden():
            k = lid["sleutel"]
            redenen = R.overtredingen(lid, regels[k][0], plek, programma)
            if any(q["id"] != plek_id and toew.get(q["id"], {}).get("lid") == k
                   and R.botst(plek, q, programma) for q in plekken):
                redenen.append("heeft tegelijk een andere taak")
            uit.append({"sleutel": k, "naam": lid["naam"], "team": lid["team_naam"],
                        "punten": totaal.get(k, lid["eerdere"]), "redenen": redenen})
        return sorted(uit, key=lambda r: (bool(r["redenen"]), r["punten"], r["naam"]))

    def _kengetallen(self, voorstel):
        programma = self._programma()
        plekken = {p["id"]: p for p in self._plekken(programma)}
        leden = {l["sleutel"]: l for l in self._leden()}
        regels = self._lidregels()
        totaal = self._beginstand(set(plekken))
        open_, goed = 0, 0
        definitief = self._definitief()
        for pid, p in plekken.items():
            if p["datum"] in definitief:
                opgeslagen = definitief[p["datum"]]["plekken"].get(pid, {})
                k = opgeslagen.get("lid")
            else:
                k = voorstel["toewijzingen"].get(pid, {}).get("lid")
            if k not in leden:
                open_ += 1
                continue
            totaal[k] = totaal.get(k, 0) + sum(R.punten(leden[k], p, programma).values())
            goed += R.aansluitend(leden[k], p, programma)
        meedoen = [totaal.get(k, 0) / 100 for k, (r, _) in regels.items() if r["doet_taken"]]
        return {"open": open_, "laagste": min(meedoen, default=0),
                "hoogste": max(meedoen, default=0), "aansluitend": goed}

    def vergelijking(self):
        nieuw, vorig = self._voorstel(), self.opslag.lees("vorig")
        if not (nieuw and vorig):
            return None
        a, b = vorig["toewijzingen"], nieuw["toewijzingen"]
        gewijzigd = sum(a.get(p, {}).get("lid") != b.get(p, {}).get("lid") for p in set(a) | set(b))
        return {"vorig": self._kengetallen(vorig), "nieuw": self._kengetallen(nieuw), "gewijzigd": gewijzigd}

    # ---------- definitief ----------
    def maak_definitief(self, dagen, bevestigd=False):
        """Geeft aandachtspunten terug als er eerst bevestigd moet worden."""
        if not self._voorstel():
            raise Gebruikersfout("Er is nog geen voorstel")
        plekken = self.ingevulde_plekken()
        programma = self._programma()
        definitief = self._definitief()
        dagen = [d for d in dagen if d not in definitief]
        kies = [p for p in plekken if p["datum"] in dagen]
        if not kies:
            raise Gebruikersfout("Kies een speeldag die nog niet definitief is")
        punten = []
        for p in kies:
            w = programma.wedstrijden[p["wedstrijd"]]
            waar = f"{p['datum']} {w['tijd']} {w['team']} {'fluiten' if p['soort'] == 'F' else 'tafelen'}"
            if not p["lid"]:
                punten.append(f"Open plek: {waar}")
            elif p["afwijkingen"]:
                punten.append(f"Afwijking: {waar}, {p['naam']} ({', '.join(p['afwijkingen'])})")
        if punten and not bevestigd:
            return punten
        for dag in dagen:
            eigen = [p for p in kies if p["datum"] == dag]
            definitief[dag] = {
                "plekken": {p["id"]: {"lid": p["lid"], "naam": p["naam"], "punten": p["punten"],
                                      "soort": p["soort"], "nr": p["nr"]} for p in eigen},
                "wedstrijden": {p["wedstrijd"]: programma.wedstrijden[p["wedstrijd"]] for p in eigen}}
        self.opslag.schrijf(definitief=definitief, ongedaan=[], vorig=None)
        return []

    def heropen(self, dag):
        definitief = self._definitief()
        if dag not in definitief:
            raise Gebruikersfout("Deze dag is niet definitief")
        voorstel = self._voorstel() or {"toewijzingen": {}, "prioriteiten": self.prioriteiten(),
                                        "optimaal": True, **self._gemaakt_met()}
        for pid, p in definitief.pop(dag)["plekken"].items():
            voorstel["toewijzingen"][pid] = {"lid": p["lid"], "vast": bool(p["lid"])}
        self.opslag.schrijf(definitief=definitief, voorstel=voorstel, ongedaan=[], vorig=None)

    def publicatiedag(self, dag):
        gegevens = self._definitief().get(dag)
        if not gegevens:
            raise Gebruikersfout("Alleen een definitieve speeldag kan gepubliceerd worden")
        return gegevens

    # ---------- alles voor het scherm ----------
    def staat(self):
        wed = self._wedstrijden()
        leden = self._leden()
        teams = self._teamregels()
        regels = self._lidregels(leden)
        plekken = self.ingevulde_plekken()
        voorstel = self._voorstel()
        volgorde = self.config["volgorde"]
        per_team = {}
        for l in leden:
            t = per_team.setdefault(l["team_naam"], {"leden": 0, "taken": 0})
            t["leden"] += 1
            t["taken"] += regels[l["sleutel"]][0]["doet_taken"]
        return {
            "vereniging": self.config["vereniging"]["naam"],
            "periode": {"start": wed["start"], "eind": wed["eind"], "opgehaald": wed["opgehaald"]},
            "wedstrijden": wed["lijst"], "meldingen": wed["meldingen"],
            "ledenbestand": self.opslag.lees("ledenbestand"), "per_team": per_team,
            "leden_meldingen": self.opslag.lees("leden_meldingen", []),
            "bevindingen": self.bevindingen(),
            "teams": [{"sleutel": k, "naam": self.config["teamnamen"][k], "regels": teams[k]}
                      for k in volgorde if k in teams],
            "leden": [{"sleutel": l["sleutel"], "naam": l["naam"], "team": l["team_naam"],
                       "regels": regels[l["sleutel"]][0], "herkomst": regels[l["sleutel"]][1],
                       "bron": l.get("bron", "excel"), "team_sleutel": l["team"]} for l in leden],
            "leden_info": self.opslag.lees("leden_info", []),
            "prioriteiten": [{**p, "naam": S.PRIORITEITEN[p["id"]]} for p in self.prioriteiten()],
            "voorstel": voorstel and {
                "optimaal": voorstel.get("optimaal", True),
                "verouderd": bool(door := self._verouderd_door(voorstel)),
                "verouderd_door": door},
            "wedstrijd_meldingen": self.wedstrijd_meldingen(),
            "aansluitend_minuten": self.config["tijden"]["aansluitend"],
            "zwaarte": {s: {v: (BASIS + w) / 100 for v, w in z.items()} for s, z in self._zwaarte().items()},
            "zwaarte_aangepast": self._zwaarte() != self.config["punten"],
            "plekken": plekken,
            "overzicht": self.puntenoverzicht(plekken),
            "vergelijking": self.vergelijking(),
            "definitief": sorted(self._definitief()),
            "kan_ongedaan": bool(self.opslag.lees("ongedaan", [])),
        }
