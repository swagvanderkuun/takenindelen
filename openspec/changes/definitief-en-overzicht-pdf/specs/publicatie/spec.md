# Spec Delta

## ADDED Requirements

### Requirement: Keuze uit twee soorten PDF
Het systeem SHALL voor de gekozen definitieve speeldagen twee soorten PDF aanbieden: per speelronde, met één pagina per speeldag, en een totaaloverzicht. Alle definitieve speeldagen zijn vooraf geselecteerd.

#### Scenario: Beide soorten beschikbaar
- **WHEN** er definitieve speeldagen zijn en de gebruiker het publicatiescherm opent
- **THEN** zijn alle definitieve dagen geselecteerd en kan de gebruiker beide soorten PDF openen

#### Scenario: Selectie beperken
- **WHEN** de gebruiker een speeldag uit de selectie haalt
- **THEN** staat die speeldag in geen van beide PDF's

### Requirement: Totaaloverzicht per wedstrijd
Het systeem SHALL in het totaaloverzicht alle thuiswedstrijden van de gekozen speeldagen tonen, gegroepeerd per datum en op volgorde van tijd, met tijd, veld, teams, scheidsrechters en tafelaars.

#### Scenario: Hele periode
- **WHEN** zes definitieve speeldagen met samen 30 thuiswedstrijden zijn gekozen
- **THEN** staan alle 30 wedstrijden met hun scheidsrechters en tafelaars in het deel per wedstrijd

#### Scenario: Open plek
- **WHEN** een wedstrijd een open plek heeft
- **THEN** staat bij die wedstrijd dat er nog iemand gezocht wordt

### Requirement: Totaaloverzicht per lid
Het systeem SHALL in hetzelfde totaaloverzicht per lid met een taak alle taken tonen op volgorde van datum en tijd, met datum, tijd, veld, wedstrijd en soort taak. Leden staan op alfabetische volgorde.

#### Scenario: Lid met meerdere taken
- **WHEN** een lid op twee speeldagen een taak heeft
- **THEN** staan beide taken onder de naam van dat lid, de eerste datum bovenaan

#### Scenario: Lid zonder taak
- **WHEN** een lid in de gekozen speeldagen geen taak heeft
- **THEN** komt dit lid niet voor in het deel per lid

#### Scenario: Beide delen kloppen met elkaar
- **WHEN** een totaaloverzicht is gemaakt
- **THEN** komt elke ingevulde taak precies één keer voor in het deel per wedstrijd en precies één keer in het deel per lid

### Requirement: Leesbaar over meerdere pagina's
Het systeem SHALL het totaaloverzicht op A4 opmaken, waarbij het deel per lid op een nieuwe pagina begint en een wedstrijd of de takenlijst van een lid niet over twee pagina's wordt gesplitst.

#### Scenario: Lang overzicht
- **WHEN** het overzicht meer dan één pagina per deel nodig heeft
- **THEN** staat elke wedstrijd en elk lid met alle taken volledig op één pagina

### Requirement: Zelfde naamweergave in het totaaloverzicht
Het systeem SHALL de keuze voor volledige of verkorte namen ook op het totaaloverzicht toepassen, waarbij een verkorte naam in het hele document hetzelfde lid aanduidt.

#### Scenario: Verkorte namen over meerdere dagen
- **WHEN** Jan Jansen en Jan Jacobs op verschillende speeldagen een taak hebben en verkorte namen zijn gekozen
- **THEN** zijn zij in het hele totaaloverzicht van elkaar te onderscheiden
