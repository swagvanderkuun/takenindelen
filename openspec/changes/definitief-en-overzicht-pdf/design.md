# Design

## Context

Zie proposal.md voor de aanleiding.

- `Dienst.maak_definitief(dagen, bevestigd)` verwerkt al meerdere dagen in één transactie en geeft alle aandachtspunten samen terug. Alleen het scherm roept dit per dag aan.
- De huidige PDF is een afdrukpagina (`/publicatie/afdruk`) met een SVG per speeldag. De browser maakt er een PDF van.
- Een definitieve dag bewaart een kopie van de wedstrijden en per plek het lid, de naam en de soort taak. Daarmee is het totaaloverzicht te maken zonder andere bronnen.

## Goals / Non-Goals

**Goals:**
- Beide PDF's gebruiken dezelfde definitieve gegevens en dezelfde selectie.
- Geen nieuwe pakketten en geen wijziging in de opslag.

**Non-Goals:**
- Paginanummers. Ondersteuning daarvoor bij afdrukken verschilt per browser.

## Decisions

### De knop stuurt alle open speeldagen mee
Het scherm stuurt alle nog niet definitieve dagen naar de bestaande functie. Omdat die alles in één keer opslaat, wordt bij annuleren of een fout geen enkele dag definitief. De bevestiging komt in een venster binnen de pagina in plaats van `confirm()`, omdat een lijst over veel speeldagen anders wordt afgekapt.

### Totaaloverzicht als HTML-tabellen, niet als SVG
SVG kent geen automatische pagina-overgangen, terwijl de lengte hier van het aantal wedstrijden en leden afhangt. HTML met afdrukregels (`break-inside: avoid`, `break-before: page`) laat de browser de pagina's verdelen. Kleuren en lettertype zijn gelijk aan die van de speeldag-PDF.

### Aparte route
`/publicatie/totaal?dagen=…&kort=…` staat naast `/publicatie/afdruk`. Beide gebruiken dezelfde controle dat alleen definitieve dagen worden getoond. Eén route met een soortparameter zou twee verschillende opmaken in één functie mengen.

### Groeperen op lid, niet op naam
Het deel per lid groepeert op de opgeslagen ledensleutel. Verkorte namen worden één keer voor alle gekozen dagen samen bepaald, zodat ze in het hele document eenduidig zijn.

### Geen lijst van leden zonder taak
Zo'n lijst zou zichtbaar maken wie is vrijgesteld, en dat mag niet in een publicatie.

## Risks / Trade-offs

- [Een verkorte naam kan in het totaaloverzicht langer zijn dan in de PDF van één speeldag] → Bewust: binnen elk document zijn namen uniek.
- [Een wedstrijd verandert nadat de dag definitief is] → De PDF toont de definitieve gegevens; de app meldt de wijziging al bij opnieuw ophalen, en de dag is te heropenen.
- [Browsers verdelen pagina's net anders] → Controleren in Chrome; in Safari kan de verdeling iets afwijken.
