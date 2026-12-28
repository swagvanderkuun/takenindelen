# Spec Delta

## Purpose

Laat de gebruiker de app op Mac en Windows starten, opnieuw openen en afsluiten met een pictogram, zonder een terminal te gebruiken.

## ADDED Requirements

### Requirement: Mac en Windows
Het systeem SHALL op macOS 12 en nieuwer en op Windows 10 en 11 (64-bits Intel/AMD) dezelfde functies bieden, van gegevens inlezen tot publiceren.

#### Scenario: Zelfde invoer op beide systemen
- **WHEN** dezelfde ledenlijst, wedstrijden en instellingen op een Mac en op Windows worden gebruikt
- **THEN** zijn de regels, bevindingen en overzichten gelijk en voldoet het voorstel op beide systemen aan dezelfde regels

#### Scenario: Namen met bijzondere tekens
- **WHEN** een ledenlijst namen met accenten bevat
- **THEN** staan die op beide systemen goed in de app en in de publicaties

### Requirement: Starten met een klik
Het systeem SHALL een pictogram met eigen naam bieden dat bij openen de lokale app start en deze in de standaardbrowser toont zodra zij bereikbaar is, zonder een terminalvenster te openen.

#### Scenario: Eerste klik
- **WHEN** de app niet draait en de gebruiker het pictogram opent
- **THEN** opent de browser met de werkende app en verschijnt er geen terminalvenster

#### Scenario: Zelfde gegevens
- **WHEN** de gebruiker eerder via de terminal heeft gewerkt en de app nu met het pictogram start
- **THEN** staan dezelfde leden, regels en indeling in de app

### Requirement: Eenmalige installatie
Het systeem SHALL met één opdracht, gelijk op beide systemen, het pictogram installeren. Opnieuw installeren vervangt alleen wat eerder door deze app is geplaatst. Beheerdersrechten zijn niet nodig.

#### Scenario: Installeren op een Mac
- **WHEN** de gebruiker de installatieopdracht op een Mac uitvoert
- **THEN** staat Takenindeling in Launchpad en is zij naar het Dock te slepen

#### Scenario: Installeren op Windows
- **WHEN** de gebruiker de installatieopdracht op Windows uitvoert
- **THEN** staat Takenindeling op het bureaublad en in het Startmenu

#### Scenario: Iets anders met dezelfde naam
- **WHEN** op de installatieplek al iets anders met die naam staat
- **THEN** laat de installatie dat ongemoeid en meldt zij dit

### Requirement: Installeren met een dubbelklik
Het systeem SHALL in de hoofdmap voor Mac en voor Windows een bestand bieden dat met een dubbelklik alles installeert: de omgeving, de onderdelen en het pictogram. Het wist geen bestaande mappen of gegevens.

#### Scenario: Eerste installatie
- **WHEN** Python 3.13 aanwezig is en de gebruiker dubbelklikt op het installatiebestand
- **THEN** staat daarna het pictogram klaar, zonder dat de gebruiker een opdracht hoeft te typen

#### Scenario: Python ontbreekt
- **WHEN** Python 3.13 niet aanwezig is
- **THEN** legt het venster uit wat er ontbreekt, opent het de downloadpagina en wijzigt het niets

#### Scenario: Omgeving van een andere computer
- **WHEN** de map een omgeving bevat die hier niet werkt
- **THEN** zet de installatie die opzij en maakt een nieuwe

### Requirement: App draait al
Het systeem SHALL bij het openen van het pictogram geen tweede exemplaar starten als de app al draait, maar de draaiende app in de browser tonen.

#### Scenario: Tabblad gesloten
- **WHEN** de gebruiker het browsertabblad heeft gesloten en het pictogram opnieuw opent
- **THEN** opent de browser de app die nog draait

#### Scenario: Gestart via de terminal
- **WHEN** de app al via de terminal draait en de gebruiker het pictogram opent
- **THEN** opent de browser die app

### Requirement: Zichtbaar dat de app draait
Het systeem SHALL zolang de app via het pictogram draait zichtbaar zijn in het Dock of de taakbalk, met een manier om de browser opnieuw te openen en de app af te sluiten.

#### Scenario: Venster op Windows
- **WHEN** de app op Windows via het pictogram draait
- **THEN** staat er een klein venster in de taakbalk met de knoppen Openen en Afsluiten

#### Scenario: Dock op de Mac
- **WHEN** de app op een Mac via het pictogram draait
- **THEN** staat Takenindeling als actieve app in het Dock

### Requirement: Afsluiten
Het systeem SHALL de lokale app stoppen als de gebruiker haar via het Dock, Cmd+Q of het venster afsluit, of als dat onderdeel onverwacht stopt. Een app die via de terminal is gestart blijft draaien. Opgeslagen gegevens blijven behouden.

#### Scenario: Gewoon afsluiten
- **WHEN** de gebruiker de app op de Mac via het Dock of met Cmd+Q afsluit, of op Windows het venster sluit
- **THEN** is de lokale app binnen 5 seconden niet meer bereikbaar

#### Scenario: Geforceerd stoppen
- **WHEN** de app geforceerd wordt gestopt
- **THEN** is de lokale app binnen 5 seconden niet meer bereikbaar

#### Scenario: Via de terminal gestart
- **WHEN** de app via de terminal draait en de gebruiker het pictogram opent en daarna afsluit
- **THEN** blijft de app in de terminal draaien

### Requirement: Duidelijke melding als starten mislukt
Het systeem SHALL in een venster uitleggen wat er mis is als de lokale app niet kan starten.

#### Scenario: Poort in gebruik
- **WHEN** een ander programma de poort van de app gebruikt
- **THEN** verschijnt een melding dat de poort bezet is en opent de browser dat andere programma niet

#### Scenario: Projectmap verplaatst
- **WHEN** de projectmap is verplaatst of verwijderd en de gebruiker het pictogram opent
- **THEN** start de app niet en verschijnt een melding, op de Mac met de uitleg dat opnieuw installeren nodig is
