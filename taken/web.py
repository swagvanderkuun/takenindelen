"""Lokale webserver. Alleen bereikbaar op deze computer."""
import threading

from flask import Flask, Response, jsonify, request, send_from_directory

from . import publicatie
from .dienst import Gebruikersfout
from .start import APP

LOKAAL = {"127.0.0.1", "localhost"}


def maak_app(dienst):
    app = Flask(__name__, static_folder="static")
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
    slot = threading.Lock()  # één bewerking tegelijk

    @app.before_request
    def alleen_lokaal():
        # tegen DNS-rebinding en verzoeken van andere websites
        if request.host.rsplit(":", 1)[0] not in LOKAAL:
            return jsonify(fout="Alleen lokaal bereikbaar"), 403
        if request.method not in ("GET", "HEAD") and request.headers.get("X-Taken") != "1":
            return jsonify(fout="Verzoek geweigerd"), 403

    @app.after_request
    def koppen(antwoord):
        antwoord.headers["Cache-Control"] = "no-store"
        antwoord.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'")
        return antwoord

    @app.errorhandler(Gebruikersfout)
    def fout(e):
        return jsonify(fout=str(e)), 400

    def staat(**extra):
        return jsonify({**dienst.staat(), **extra})

    def doe(functie, *a):
        with slot:
            resultaat = functie(*a)
            return staat(resultaat=resultaat)

    def gegevens(*velden):
        d = request.get_json(silent=True) or {}
        try:
            return [d[v] for v in velden]
        except KeyError as e:
            raise Gebruikersfout(f"Ontbrekend gegeven: {e.args[0]}")

    @app.get("/")
    def start():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/wie")
    def wie():
        return jsonify(app=APP)

    @app.get("/api/staat")
    def huidige():
        with slot:
            return staat()

    @app.post("/api/wedstrijden")
    def wedstrijden():
        return doe(dienst.haal_wedstrijden, *gegevens("start", "eind"))

    @app.post("/api/wedstrijd")
    def wedstrijd():
        return doe(dienst.zet_wedstrijd, *gegevens("id", "datum", "tijd"))

    @app.post("/api/wedstrijd/herstel")
    def wedstrijd_herstel():
        return doe(dienst.herstel_wedstrijd, *gegevens("id"))

    @app.post("/api/zwaarte")
    def zwaarte():
        return doe(dienst.zet_zwaarte, *gegevens("soort", "veld", "waarde"))

    @app.post("/api/zwaarte/herstel")
    def zwaarte_herstel():
        return doe(dienst.herstel_zwaarte)

    @app.post("/api/leden")
    def leden():
        bestand = request.files.get("bestand")
        if not bestand:
            raise Gebruikersfout("Kies een Excel-bestand")
        return doe(dienst.lees_leden, bestand.read(), bestand.filename)

    @app.post("/api/teamregel")
    def teamregel():
        return doe(dienst.wijzig_team, *gegevens("team", "veld", "waarde"))

    @app.post("/api/lidregel")
    def lidregel():
        return doe(dienst.wijzig_lid, *gegevens("lid", "veld", "waarde"))

    @app.post("/api/lid")
    def lid_toevoegen():
        return doe(dienst.voeg_lid_toe, *gegevens("naam", "team", "bank", "taken", "eerdere"))

    @app.post("/api/lid/verwijder")
    def lid_verwijderen():
        return doe(dienst.verwijder_lid, *gegevens("lid"))

    @app.post("/api/aanpassing/verwijder")
    def aanpassing():
        return doe(dienst.verwijder_aanpassing, *gegevens("lid"))

    @app.post("/api/prioriteiten")
    def prioriteiten():
        return doe(dienst.zet_prioriteiten, *gegevens("prioriteiten"))

    @app.post("/api/voorstel")
    def voorstel():
        return doe(dienst.maak_voorstel)

    @app.post("/api/voorstel/kies")
    def kies():
        return doe(dienst.kies_voorstel, *gegevens("keuze"))

    @app.post("/api/plek")
    def plek():
        return doe(dienst.zet_plek, *gegevens("plek", "lid"))

    @app.post("/api/wissel")
    def wissel():
        return doe(dienst.wissel, *gegevens("a", "b"))

    @app.post("/api/vast")
    def vast():
        return doe(dienst.zet_vast, *gegevens("plek", "vast"))

    @app.post("/api/ongedaan")
    def ongedaan():
        return doe(dienst.ongedaan)

    @app.get("/api/keuzelijst")
    def keuzelijst():
        with slot:
            return jsonify(dienst.keuzelijst(request.args.get("plek", "")))

    @app.post("/api/definitief")
    def definitief():
        return doe(dienst.maak_definitief, *gegevens("dagen", "bevestigd"))

    @app.post("/api/heropen")
    def heropen():
        return doe(dienst.heropen, *gegevens("dag"))

    def overzicht(dag):
        return publicatie.svg(dag, dienst.publicatiedag(dag), dienst.config["vereniging"]["naam"],
                              kort=request.args.get("kort") == "1")

    @app.get("/publicatie/<dag>.svg")
    def publicatie_svg(dag):
        return Response(overzicht(dag), mimetype="image/svg+xml")

    def gekozen_dagen():
        dagen = sorted({d for d in request.args.get("dagen", "").split(",") if d})
        if not dagen:
            raise Gebruikersfout("Kies minstens één definitieve speeldag")
        return dagen

    @app.get("/publicatie/afdruk")
    def afdruk():
        return Response(publicatie.afdrukpagina([overzicht(d) for d in gekozen_dagen()]), mimetype="text/html")

    @app.get("/publicatie/totaal")
    def totaal():
        dagen = [(d, dienst.publicatiedag(d)) for d in gekozen_dagen()]
        return Response(publicatie.totaal(dagen, dienst.config["vereniging"]["naam"],
                                          kort=request.args.get("kort") == "1"), mimetype="text/html")

    return app
