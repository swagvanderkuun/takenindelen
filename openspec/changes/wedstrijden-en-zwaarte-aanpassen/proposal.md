# Proposal

## Why

Wedstrijden worden soms verplaatst voordat basketball.nl is bijgewerkt, of hebben daar nog geen tijd. De indeling klopt dan niet en is alleen met de hand te herstellen. Daarnaast ligt de zwaarte van taken nu vast in een instellingenbestand, terwijl de gebruiker zelf wil bepalen hoe zwaar bijvoorbeeld fluiten zonder eigen thuiswedstrijd telt.

## What Changes

- Op het tabblad Gegevens zijn de datum en tijd van elke wedstrijd aan te passen, thuis en uit, vóór het indelen. De oorspronkelijke waarde blijft zichtbaar en is terug te zetten.
- Een aanpassing blijft bestaan bij opnieuw ophalen. Verandert basketball.nl de wedstrijd daarna zelf, dan meldt de app dat.
- Op het tabblad Regels komt een tabel "Zwaarte van taken". Een gewone taak telt 1; per situatie kiest de gebruiker 1, 1,5, 2, 2,5 of 3, apart voor fluiten en tafelen:
  - het lid heeft die dag geen eigen thuiswedstrijd;
  - het lid speelt wel thuis, maar de taak sluit niet aan op die wedstrijd (nieuw);
  - fluiten bij een ouder team.
- Geen taak telt meer dan 3. De beginwaarden geven dezelfde punten als nu.

Buiten deze wijziging: wedstrijden toevoegen, verwijderen of afgelasten, het veld of de tegenstander aanpassen, wijzigingen terugsturen naar basketball.nl, en een eigen zwaarte per lid of per team.

## Capabilities

### New Capabilities

Geen.

### Modified Capabilities
- `wedstrijdprogramma`: datum en tijd van een wedstrijd aanpassen en terugzetten.
- `indelingsregels`: de zwaarte van taken instellen in de app.
- `taakindeling`: de punten per taak volgen de ingestelde zwaarte, met een extra toeslag voor niet-aansluitende taken.

## Impact

- **Code**: `taken/dienst.py`, `taken/regels.py`, `taken/solver.py`, `taken/config.py`, `taken/web.py` en `taken/static/`.
- **Instellingen**: het onderdeel `[punten]` in `config.toml` krijgt een nieuwe indeling met zwaartes voor fluiten en tafelen.
- **Gegevens**: aanpassingen en zwaarte komen apart in de bestaande lokale database. Er zijn geen nieuwe pakketten nodig.
- **Volgorde**: bouwt voort op `taakindeling-app`, `definitief-en-overzicht-pdf` en `app-knop-en-ledenoverzicht`, die eerst in die volgorde gearchiveerd moeten worden.
