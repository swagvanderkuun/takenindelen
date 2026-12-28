# Spec Delta

## Purpose

Maakt van een definitieve indeling een aantrekkelijk en goed leesbaar overzicht dat de vereniging kan delen of ophangen.

## ADDED Requirements

### Requirement: Overzicht per speeldag
Het systeem SHALL voor elke definitieve speeldag een verzorgd overzicht maken met de datum, de locatie en per wedstrijd de tijd, het veld, de teams, de scheidsrechters en de tafelaars.

#### Scenario: Speeldag met zes wedstrijden
- **WHEN** een definitieve speeldag zes thuiswedstrijden heeft
- **THEN** staan alle zes op volgorde van tijd in één overzicht en zijn alle namen volledig leesbaar

#### Scenario: Open plek in het overzicht
- **WHEN** een definitieve wedstrijd nog een open plek heeft
- **THEN** staat op die plek duidelijk dat er nog iemand gezocht wordt

### Requirement: Alleen definitieve indelingen
Het systeem MUST alleen definitieve speeldagen als publicatie aanbieden.

#### Scenario: Speeldag nog in voorstel
- **WHEN** een speeldag nog niet definitief is
- **THEN** kan de gebruiker daarvan geen publicatie opslaan en ziet deze waarom

### Requirement: Opslaan als afbeelding en PDF
Het systeem SHALL een overzicht laten opslaan als afbeelding, geschikt voor bijvoorbeeld WhatsApp, en als PDF op A4-formaat.

#### Scenario: Afbeelding opslaan
- **WHEN** de gebruiker een overzicht als afbeelding opslaat
- **THEN** ontstaat een PNG-bestand van minimaal 1080 beeldpunten breed

#### Scenario: Meerdere speeldagen als PDF
- **WHEN** de gebruiker meerdere definitieve speeldagen als PDF opslaat
- **THEN** bevat het bestand één pagina per speeldag

### Requirement: Weergave van namen
Het systeem SHALL namen standaard volledig tonen en de gebruiker laten kiezen voor alleen de voornaam met de eerste letter van de achternaam.

#### Scenario: Verkorte namen
- **WHEN** de gebruiker verkorte namen kiest
- **THEN** staat er "Jan J." in plaats van "Jan Jansen"

#### Scenario: Verkorte naam niet uniek
- **WHEN** twee leden in hetzelfde overzicht dezelfde verkorte naam hebben
- **THEN** toont het systeem bij hen genoeg extra letters om ze te onderscheiden

### Requirement: Alleen noodzakelijke gegevens
Het systeem MUST in een publicatie geen punten, beginstand, vrijstellingen of regelafwijkingen tonen.

#### Scenario: Afwijking in de indeling
- **WHEN** een definitieve toewijzing van de regels afwijkt
- **THEN** is dat in de app zichtbaar maar niet in de publicatie

### Requirement: Publiceren doet de gebruiker zelf
Het systeem MUST publicaties alleen lokaal opslaan en niets automatisch online plaatsen of versturen.

#### Scenario: Overzicht opslaan
- **WHEN** de gebruiker een overzicht opslaat
- **THEN** staat het bestand alleen op de eigen computer
