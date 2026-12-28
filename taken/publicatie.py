"""Verzorgd SVG-overzicht van een definitieve speeldag (A4-verhouding).

Bevat alleen datum, locatie, tijden, teams en namen: geen punten,
beginstanden, vrijstellingen of regelafwijkingen.
"""
import datetime as dt
from xml.sax.saxutils import escape

BREEDTE, HOOGTE = 1240, 1754
DONKER, ACCENT, VLAK = "#0f2a4a", "#f26b1d", "#f4f6f9"
DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
           "augustus", "september", "oktober", "november", "december"]
MAANDEN_KORT = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]


def datumtekst(datum):
    d = dt.date.fromisoformat(datum)
    return f"{DAGEN[d.weekday()]} {d.day} {MAANDEN[d.month - 1]} {d.year}"


def verkorte_namen(namen):
    """'Jan Jansen' -> 'Jan J.', met net genoeg letters om uniek te zijn."""
    namen = set(namen)

    def kort(naam, n):
        delen = naam.split()
        if len(delen) < 2 or n >= len(delen[-1]):
            return naam
        return f"{delen[0]} {delen[-1][:n]}."

    uit = {naam: kort(naam, 1) for naam in namen}
    for n in range(2, 40):
        waarden = list(uit.values())
        dubbel = {naam for naam, k in uit.items() if waarden.count(k) > 1}
        if not dubbel:
            break
        for naam in dubbel:
            uit[naam] = kort(naam, n)
    return uit


def _tekst(x, y, tekst, maat, breedte=None, kleur=DONKER, dik=False, anker="start"):
    extra = ""
    if breedte:
        # ruwe schatting van de tekstbreedte; lange namen eerst kleiner, dan samengedrukt
        schatting = len(tekst) * maat * (0.6 if dik else 0.55)
        if schatting > breedte:
            maat = max(maat * breedte / schatting, maat * 0.75)
            if len(tekst) * maat * (0.6 if dik else 0.55) > breedte:
                extra = f' textLength="{breedte}" lengthAdjust="spacingAndGlyphs"'
    return (f'<text x="{x}" y="{y}" font-size="{maat:.1f}" fill="{kleur}" text-anchor="{anker}"'
            f'{" font-weight=\"700\"" if dik else ""}{extra}>{escape(tekst)}</text>')


def svg(dag, gegevens, vereniging, kort=False):
    """gegevens: {'plekken': {...}, 'wedstrijden': {...}} van een definitieve dag."""
    plekken = gegevens["plekken"]
    wedstrijden = sorted(gegevens["wedstrijden"].items(),
                         key=lambda i: (i[1]["tijd"], i[1]["veld"], i[1]["team"]))
    verkort = verkorte_namen(p["naam"] for p in plekken.values() if p["naam"]) if kort else {}
    locaties = sorted({w["locatie"] for _, w in wedstrijden if w["locatie"]})

    uit = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{BREEDTE}" height="{HOOGTE}" '
           f'viewBox="0 0 {BREEDTE} {HOOGTE}" font-family="Helvetica Neue, Helvetica, Arial, sans-serif">',
           f'<rect width="{BREEDTE}" height="{HOOGTE}" fill="#ffffff"/>',
           f'<rect width="{BREEDTE}" height="250" fill="{DONKER}"/>',
           f'<rect y="250" width="{BREEDTE}" height="10" fill="{ACCENT}"/>',
           _tekst(60, 90, vereniging.upper(), 34, kleur=ACCENT, dik=True),
           _tekst(60, 158, "Fluiten & tafelen", 64, kleur="#ffffff", dik=True),
           _tekst(60, 215, f"{datumtekst(dag).capitalize()} · {', '.join(locaties)}", 32,
                  breedte=1120, kleur="#cdd8e8")]

    ruimte = HOOGTE - 290 - 90
    kaart = min(230, ruimte / max(len(wedstrijden), 1))
    schaal = kaart / 230
    for i, (wid, w) in enumerate(wedstrijden):
        y = 290 + i * kaart
        h = kaart - 16 * schaal
        uit.append(f'<rect x="40" y="{y:.0f}" width="1160" height="{h:.0f}" rx="18" fill="{VLAK}"/>')
        uit.append(f'<rect x="40" y="{y:.0f}" width="190" height="{h:.0f}" rx="18" fill="{DONKER}"/>')
        tijd = w["tijd"] if w["tijd"] != "00:00" else "n.t.b."
        uit.append(_tekst(135, y + h / 2, tijd, 48 * schaal, kleur="#ffffff", dik=True, anker="middle"))
        uit.append(_tekst(135, y + h / 2 + 40 * schaal, w["veld"], 24 * schaal, breedte=170,
                          kleur="#cdd8e8", anker="middle"))
        uit.append(_tekst(260, y + 50 * schaal, f"{w['team']}  –  {w['tegenstander']}".replace("*", ""),
                          34 * schaal, breedte=910, dik=True))
        for kolom, (soort, kop) in enumerate((("F", "SCHEIDSRECHTERS"), ("T", "TAFEL"))):
            x = 260 + kolom * 470
            uit.append(_tekst(x, y + 95 * schaal, kop, 20 * schaal, kleur=ACCENT, dik=True))
            rij = sorted((p for pid, p in plekken.items()
                          if pid.split(":")[0] == wid and p["soort"] == soort), key=lambda p: p["nr"])
            for n, p in enumerate(rij):
                ry = y + (138 + n * 46) * schaal
                if p["naam"]:
                    uit.append(_tekst(x, ry, verkort.get(p["naam"], p["naam"]), 30 * schaal, breedte=440))
                else:
                    uit.append(f'<rect x="{x - 8}" y="{ry - 29 * schaal:.0f}" width="300" '
                               f'height="{38 * schaal:.0f}" rx="8" fill="{ACCENT}"/>')
                    uit.append(_tekst(x + 4, ry, "Gezocht! Meld je aan", 26 * schaal,
                                      breedte=280, kleur="#ffffff", dik=True))
    uit.append("</svg>")
    return "".join(uit)


def totaal(dagen, vereniging, kort=False):
    """Totaaloverzicht per wedstrijd en per lid, als HTML die de browser verdeelt.

    dagen: [(datum, gegevens)] van definitieve dagen.
    """
    dagen = sorted(dagen, key=lambda d: d[0])
    namen = {p["lid"]: p["naam"] for _, g in dagen for p in g["plekken"].values() if p["lid"]}
    if kort:  # één keer voor het hele document, zodat namen eenduidig zijn
        verkort = verkorte_namen(namen.values())
        namen = {lid: verkort[n] for lid, n in namen.items()}

    per_wedstrijd, per_lid = [], {}
    for datum, gegevens in dagen:
        kop = f"<h2>{escape(datumtekst(datum).capitalize())}</h2>"
        wedstrijden = sorted(gegevens["wedstrijden"].items(),
                             key=lambda i: (i[1]["tijd"], i[1]["veld"], i[1]["team"]))
        for wid, w in wedstrijden:
            tijd = w["tijd"] if w["tijd"] != "00:00" else "n.t.b."
            wedstrijd = f"{w['team']} – {w['tegenstander']}".replace("*", "")
            plekken = sorted((p for pid, p in gegevens["plekken"].items() if pid.split(":")[0] == wid),
                             key=lambda p: (p["soort"], p["nr"]))
            regels = []
            for soort, titel in (("F", "Scheidsrechters"), ("T", "Tafel")):
                wie = [escape(namen[p["lid"]]) if p["lid"] else '<b class="zoek">Gezocht!</b>'
                       for p in plekken if p["soort"] == soort]
                regels.append(f"<tr><th>{titel}</th><td>{', '.join(wie)}</td></tr>")
            per_wedstrijd.append(
                f'<div class="blok">{kop}<h3>{escape(tijd)} · {escape(w["veld"])} · {escape(wedstrijd)}</h3>'
                f'<table>{"".join(regels)}</table></div>')
            kop = ""  # de datumkop blijft bij de eerste wedstrijd van die dag
            for p in plekken:
                if p["lid"]:
                    per_lid.setdefault(p["lid"], []).append(
                        (datum, w["tijd"], w["veld"], tijd, wedstrijd,
                         "Scheidsrechter" if p["soort"] == "F" else "Tafel"))

    leden = []
    for lid in sorted(per_lid, key=lambda k: (namen[k].casefold(), k)):
        rijen = "".join(
            f"<tr><td>{escape(_korte_datum(d))}</td><td>{escape(tijd)}</td><td>{escape(veld)}</td>"
            f"<td>{escape(wedstrijd)}</td><td>{taak}</td></tr>"
            for d, _, veld, tijd, wedstrijd, taak in sorted(per_lid[lid]))
        leden.append(f'<div class="blok"><h3>{escape(namen[lid])}</h3><table class="taken">{rijen}</table></div>')

    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><link rel="icon" href="data:,"><title>Totaaloverzicht fluiten en tafelen</title>
<style>@page{{size:A4;margin:14mm}}
body{{margin:0 auto;max-width:182mm;font:10.5pt/1.35 "Helvetica Neue",Helvetica,Arial,sans-serif;color:{DONKER};background:#fff}}
h1{{font-size:18pt;margin:0 0 4mm;padding-bottom:2mm;border-bottom:3px solid {ACCENT}}}
h2{{font-size:13pt;margin:5mm 0 2mm;color:{ACCENT}}}
h3{{font-size:10.5pt;margin:0 0 1mm}}
.blok{{break-inside:avoid;margin-bottom:3mm}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;background:{VLAK}}}
th,td{{text-align:left;padding:1mm 2mm;vertical-align:top;overflow-wrap:anywhere}}
th{{width:34mm;font-weight:600}}
.taken td:nth-child(1){{width:27mm}}.taken td:nth-child(2){{width:15mm}}.taken td:nth-child(3){{width:17mm}}
.taken td:nth-child(5){{width:28mm}}
.zoek{{color:{ACCENT}}}
.leden{{break-before:page}}
.knop{{position:fixed;top:12px;right:12px;padding:10px 18px;font-size:16px}}
@media print{{body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}.knop{{display:none}}}}</style></head><body>
<button class="knop">Opslaan als PDF</button>
<section><h1>{escape(vereniging)} · Taken per wedstrijd</h1>{"".join(per_wedstrijd)}</section>
<section class="leden"><h1>{escape(vereniging)} · Taken per lid</h1>{"".join(leden)}</section>
<script src="/static/afdruk.js"></script></body></html>"""


def _korte_datum(datum):
    d = dt.date.fromisoformat(datum)
    return f"{DAGEN[d.weekday()][:2]} {d.day} {MAANDEN_KORT[d.month - 1]}"


def afdrukpagina(svgs):
    """Eén A4-pagina per speeldag; de browser maakt er de PDF van."""
    paginas = "".join(f'<div class="pagina">{s}</div>' for s in svgs)
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><link rel="icon" href="data:,"><title>Fluiten en tafelen</title>
<style>@page{{size:A4;margin:0}}body{{margin:0;background:#888;font-family:sans-serif}}
.pagina{{width:210mm;height:297mm;margin:0 auto 8px;background:#fff;overflow:hidden;break-after:page}}
.pagina:last-child{{break-after:auto}}.pagina svg{{width:100%;height:100%}}
.knop{{position:fixed;top:12px;right:12px;padding:10px 18px;font-size:16px}}
@media print{{body{{background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pagina{{margin:0}}.knop{{display:none}}}}</style></head><body>
<button class="knop">Opslaan als PDF</button>{paginas}
<script src="/static/afdruk.js"></script></body></html>"""
