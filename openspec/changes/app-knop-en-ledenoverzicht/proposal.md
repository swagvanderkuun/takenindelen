# Proposal

## Why

De app starten kan nu alleen met een opdracht in de terminal. Daarnaast toont het tabblad Regels één lid tegelijk, waardoor niet in één keer te zien is wie er meedoet en voor wie een uitzondering geldt, en een nieuw lid kan alleen via Excel worden toegevoegd.

## What Changes

- De hele app werkt op zowel Mac als Windows.
- Een pictogram "Takenindeling" start de app met een klik en opent de browser: op de Mac een app in Launchpad en het Dock, op Windows een snelkoppeling op het bureaublad en in het Startmenu.
- Afsluiten kan zonder terminal: op de Mac zoals bij elke andere app, op Windows door het venstertje van Takenindeling te sluiten.
- De app wordt per computer één keer geïnstalleerd. Daarna is de terminal niet meer nodig.
- Het tabblad Regels krijgt een overzicht met twee weergaven: alle leden, en alleen leden met uitzonderingen. Dit vervangt de keuzelijst; een klik op een lid opent de regels van dat lid.
- Op hetzelfde tabblad kan de gebruiker een lid toevoegen. Zo'n lid is ook weer te verwijderen. Het Excel-bestand blijft ongewijzigd.

Buiten deze wijziging: een los installatiebestand dat zonder Python en dit project werkt, gegevens delen tussen computers, Linux, terugschrijven naar Excel, en leden uit Excel in de app verwijderen.

## Capabilities

### New Capabilities
- `app-starten`: de app starten, opnieuw openen en afsluiten zonder terminal, op Mac en Windows.

### Modified Capabilities
- `indelingsregels`: overzicht van alle leden en van leden met uitzonderingen.
- `ledenlijst`: leden in de app toevoegen en verwijderen, naast de leden uit Excel.

## Impact

- **Code**: opstarten (`taken/__main__.py`), een nieuw installatiescript met pictogrammen, een startvenster voor Windows, `taken/dienst.py`, `taken/regels.py`, `taken/leden.py`, `taken/web.py` en `taken/static/`.
- **Systeem**: de installatie zet op de Mac `Takenindeling.app` in `~/Applications` en op Windows snelkoppelingen op het bureaublad en in het Startmenu, dus buiten de projectmap.
- **Gegevens**: toegevoegde leden komen apart in de bestaande lokale database. Er zijn geen nieuwe pakketten nodig; de huidige zijn er ook voor Windows.
- **Volgorde**: bouwt voort op `taakindeling-app` en `definitief-en-overzicht-pdf`, die eerst in die volgorde gearchiveerd moeten worden.
