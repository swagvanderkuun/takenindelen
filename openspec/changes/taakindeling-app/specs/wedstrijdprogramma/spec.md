# Spec Delta

## Purpose

Levert het actuele wedstrijdprogramma van de vereniging voor een gekozen periode, zodat taken op echte wedstrijden worden ingedeeld.

## ADDED Requirements

### Requirement: Wedstrijden ophalen voor een periode
Het systeem SHALL alle thuis- en uitwedstrijden van BV Lisse ophalen tussen een door de gebruiker gekozen begin- en einddatum, beide inbegrepen, met datum, aanvangstijd, eigen team, tegenstander, locatie, veld en status.

#### Scenario: Periode met wedstrijden
- **WHEN** de gebruiker de periode 9 januari t/m 10 april 2027 kiest en de wedstrijden ophaalt
- **THEN** toont het systeem alle wedstrijden van BV Lisse in die periode, met thuis- en uitwedstrijden herkenbaar gescheiden

#### Scenario: Einddatum voor begindatum
- **WHEN** de gebruiker een einddatum kiest die voor de begindatum ligt
- **THEN** haalt het systeem niets op en meldt het dat de periode ongeldig is

#### Scenario: Meer wedstrijden dan de bron per keer levert
- **WHEN** de bron de wedstrijden in meerdere delen aanlevert
- **THEN** toont het systeem het volledige aantal wedstrijden dat de bron opgeeft

### Requirement: Alleen thuiswedstrijden krijgen taken
Het systeem SHALL alleen voor geplande thuiswedstrijden taken aanmaken. Uitwedstrijden worden alleen gebruikt om te bepalen wanneer leden bezet zijn.

#### Scenario: Uitwedstrijd
- **WHEN** MSE-1 een uitwedstrijd speelt
- **THEN** krijgt die wedstrijd geen taken en gelden de leden van MSE-1 rond die wedstrijd als bezet

#### Scenario: Afgelaste wedstrijd
- **WHEN** een thuiswedstrijd is afgelast
- **THEN** krijgt die wedstrijd geen taken en maakt die niemand bezet

### Requirement: Teamnamen koppelen
Het systeem SHALL teamnamen uit het programma koppelen aan teams uit de ledenlijst, ook als de schrijfwijze verschilt, en niet te koppelen namen melden.

#### Scenario: Afwijkende schrijfwijze
- **WHEN** het programma "M16-1*" vermeldt en de ledenlijst "MU16-1"
- **THEN** behandelt het systeem deze als hetzelfde team

#### Scenario: Onbekend team
- **WHEN** het programma een eigen team bevat dat niet aan de ledenlijst te koppelen is
- **THEN** toont het systeem een waarschuwing met de naam van dat team

### Requirement: Onbekende aanvangstijd
Het systeem SHALL een wedstrijd met aanvangstijd 00:00 behandelen als een wedstrijd zonder bekende tijd, waarbij de spelers de hele dag bezet zijn.

#### Scenario: Uitwedstrijd zonder tijd
- **WHEN** M22-1 op een dag een uitwedstrijd heeft met aanvangstijd 00:00
- **THEN** worden leden van M22-1 die dag niet ingedeeld en is de onbekende tijd zichtbaar

#### Scenario: Thuiswedstrijd zonder tijd
- **WHEN** een thuiswedstrijd aanvangstijd 00:00 heeft
- **THEN** blijven de taken open met de melding dat de tijd nog niet bekend is

### Requirement: Bron niet beschikbaar
Het systeem SHALL bij een mislukte of onbegrijpelijke reactie van de bron een duidelijke melding tonen en de laatst opgehaalde wedstrijden behouden.

#### Scenario: Geen verbinding
- **WHEN** de bron niet bereikbaar is en er eerder wedstrijden zijn opgehaald
- **THEN** toont het systeem een melding en de eerder opgehaalde wedstrijden met het tijdstip van ophalen

### Requirement: Gewijzigde wedstrijden melden
Het systeem SHALL bij opnieuw ophalen melden welke al ingedeelde wedstrijden zijn verplaatst, afgelast of verdwenen, zonder bestaande toewijzingen stilzwijgend aan te passen.

#### Scenario: Wedstrijd verplaatst
- **WHEN** een ingedeelde wedstrijd bij het opnieuw ophalen een andere aanvangstijd heeft
- **THEN** toont het systeem de oude en de nieuwe tijd en de taken die daardoor niet meer aan de regels voldoen

### Requirement: Geen ledengegevens naar de bron
Het systeem MUST bij het ophalen van wedstrijden geen gegevens uit de ledenlijst of de indeling versturen.

#### Scenario: Wedstrijden ophalen met geladen ledenlijst
- **WHEN** een ledenlijst is ingelezen en de gebruiker wedstrijden ophaalt
- **THEN** bevat het verzoek aan de bron alleen vereniging, bond, periode en paginering
