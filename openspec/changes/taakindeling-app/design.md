# Design

## Context

Zie proposal.md voor de aanleiding. Er is nog geen code. De app draait bij één gebruiker op een Mac met macOS 12 (Intel) en Python 3.13.

Verkend op 28 december 2026:

- basketball.nl toont het programma via een widget van Foys. Die gebruikt `GET https://api.foys.io/competition/public-api/v1/matches`, zonder inlog, met de header `X-FederationID`. Zonder die header is het antwoord leeg (status 200, 0 wedstrijden).
- Parameters: `organisationId`, `startDate`, `endDate`, `skipCount`, `maxResultCount`, `sorting`. Het antwoord bevat `totalCount` en `items`.
- BV Lisse is organisatie `c227eecf-f471-4d93-9541-c7ef525d1523`, de bond is `52cfa65e-9782-4a81-ab35-e2f981fcb7a9`.
- Het seizoen telt 119 wedstrijden. Van 9 januari t/m 10 april 2027 zijn er 30 thuiswedstrijden op 6 dagen, op twee velden.
- De ledenlijst telt 67 regels. Er zijn 28 leden die mogen fluiten en ongeveer 30 die alleen tafelen.

## Goals / Non-Goals

**Goals:**
- Aantoonbaar optimale indeling volgens de gekozen volgorde, binnen 2 minuten voor een periode van ongeveer 30 thuiswedstrijden.
- Regels op één plek, zodat het voorstel, de handmatige controle en de uitleg nooit verschillen.
- Installeren met alleen `pip` in de bestaande `.venv`.

**Non-Goals:**
- Meerdere gebruikers, inloggen of hosting.
- Zelf nieuwe soorten regels bedenken. De gebruiker past de waarden van de bestaande regels aan.

## Decisions

### Python met Flask en gewone HTML/JavaScript
Een lokale server op `127.0.0.1` met een lichte browserinterface, zonder bouwstap. Alternatief was een JavaScript-framework, maar dat voegt bouwgereedschap toe zonder duidelijk voordeel voor één scherm met enkele weergaven.

### API in plaats van HTML uitlezen
De webpagina bevat zelf geen wedstrijden; de widget laadt ze via de API. Alternatief was een onzichtbare browser, maar die is zwaarder en breekbaarder. De koppeling zit in één module, die `totalCount` controleert, alle delen ophaalt en onverwachte antwoorden afkeurt. Een leeg antwoord terwijl er eerder wedstrijden waren, geldt als verdacht en overschrijft niets.

### Regels als één functie met redenen
Eén functie bepaalt voor lid, plek en programma welke regels worden overtreden, en geeft die als lijst redenen terug. De solver krijgt alleen combinaties zonder redenen. De keuzelijst en de markeringen gebruiken dezelfde functie. De functie leest de geldende regels van het lid en bevat zelf geen teamnamen. Leeftijdsvolgorde, wedstrijdduur (120 minuten), reistijd (90 minuten) en toeslagen staan in `config.toml`.

### Regels in drie lagen
Een geldende regel ontstaat door per regel de hoogste ingevulde laag te nemen: eigen aanpassing, dan Excel, dan team. Alleen afwijkingen worden per lid opgeslagen, zodat een gewijzigde teaminstelling direct doorwerkt en de herkomst altijd te tonen is. Alternatief was bij het inlezen alle regels per lid te kopiëren, maar dan bereikt een latere teamwijziging de leden niet meer.

`config.toml` bevat de beginwaarden van de teams. Zodra de gebruiker een teaminstelling wijzigt, staat die in de database en gaat zij voor op het bestand. Aanpassingen per lid hangen aan de genormaliseerde naam en overleven zo het opnieuw inlezen. "Bezet houden" is een lijst teams: standaard het eigen team, door Bankspeler uitgebreid met het tweede team.

### SCIP via OR-Tools, prioriteit voor prioriteit
De indeling is een toewijzingsprobleem met ja/nee-variabelen per toegestane combinatie van lid en plek. Per stap wordt één doel geoptimaliseerd en daarna als grens vastgezet voor de volgende stap:

1. zo min mogelijk open plekken (staat vast bovenaan);
2. daarna elke ingeschakelde prioriteit, in de volgorde van de gebruiker.

Dit volgt precies de eis dat een lagere prioriteit een hogere niet mag verslechteren. Eén gewogen som is eenvoudiger, maar maakt de volgorde onduidelijk.

SCIP zit in het OR-Tools-pakket. Op de echte gegevens bewijst het elke stap optimaal. CP-SAT (eerste keuze) vond herhaalbaar slechtere verdelingen of was alleen met wisselende uitkomsten goed; HiGHS vond binnen de limiet geen oplossing voor de eerlijke verdeling.

De doelen zijn:

| Prioriteit | Doel |
|---|---|
| Eén taak per dag | minste extra taken op dezelfde dag |
| Aansluitend | meeste taken met hooguit 60 minuten tussen taak en eigen thuiswedstrijd |
| Eerlijk verdelen | kleinste som van gekwadrateerde puntentotalen, inclusief beginstand |
| Voorkeurstaak | minste taken die afwijken van de voorkeur in de geldende regels van het lid |

Kwadraten maken hoge totalen extra duur, zodat uitschieters verdwijnen, ook als een groep als M22-1 noodgedwongen hoger uitkomt. Punten worden als gehele honderdsten gerekend. Een taak van X12-1 bij de eigen wedstrijd telt als aansluitend.

Voor herhaalbaarheid draait SCIP op één proces met een vaste startwaarde en een limiet op het aantal zoekknopen; de tijdslimiet is alleen een vangnet. Een stap die niet bewezen optimaal is, wordt in de app gemeld als "mogelijk niet optimaal".

### Teamnamen normaliseren
Uit de naam worden sterretjes, spaties en het geslachtsvoorvoegsel gehaald, waarna leeftijdsgroep en teamnummer overblijven: `M16-1*` en `MU16-1` worden allebei `16-1`, `MSE-1` blijft `SE-1`. Uitzonderingen kunnen in `config.toml`. Als twee eigen teams dezelfde sleutel krijgen, volgt een melding in plaats van een gok.

### Opslag in SQLite, buiten git
De gegevens staan in `data/taken.db`. SQLite bewaart wijzigingen als geheel, wat ongedaan maken en herstarten veilig maakt. `data/`, `publicaties/` en `*.xlsx` staan in `.gitignore`. Een lid heeft geen nummer, dus de genormaliseerde naam is de sleutel; daarom zijn dubbele namen een blokkerende fout. Tests gebruiken alleen verzonnen namen.

### Punten zonder dubbeltelling
De beginstand komt altijd uit de ledenlijst. Punten uit definitieve taken worden apart bijgehouden en opgeteld per wedstrijd-id. De app schrijft nooit terug naar Excel, zodat een taak niet via beide wegen kan meetellen.

### Publicatie als SVG
De server maakt per speeldag een SVG. De browser zet die om naar PNG en gebruikt "Bewaar als PDF" in het printvenster voor A4. Zo zijn er geen extra systeempakketten nodig. Alternatief was een onzichtbare Chrome, maar ondersteuning daarvan op macOS 12 is onzeker.

## Risks / Trade-offs

- [De API is niet gedocumenteerd en kan veranderen] → Eén module, controle van het antwoord, een bewaarde kopie van de laatste wedstrijden en een duidelijke melding.
- [M22-1 krijgt structureel meer punten, omdat alleen zij MSE-1 mogen fluiten] → Zichtbaar in het puntenoverzicht; de toeslag zorgt dat zij verder worden ontzien.
- [Wedstrijdduur en reistijd zijn schattingen] → Instelbaar, en handmatig afwijken kan altijd.
- [Een naamswijziging in de ledenlijst verbreekt de koppeling met eerdere taken] → De controle op gelijkende namen vergelijkt ook met eerder ingedeelde leden.
- [Publicaties bevatten namen van kinderen] → Verkorte namen als keuze, en de app plaatst zelf niets online.
