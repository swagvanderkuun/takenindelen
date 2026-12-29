# Design

## Context

Zie proposal.md voor de aanleiding.

- Het document `wedstrijden` in de database bevat de lijst van basketball.nl en wordt bij ophalen vervangen. `Dienst._wedstrijden()` levert die lijst aan alle onderdelen; `_wijzigingen()` vergelijkt oud en nieuw om verplaatsingen te melden.
- `regels.punten()` is de enige plek waar punten ontstaan, met basis, "speciaal komen" en "ouder team". De solver, het overzicht en de weergave gebruiken die functie. De waarden komen uit `[punten]` in `config.toml`.
- `regels.aansluitend()` bestaat al en gebruikt `aansluitend_minuten`.
- Een definitieve dag bewaart een kopie van de wedstrijden en de punten. Latere wijzigingen raken die dag dus niet.
- Een voorstel op de echte gegevens duurt ongeveer 100 seconden, tegen een eis van 2 minuten.

## Goals / Non-Goals

**Goals:**
- Aanpassingen en ophalen zitten elkaar niet in de weg: de gegevens van de bron blijven onaangetast bewaard.
- Zonder aanpassingen geeft de app exact hetzelfde voorstel als nu.

**Non-Goals:**
- De grens voor "aansluitend" instelbaar maken in de app; die blijft in `config.toml`.

## Decisions

### Aanpassingen als laag over de bron
Een apart document bewaart per wedstrijd-id de nieuwe datum en tijd, plus de datum en tijd van de bron op het moment van aanpassen. `_wedstrijden()` legt die laag over de lijst; `_wijzigingen()` blijft de ruwe lijsten vergelijken. Alternatief was de lijst zelf wijzigen, maar dan gaat elke aanpassing bij ophalen verloren en is de oorspronkelijke waarde weg.

Bij ophalen zijn er drie gevallen: de bron is gelijk aan de aanpassing (aanpassing vervalt), de bron is gelijk aan de bewaarde bronwaarde (niets te melden) of de bron is iets anders (melding, de aanpassing blijft). De melding verdwijnt pas als de gebruiker terugzet of opnieuw aanpast.

De aanpassing geldt alleen zolang de wedstrijd in de opgehaalde lijst staat. Bij een andere periode blijft zij bewaard en geldt zij weer zodra de wedstrijd terugkomt. Valt de aangepaste datum buiten de nieuwe periode, dan telt de wedstrijd niet mee en meldt de app dat.

### Alleen binnen de opgehaalde periode
Buiten die periode kent de app de andere wedstrijden niet en kan zij dus niet bepalen wie bezet is. Weigeren met uitleg is veiliger dan een indeling die ongemerkt niet klopt.

### Definitieve dagen eerst heropenen
Een definitieve dag kan al gepubliceerd zijn. Een wedstrijd eraf halen of erbij zetten zou de app en de publicatie laten verschillen. Dit volgt de bestaande regel dat een definitieve dag niet te bewerken is.

### Aanpassen op het tabblad Gegevens
De bestaande tabel "Alle wedstrijden" krijgt per rij een knop om datum en tijd in die rij te wijzigen. Aangepaste wedstrijden staan ook los boven de tabel, zodat ze zichtbaar blijven als de tabel is ingeklapt.

### Vijf vaste zwaartes per situatie
Rijen: geen eigen thuiswedstrijd, niet aansluitend, ouder team. Kolommen: fluiten en tafelen. De gebruiker kiest 1, 1,5, 2, 2,5 of 3; een gewone taak is vast 1. Intern telt elke geldende situatie "zwaarte min 1" op bij de basis, met een maximum van 3. "Geen thuiswedstrijd" en "niet aansluitend" sluiten elkaar uit.

Vrije waarden in stappen van 0,25 met een instelbare basis zijn geprobeerd en weer losgelaten: ze maakten het instellen ingewikkeld en de berekening veel zwaarder (tientallen in plaats van honderden zoekstappen per minuut).

`config.toml` houdt de beginwaarden en de database de keuze van de gebruiker. `punten()` krijgt de geldende zwaarte mee via het programma, zodat de solver, het scherm en de puntentelling dezelfde waarden gebruiken.

### Voorstel als verouderd markeren
Het voorstel bewaart nu al de gebruikte prioriteiten om "verouderd" te tonen. De gebruikte zwaarte en de aangepaste wedstrijdtijden komen daarbij. Voorstellen van vóór deze wijziging hebben die gegevens niet en gelden als gemaakt met de beginwaarden, zonder aangepaste wedstrijden.

## Risks / Trade-offs

- [Andere zwaarten maken de berekening trager dan 2 minuten] → Meten op de echte periode met de beginwaarden en met ten minste drie andere instellingen, waaronder de zwaarste.

### Vast stoppunt voor het rekenen
Met andere zwaartes wordt de stap "eerlijk verdelen" niet binnen de tijdslimiet bewezen, waardoor de uitkomst van de snelheid van de computer afhing. Elke stap stopt daarom na 300 zoekknopen (`tijden.max_knopen`, was 2000); de tijdslimiet (120 s per stap) is alleen een vangnet. Gemeten op de echte periode: 63 tot 108 s, dezelfde instelling twee keer geeft hetzelfde voorstel en de beginwaarden geven hetzelfde voorstel als voorheen. Gevolg: de app meldt ook bij de beginwaarden "mogelijk niet optimaal"; het verschil met de ondergrens is 0,4 tot 1,6%. Op een erg trage computer kan het rekenen langer dan 2 minuten duren.
- [De zwaarte lijkt weinig te doen, omdat eerlijk verdelen standaard op plaats 3 staat] → Uitleg bij de tabel; de gebruiker kan de prioriteit hoger zetten.
- [Een aangepaste wedstrijd blijft afwijken nadat basketball.nl is bijgewerkt] → Duidelijke melding met beide waarden en een knop om terug te zetten.
- [Punten van vóór en na een zwaartewijziging worden bij elkaar opgeteld] → Bewust: definitieve taken houden de waarde die toen gold.
