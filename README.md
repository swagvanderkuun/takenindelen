# Takenindeling

Lokale app die scheidsrechters en tafelaars indeelt voor de thuiswedstrijden van BV Lisse.

## Installeren op een Mac

Eén keer per computer, in Terminal vanuit de projectmap. Nodig is Python 3.13
(of een nieuwere versie waarvoor OR-Tools bestaat).

```sh
python3 -m venv .venv          # niet nodig als .venv al bestaat
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m taken.installeer
```

Daarna staat **Takenindeling** in `~/Applications`, Launchpad en Spotlight. Sleep
haar naar het Dock als je wilt.

## Installeren op Windows

> De Windows-versie is nog niet op een Windows-computer gecontroleerd.

Voor Windows 10 of 11 (64-bits Intel/AMD). Installeer Python 3.13 van python.org
(met "tcl/tk" aangevinkt) en zet de projectmap op de computer. Daarna één keer in
PowerShell vanuit de projectmap:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m taken.installeer
```

Daarna staat **Takenindeling** op het bureaublad en in het Startmenu.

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
2. **Regels:** pas zo nodig de regels per team aan. Onder **Leden** zie je alle leden,
   of met **Met uitzonderingen** alleen wie afwijkt van het team, met de herkomst
   (Excel, zelf aangepast of in de app toegevoegd). Klik op een naam om de regels
   van dat lid aan te passen. Met **Lid toevoegen** zet je er iemand bij; zo'n lid
   kun je daar ook weer verwijderen. Excel verandert niet. Staat de naam later ook
   in Excel, dan geldt Excel.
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
