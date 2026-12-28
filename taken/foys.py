"""Wedstrijden ophalen bij de openbare Foys-API achter basketball.nl.

De API is niet gedocumenteerd: elk onverwacht antwoord wordt afgekeurd.
Het verzoek bevat alleen vereniging, bond, periode en paginering.
"""
import json
import urllib.error
import urllib.parse
import urllib.request

import certifi
import ssl

BASIS = "https://api.foys.io/competition/public-api/v1/matches"
PER_KEER = 100


class BronFout(RuntimeError):
    pass


def _http(url, headers):
    verzoek = urllib.request.Request(url, headers=headers)
    context = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(verzoek, timeout=20, context=context) as antwoord:
        return json.load(antwoord)


def _wedstrijd(m, organisatie):
    thuis = m["homeOrganisation"]["id"] == organisatie
    kant, ander = ("home", "away") if thuis else ("away", "home")
    return {
        "id": str(m["id"]),
        "datum": m["date"][:10],
        "tijd": (m.get("startTime") or "00:00")[:5],
        "thuis": thuis,
        "team": m[f"{kant}TeamName"],
        "tegenstander": f"{m[f'{ander}Organisation']['name']} {m[f'{ander}TeamName']}",
        "locatie": m.get("accommodationName") or "",
        "veld": m.get("fieldName") or "",
        "status": m.get("status") or "",
    }


def haal_wedstrijden(vereniging, start, eind, http=_http):
    """Alle wedstrijden tussen start en eind (JJJJ-MM-DD, beide inbegrepen)."""
    organisatie = vereniging["organisatie_id"]
    gevonden, overgeslagen, totaal = {}, 0, None
    while totaal is None or overgeslagen < totaal:
        url = BASIS + "?" + urllib.parse.urlencode({
            "organisationId": organisatie,
            "startDate": start,
            "endDate": eind,
            "skipCount": overgeslagen,
            "maxResultCount": PER_KEER,
            "sorting": "date asc, startTime asc",
        })
        try:
            data = http(url, {"X-FederationID": vereniging["bond_id"], "User-Agent": "takenindeling"})
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise BronFout(f"De wedstrijdbron is niet bereikbaar ({e})")
        try:
            totaal = int(data["totalCount"])
            items = data["items"]
            for m in items:
                w = _wedstrijd(m, organisatie)
                gevonden[w["id"]] = w
        except (KeyError, TypeError, ValueError):
            raise BronFout("De wedstrijdbron gaf een onbegrijpelijk antwoord")
        if not items:
            break
        overgeslagen += len(items)
    if len(gevonden) != totaal:
        raise BronFout(f"Onvolledig antwoord: {len(gevonden)} van {totaal} wedstrijden ontvangen")
    return sorted((w for w in gevonden.values() if start <= w["datum"] <= eind),
                  key=lambda w: (w["datum"], w["tijd"], w["veld"], w["id"]))
