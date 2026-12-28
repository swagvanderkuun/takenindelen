# Proposal

## Why

Het indelen van scheidsrechters en tafelaars voor de thuiswedstrijden van BV Lisse is nu handwerk: wedstrijden overnemen, rekening houden met wie wanneer speelt en wie wat mag, en intussen de beurten eerlijk verdelen. Voor 9 januari t/m 10 april 2027 staan nog 30 thuiswedstrijden gepland (120 plekken), dus een lokale app die een onderbouwd voorstel doet, levert direct tijd op.

## What Changes

- Een lokale app die in de browser draait, in eerste instantie alleen voor BV Lisse.
- Wedstrijden van een gekozen periode worden opgehaald uit de openbare bron achter basketball.nl.
- De ledenlijst wordt ingelezen uit Excel, met een nieuwe optionele kolom "Eerdere beurten" als beginstand (leeg of afwezig telt als 0).
- De ledenlijst wordt gecontroleerd op merkwaardigheden, zoals een lid dat bij twee teams staat.
- Per lid gelden aanpasbare indelingsregels. De teaminstelling is de standaard; Bankspeler en Taken = Nee in de ledenlijst wijzigen die voor dat lid, en de gebruiker kan per lid zelf afwijken.
- De app stelt per thuiswedstrijd 2 scheidsrechters en 2 tafelaars voor, volgens deze regels en met een eerlijke verdeling van punten. Zwaardere taken geven meer punten.
- Een plek die niet volgens de regels te vullen is, blijft open met een waarschuwing.
- De gebruiker kan de prioriteiten ordenen en op basis daarvan een nieuwe indeling laten maken.
- Het voorstel is handmatig aan te passen en daarna definitief te maken.
- Een definitieve indeling wordt een verzorgd overzicht per speeldag, als afbeelding en als PDF.

Buiten deze wijziging: zaalleiding, meerdere verenigingen, online hosting, het versturen van berichten aan leden en het doorgeven van beschikbaarheid door leden.

## Capabilities

### New Capabilities
- `wedstrijdprogramma`: wedstrijden van de vereniging ophalen, verversen en koppelen aan teams.
- `ledenlijst`: leden, teams, bankspelers, taakplicht en eerdere beurten inlezen.
- `ledenlijst-controle`: merkwaardigheden in de ledenlijst opsporen en melden.
- `indelingsregels`: per team en per lid bepalen wie welke taken mag doen.
- `taakindeling`: een voorstel maken volgens de geldende regels en een eerlijke puntenverdeling.
- `taakindeling-prioriteiten`: prioriteiten ordenen en daarmee een nieuwe indeling maken.
- `indeling-bewerken`: het voorstel handmatig aanpassen en definitief maken.
- `publicatie`: een definitieve indeling als verzorgd overzicht uitvoeren.

### Modified Capabilities

Geen.

## Impact

- **Code**: nieuw project, er is nog geen bestaande code.
- **Externe bron**: de openbare Foys-API die de wedstrijdwidget op basketball.nl gebruikt. Deze is niet officieel gedocumenteerd en kan wijzigen.
- **Gegevens**: `Ledenlijst.xlsx` bevat persoonsgegevens, ook van kinderen. Leden- en indelingsgegevens blijven lokaal en buiten git.
- **Afhankelijkheden**: Python-pakketten voor de lokale webserver, het lezen van Excel en het berekenen van de indeling.
