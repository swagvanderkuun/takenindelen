# Takenindeling

Lokale app die scheidsrechters en tafelaars indeelt voor de thuiswedstrijden van BV Lisse.

## Installeren

Eén keer per computer. Nodig: [Python 3.13](https://www.python.org/downloads/),
internet en deze projectmap op een vaste plek.

- **Mac:** dubbelklik op `Installeren.command`. Weigert macOS het bestand omdat
  het van internet komt, klik er dan met rechts op en kies **Open**, of sta het
  toe via Systeeminstellingen > Privacy en beveiliging.
- **Windows** (10 of 11, 64-bits): dubbelklik op `Installeren.bat`. Kies bij
  Windows-beveiliging **Meer informatie > Toch uitvoeren**. Vink bij het
  installeren van Python "tcl/tk" aan.

> De Windows-versie is nog niet op een Windows-computer gecontroleerd.

Daarna staat **Takenindeling** op de Mac in `~/Applications` (Launchpad en
Spotlight) en op Windows op het bureaublad en in het Startmenu.

## Starten en afsluiten

Klik op Takenindeling; de app opent in je browser en is alleen op deze computer
bereikbaar. Draait zij al, dan opent een klik alleen de browser.

- **Mac:** Takenindeling staat actief in het Dock. Afsluiten met Cmd+Q of via
  het Dock.
- **Windows:** er staat een klein venster met **Openen** en **Afsluiten**.
  Sluit je het venster, dan stopt de app.

**Projectmap verplaatst?** Installeer opnieuw vanuit de nieuwe map (`.venv`
opnieuw aanmaken). Werkt het starten niet, kijk dan in `data/app.log`.

Via de terminal kan ook nog: `.venv/bin/python -m taken` (Windows:
`.venv\Scripts\python -m taken`), andere poort met `--poort 5060`, stoppen met
Ctrl+C.

## Naar een andere computer

Elke computer heeft zijn eigen gegevens. Wil je ze meenemen, sluit de app dan op
beide computers en kopieer `data/taken.db` naar dezelfde plek in de projectmap.
Dat bestand bevat ledengegevens.

## Gebruiken

1. **Gegevens:** kies de periode, haal de wedstrijden op en lees de ledenlijst in.
   Fouten in de lijst moeten eerst zijn opgelost.
   Wijkt een datum of tijd af van basketball.nl, open dan **Alle wedstrijden** en kies
   **Wijzig**. Dat kan voor thuis- en uitwedstrijden binnen de opgehaalde periode; een
   definitieve speeldag heropen je eerst. **Terugzetten** herstelt de oorspronkelijke tijd.
   De aanpassing blijft bij opnieuw ophalen. Verandert basketball.nl de wedstrijd daarna
   zelf, dan zie je dat.
2. **Regels:** pas zo nodig de regels per team aan. Onder **Leden** zie je alle leden,
   of met **Met uitzonderingen** alleen wie afwijkt van het team, met de herkomst
   (Excel, zelf aangepast of in de app toegevoegd). Klik op een naam om de regels
   van dat lid aan te passen. Met **Lid toevoegen** zet je er iemand bij; zo'n lid
   kun je daar ook weer verwijderen. Excel verandert niet. Staat de naam later ook
   in Excel, dan geldt Excel.
   Onder **Zwaarte van taken** stel je in hoeveel punten fluiten en tafelen tellen, met
   een keuze uit 1, 1,5, 2, 2,5 of 3 voor geen eigen thuiswedstrijd, niet aansluitend en
   fluiten bij een ouder team. Een gewone taak telt 1, een taak hooguit 3. De zwaarte telt mee via de prioriteit "Punten eerlijk verdelen".
3. **Indeling:** zet de prioriteiten op volgorde en maak een voorstel (ongeveer anderhalve minuut rekenen).
   Klik op een naam om iemand anders te kiezen. Klik daarna op **Alles definitief maken**;
   open plekken en afwijkingen bevestig je in één keer. Met **Heropenen** pas je één dag aan.
4. **Publiceren:** alle definitieve speeldagen zijn aangevinkt. Kies:
   - **PDF per speelronde:** één pagina per speeldag (ook als PNG op te slaan).
   - **PDF totaaloverzicht:** alle wedstrijden, en daarna per lid wanneer die een taak heeft.
   Klik op de geopende pagina op "Opslaan als PDF".

## Ledenlijst

Excel-bestand met de kolommen `Naam`, `Team`, `Bankspeler`, `Taken` (Ja/Nee) en
eventueel `Eerdere beurten`.

## Instellingen en gegevens

- `config.toml`: beginwaarden per team, wedstrijdduur, reistijd, toeslagen en zoeklimiet.
- `data/taken.db`: alles wat je in de app doet. Verwijderen begint opnieuw.
- Ledengegevens, `data/` en `publicaties/` staan in `.gitignore`.
- De wedstrijden komen uit een niet-gedocumenteerde API (Foys), die kan wijzigen.

## Testen

```sh
.venv/bin/python -m pytest
```
