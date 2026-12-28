# Design

## Context

Zie proposal.md voor de aanleiding.

- `python -m taken` start een lokale server op `127.0.0.1:5050` en opent na 1 seconde de browser. Het pad `data/taken.db` is relatief: vanuit een andere map ontstaat een lege database.
- Er is geen Windows-computer in de ontwikkelomgeving. Gecontroleerd: alle pakketten uit `requirements.txt` zijn er voor Windows (64-bits, Python 3.13), en de app-code bevat geen Mac-specifieke onderdelen. Eén test leest een bestand zonder vaste tekencodering, wat op Windows kan misgaan.
- De Mac draait macOS 12 (Intel). `osacompile`, `iconutil`, `sips` en `codesign` zijn aanwezig. Gecontroleerd: een proces dat AppleScript start, ziet het AppleScript-programma als zijn ouderproces.
- `geldende_regels()` geeft per regel al een herkomst terug (`team`, `excel`, `eigen`) en `staat()` stuurt die voor elk lid naar het scherm. Het overzicht heeft dus geen nieuwe berekening nodig.
- `lees_leden()` vervangt het document `leden` volledig.

## Goals / Non-Goals

**Goals:**
- De terminal blijft daarnaast gewoon werken, op beide systemen.
- Alleen het pictogram en het afsluiten verschillen per systeem; al het andere is gedeelde code.
- Toegevoegde leden doorlopen dezelfde controle, regels en berekening als leden uit Excel.

**Non-Goals:**
- Een zelfstandig te verspreiden app. Het pictogram verwijst naar deze projectmap en `.venv`, en elke computer heeft een eigen Python nodig.
- Gegevens delen. Elke computer heeft een eigen `data/taken.db`; overzetten kan door dat bestand te kopiëren terwijl de app gesloten is.
- Automatisch starten bij het inloggen.

## Decisions

### Eén installatieopdracht
`python -m taken.installeer` herkent het systeem en kiest de Mac- of Windows-variant. Op een ander systeem volgt een melding dat alleen starten via de terminal kan.

### Mac: AppleScript-app die open blijft
De installatie maakt met `osacompile -s` een app die blijft draaien, met een eigen pictogram en een lokale handtekening. Zo werken het Dock-pictogram, opnieuw klikken (`reopen`) en Cmd+Q (`quit`) vanzelf.

Alternatieven: een `.command`-bestand opent een terminalvenster. Een app rond een los shellscript reageert niet op het Dock en is niet netjes af te sluiten. PyInstaller of py2app voegt een zwaar pakket toe en moet na elke codewijziging opnieuw bouwen; de gekozen app gebruikt bij elke start de actuele code.

### Windows: snelkoppeling met een klein venster
De installatie maakt met PowerShell, dat bij Windows hoort, snelkoppelingen naar `.venv\Scripts\pythonw.exe -m taken.venster`, met een `.ico`-pictogram en de projectmap als werkmap. `pythonw` opent geen terminalvenster. De plek van bureaublad en Startmenu wordt aan Windows gevraagd, omdat OneDrive het bureaublad kan verplaatsen.

`taken.venster` toont met tkinter (onderdeel van Python) een venster met Openen en Afsluiten en draait de server in hetzelfde proces. Sluiten of geforceerd stoppen beëindigt dus vanzelf ook de server. Draait de app al, dan opent het alleen de browser en stopt het zelf. `pythonw` heeft geen uitvoer; daarom gaat die naar het logbestand.

Alternatieven: een `.bat`-bestand toont een terminalvenster. PyInstaller moet op Windows zelf worden gebouwd, vraagt een nieuwe versie bij elke wijziging en wordt vaker door virusscanners tegengehouden. Een pictogram in het systeemvak vraagt een extra pakket. Op de Mac blijft AppleScript de keuze, omdat een tkinter-venster daar als "Python" in het Dock staat.

### Mac: installatie in `~/Applications`
Launchpad en Spotlight vinden de app daar en er is geen beheerderswachtwoord nodig. Het script herkent een eerdere versie aan de bundel-id en vervangt alleen die. De bundel bevat het absolute pad van de projectmap; na verplaatsen is opnieuw installeren nodig.

### De server herkent zichzelf
Een kleine route geeft aan dat dit Takenindeling is. Bij het starten zijn er drie uitkomsten: de poort is vrij (starten), de eigen app antwoordt (alleen de browser openen) of iets anders gebruikt de poort (melding). Deze logica staat in Python, zodat zij te testen is en ook voor de terminal geldt. De browser opent pas als de server antwoordt, in plaats van na een vaste seconde.

### Mac: de server stopt samen met de app
Dit geldt alleen op de Mac, waar de server een apart proces is. De Mac-app geeft haar procesnummer mee. De server kijkt elke seconde of dat proces nog bestaat en stopt anders. Dit dekt ook geforceerd stoppen, waarbij een afsluitopdracht nooit zou worden uitgevoerd. Bij gewoon afsluiten stopt de Mac-app daarnaast direct de server die zij zelf startte, zodat meteen opnieuw openen werkt. Wijzigingen worden per transactie opgeslagen, dus stoppen tijdens een berekening beschadigt niets.

### Vast pad voor de gegevens
Het standaardpad van de database wordt de projectmap in plaats van de huidige map. Een zelf opgegeven `--data` blijft werken zoals nu. Tekstbestanden worden overal als UTF-8 gelezen en geschreven. De uitvoer van de server gaat naar `data/app.log`, dat bij elke start opnieuw begint en buiten git blijft.

### Toegevoegde leden apart opslaan
Toegevoegde leden komen in een eigen document en worden bij het lezen samengevoegd met de Excel-leden, in dezelfde vorm. Zo blijven ze bestaan bij opnieuw inlezen. Alternatief was toevoegen aan het document `leden`, maar dat wordt bij elke inleesactie vervangen.

Bij dezelfde naam gaat Excel voor en vervalt het toegevoegde lid. De gebruikelijke gang van zaken is immers dat een nieuw lid later ook in Excel komt; een fout "dubbel lid" zou dan een onnodige blokkade zijn. Eigen aanpassingen hangen aan de naam en blijven daarbij gelden.

Een toegevoegd lid heeft geen regelnummer. Bevindingen tonen in plaats daarvan "in de app toegevoegd". De herkomst van uitzonderingen krijgt de waarde `app` naast `excel`.

### Eén tabel met twee weergaven
"Alle leden" en "Met uitzonderingen" zijn twee knoppen met aantallen boven dezelfde tabel. De regels openen onder de gekozen rij, zodat de plek in de lijst behouden blijft. Twee losse tabellen zouden leden dubbel tonen en de pagina lang maken.

## Risks / Trade-offs

- [Windows is hier niet te testen] → De tests draaien ook op Windows en een korte controlelijst wordt later op een echte Windows-computer doorlopen, los van het afronden van deze wijziging (zie de vervolgstappen in tasks.md). Tot die tijd geldt Windows als niet gecontroleerd.
- [Windows kan net andere letters gebruiken, waardoor tekst in publicaties anders uitvalt] → Onderdeel van de controlelijst: beide PDF's en de PNG bekijken.
- [De berekening kan op Windows een andere, even goede indeling kiezen of langer duren] → De spec eist dezelfde regels, niet dezelfde namen per plek; de rekentijd wordt op Windows gemeten.
- [Windows op ARM heeft mogelijk geen passend OR-Tools-pakket] → Buiten de ondersteunde systemen.
- [macOS kan een lokaal gemaakte app weigeren] → Lokaal ondertekenen na het plaatsen van het pictogram; controleren door de app echt via Finder te openen.
- [Een nieuw lid halverwege het seizoen begint met 0 punten en krijgt daardoor veel taken] → Eerdere beurten is bij het toevoegen in te vullen, met een korte uitleg erbij.
- [Er zijn twee plekken waar leden vandaan komen] → Toegevoegde leden zijn herkenbaar in het overzicht en Excel gaat altijd voor.
- [Een al draaiende app in de terminal gebruikt oude code] → Die stop je zelf; de Mac-app sluit nooit iets af dat zij niet heeft gestart.
- [Een draaiende versie van vóór deze wijziging kent de herkenningsroute niet en telt als vreemd programma] → De melding noemt dat een eerder gestarte Takenindeling eerst gestopt moet worden.
