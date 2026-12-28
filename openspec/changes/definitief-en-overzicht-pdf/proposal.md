# Proposal

## Why

Een voorstel beslaat meerdere speeldagen, maar definitief maken gaat nu dag voor dag. Ook is er alleen een PDF per speeldag, terwijl leden en de vereniging in één document willen zien wanneer alle wedstrijden zijn en wie wanneer een taak heeft.

## What Changes

- Eén knop "Alles definitief maken" boven de indeling vervangt de knoppen per speeldag. Open plekken en afwijkingen worden vooraf in één keer getoond en bevestigd.
- Heropenen blijft per speeldag mogelijk. Met dezelfde knop wordt een heropende dag weer definitief.
- Bij het publiceren zijn er twee soorten PDF:
  1. **Per speelronde:** de bestaande PDF, met één pagina per speeldag.
  2. **Totaaloverzicht:** een nieuwe PDF met een deel per wedstrijd en een deel per lid.

Buiten deze wijziging: een ander ontwerp van de PDF per speelronde, het totaaloverzicht als afbeelding en een los bestand per lid.

## Capabilities

### New Capabilities

Geen.

### Modified Capabilities
- `indeling-bewerken`: alle nog niet definitieve speeldagen met één handeling definitief maken.
- `publicatie`: naast de PDF per speelronde een totaaloverzicht per wedstrijd en per lid.

## Impact

- **Code**: het indelings- en publicatiescherm (`taken/static/app.js`), de publicatie (`taken/publicatie.py`) en de webserver (`taken/web.py`).
- **Gegevens**: geen wijziging in de opslag; er zijn geen nieuwe pakketten nodig.
- **Volgorde**: bouwt voort op `taakindeling-app`. Die wijziging moet eerst worden gearchiveerd, omdat zij beide capabilities aanmaakt.
