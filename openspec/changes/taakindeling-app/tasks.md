# Tasks

## 1. Basis

- [x] 1.1 Zet de projectstructuur op met `requirements.txt` (Flask, openpyxl, ortools, pytest) en controleer dat installatie in `.venv` slaagt en `import ortools` werkt
- [x] 1.2 Voeg `data/` en `publicaties/` toe aan `.gitignore` en controleer met `git check-ignore` dat deze mappen en `Ledenlijst.xlsx` worden genegeerd
- [x] 1.3 Maak `config.toml` met vereniging, beginwaarden per team, leeftijdsvolgorde, wedstrijdduur, reistijd en toeslagen, en controleer met een test dat ontbrekende of ongeldige waarden een duidelijke fout geven

## 2. Wedstrijdprogramma

- [x] 2.1 Bouw de Foys-koppeling met periode, bondsheader en paginering, en controleer met opgeslagen voorbeeldantwoorden dat alle wedstrijden binnenkomen en het verzoek geen ledengegevens bevat
- [x] 2.2 Bouw het normaliseren van teamnamen en controleer met tests `M16-1*`/`MU16-1`, `X12-1`/`XU12-1`, `MSE-1`, een onbekend team en een dubbele sleutel
- [x] 2.3 Verwerk afgelaste wedstrijden, tijd 00:00, storingen en lege antwoorden, en controleer met tests dat eerder opgehaalde wedstrijden behouden blijven
- [x] 2.4 Bouw het vergelijken bij opnieuw ophalen en controleer met tests dat verplaatste, afgelaste en verdwenen wedstrijden worden gemeld
- [x] 2.5 Haal het echte programma van 9 januari t/m 10 april 2027 op en controleer dat het aantal gelijk is aan `totalCount`

## 3. Ledenlijst en controle

- [x] 3.1 Bouw het inlezen van Excel, inclusief de optionele kolom Eerdere beurten, en controleer met verzonnen testbestanden een geldige lijst, een ontbrekende kolom en lege beginstanden
- [x] 3.2 Bouw de controles die fouten opleveren (dubbele leden, ontbrekende en ongeldige waarden) en controleer elk scenario uit `ledenlijst-controle` met een test
- [x] 3.3 Bouw de controles die waarschuwingen opleveren (bankspelers, gelijkende namen, teams zonder wedstrijden, te weinig inzetbare leden) en controleer elk scenario met een test
- [x] 3.4 Draai de controle op de echte `Ledenlijst.xlsx` en controleer dat een lid dat bij twee teams staat als fout wordt gemeld, of dat de lijst zonder fouten is

## 4. Regels en indeling

- [x] 4.1 Bouw het bepalen van de geldende regels per lid in drie lagen (team, Excel, eigen aanpassing) met herkomst, en controleer elk scenario over standaard, voorrang en terugzetten uit `indelingsregels` met een test
- [x] 4.2 Bouw de regelfunctie die per lid en plek de overtreden regels teruggeeft op basis van de geldende regels, en controleer elke regel uit `taakindeling` met een test, inclusief een lid met een eigen aanpassing
- [x] 4.3 Bouw de puntentelling met toeslagen en beginstand, en controleer met tests de uitkomsten 1, 1,5 en 2 punten
- [x] 4.4 Bouw de solver met zo min mogelijk open plekken en de vier prioriteiten in instelbare volgorde, en controleer met kleine voorbeelden dat de uitkomst gelijk is aan die van alle mogelijkheden uitproberen
- [x] 4.5 Voeg vastgezette toewijzingen, definitieve dagen, uitgezette prioriteiten en redenen voor open plekken toe, en controleer deze met tests, inclusief twee gelijke uitkomsten bij twee keer rekenen
- [x] 4.6 Reken de echte periode door met de beginwaarden en controleer dat er geen regels worden overtreden, dat de fluitplekken bij M22-1 op 9 januari open blijven en dat de berekening hooguit 2 minuten duurt

## 5. Opslag en bewerken

- [x] 5.1 Bouw de SQLite-opslag voor wedstrijden, leden, voorstellen, prioriteiten, teaminstellingen, aanpassingen per lid en instellingen, en controleer met tests dat alles er na een herstart nog staat en aanpassingen het opnieuw inlezen van de ledenlijst overleven
- [x] 5.2 Markeer na een regelwijziging de toewijzingen die niet meer voldoen en waarschuw voor aanpassingen zonder lid, en controleer met tests dat het voorstel en definitieve dagen verder gelijk blijven
- [x] 5.3 Bouw wijzigen, leegmaken, omwisselen, vastzetten, losmaken en ongedaan maken, en controleer met tests dat de punten na elke stap kloppen
- [x] 5.4 Bouw definitief maken, heropenen en doortellen naar een volgende periode, en controleer met tests dat taken nooit dubbel tellen

## 6. Interface

- [x] 6.1 Bouw het startscherm met periode, wedstrijden ophalen, ledenlijst kiezen en bevindingen, en controleer in de browser dat fouten het maken van een voorstel blokkeren
- [x] 6.2 Bouw het regelscherm met teaminstellingen en regels per lid, inclusief herkomst en terugzetten, en controleer in de browser dat een teamwijziging doorwerkt behalve bij leden met een eigen aanpassing
- [x] 6.3 Bouw het indelingsscherm per speeldag met waarschuwingen en puntenoverzicht, en controleer in de browser dat open plekken en afwijkingen duidelijk zichtbaar zijn
- [x] 6.4 Bouw de keuzelijst per plek met toegestane leden bovenaan en redenen bij de rest, en controleer in de browser het zelf invullen van een open plek
- [x] 6.5 Bouw het ordenen en uitzetten van prioriteiten, opnieuw indelen en vergelijken, en controleer in de browser dat het vorige voorstel behouden kan blijven
- [x] 6.6 Bouw definitief maken met bevestiging bij open plekken of afwijkingen, en controleer in de browser dat een definitieve dag vergrendeld is

## 7. Publicatie

- [x] 7.1 Ontwerp en bouw het SVG-overzicht per speeldag, en controleer met een dag van zes wedstrijden en lange namen dat alles leesbaar is
- [x] 7.2 Bouw verkorte namen en de weergave van open plekken, en controleer met tests dat namen uniek blijven en er geen punten of afwijkingen in de publicatie staan
- [x] 7.3 Bouw opslaan als PNG en PDF, en controleer dat de PNG minimaal 1080 beeldpunten breed is en de PDF één A4-pagina per speeldag heeft

## 8. Afronding

- [x] 8.1 Schrijf een `README.md` met installeren, starten en gebruik, en controleer dat de app met precies die stappen start en alleen op `127.0.0.1` bereikbaar is
- [x] 8.2 Doorloop de hele keten met echte gegevens, van ophalen tot publicatie, en controleer dat `git status` geen ledengegevens of publicaties toont
