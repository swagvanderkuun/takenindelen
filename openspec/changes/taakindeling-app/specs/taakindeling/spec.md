# Spec Delta

## Purpose

Doet per thuiswedstrijd een voorstel voor scheidsrechters en tafelaars dat aan de verenigingsregels voldoet en de belasting eerlijk over de leden verdeelt.

## ADDED Requirements

### Requirement: Taken per thuiswedstrijd
Het systeem SHALL voor elke geplande thuiswedstrijd in de periode twee plekken voor scheidsrechters en twee plekken voor tafelaars aanmaken en voor elke plek één lid voorstellen.

#### Scenario: Volledig gevulde wedstrijd
- **WHEN** er voor een thuiswedstrijd genoeg toegestane leden zijn
- **THEN** bevat het voorstel twee verschillende scheidsrechters en twee verschillende tafelaars, samen vier verschillende leden

### Requirement: Alleen toegestane taken
Het systeem MUST een lid alleen een taak voorstellen die het volgens zijn geldende regels mag doen, zoals vastgelegd in `indelingsregels`.

#### Scenario: Jeugdlid met standaardregels
- **WHEN** voor een lid van X14-1 de beginwaarden van het team gelden
- **THEN** stelt het systeem dit lid nooit voor als scheidsrechter

#### Scenario: Lid zonder taken
- **WHEN** voor een lid geldt dat het geen taken doet
- **THEN** komt dit lid in geen enkel voorstel voor

### Requirement: Fluiten bij toegestane teams
Het systeem MUST een lid alleen als scheidsrechter voorstellen bij teams die het volgens zijn geldende regels mag fluiten.

#### Scenario: M18-1 bij een ouder team
- **WHEN** M22-1 of MSE-1 thuis speelt en voor M18-1 de beginwaarden gelden
- **THEN** stelt het systeem geen leden van M18-1 voor als scheidsrechter

#### Scenario: M22-1 bij de senioren
- **WHEN** MSE-1 thuis speelt en voor M22-1 de beginwaarden gelden
- **THEN** mogen leden van M22-1 als scheidsrechter worden voorgesteld

#### Scenario: Aangepaste regel
- **WHEN** één lid van M16-1 door een eigen aanpassing bij X12-1 mag fluiten
- **THEN** mag het systeem dit lid daar als scheidsrechter voorstellen en de teamgenoten niet

### Requirement: Niet bezet tijdens de taak
Het systeem MUST geen lid voorstellen voor een taak die overlapt met een andere taak van dat lid of met een wedstrijd van een team dat het lid volgens zijn geldende regels bezet houdt. Tafelen bij de eigen wedstrijd is hierop de enige uitzondering.

#### Scenario: Gelijktijdige wedstrijden
- **WHEN** MSE-1 en M18-1 op hetzelfde tijdstip thuis spelen
- **THEN** krijgen leden van beide teams op dat tijdstip geen taak

#### Scenario: Aansluitende wedstrijden
- **WHEN** een wedstrijd van 15:00 volgens de ingestelde wedstrijdduur om 17:00 eindigt
- **THEN** mag een speler van die wedstrijd een taak krijgen bij de wedstrijd van 17:00

### Requirement: Reistijd bij uitwedstrijden
Het systeem SHALL leden rond een uitwedstrijd ook gedurende een instelbare reistijd ervoor en erna als bezet beschouwen, standaard 90 minuten.

#### Scenario: Uitwedstrijd kort na een thuistaak
- **WHEN** MSE-1 om 18:30 een uitwedstrijd speelt en M22-1 om 17:00 thuis speelt
- **THEN** stelt het systeem geen leden van MSE-1 voor bij de wedstrijd van M22-1

### Requirement: Tafelen bij de eigen wedstrijd
Het systeem SHALL een lid alleen bij de eigen thuiswedstrijd laten tafelen als dat volgens zijn geldende regels mag. Standaard geldt dat alleen voor X12-1.

#### Scenario: Eigen wedstrijd van X12-1
- **WHEN** X12-1 thuis speelt
- **THEN** mogen leden van X12-1 bij die wedstrijd als tafelaar worden voorgesteld

#### Scenario: Eigen wedstrijd van een ander team
- **WHEN** X14-1 thuis speelt en de beginwaarden gelden
- **THEN** stelt het systeem geen leden van X14-1 voor bij die wedstrijd

### Requirement: Open plek met waarschuwing
Het systeem SHALL een plek openlaten als geen enkel lid die volgens de regels kan vullen, met een waarschuwing die de reden noemt. Het systeem laat nooit meer plekken open dan nodig.

#### Scenario: Geen toegestane scheidsrechter
- **WHEN** M22-1 op 9 januari 2027 om 17:00 thuis speelt en MSE-1 om 18:30 uit speelt
- **THEN** blijven beide scheidsrechtersplekken bij die wedstrijd open, met als reden dat alleen MSE-1 mag fluiten en dat team bezet is

### Requirement: Punten per taak
Het systeem SHALL elke toegewezen taak waarderen met 1 punt, plus een toeslag als het lid die dag geen eigen thuiswedstrijd heeft, plus een toeslag voor het fluiten van een ouder team dan het eigen team. De volgorde van jong naar oud is X12-1, X14-1, M16-1, M18-1, M22-1, MSE-1. Beide toeslagen zijn standaard 0,5 punt, tellen op en zijn instelbaar.

#### Scenario: Gewone taak
- **WHEN** een lid tafelt op een dag met een eigen thuiswedstrijd
- **THEN** krijgt het lid 1 punt

#### Scenario: Speciaal komen en een ouder team fluiten
- **WHEN** een lid van M22-1 op een dag zonder eigen thuiswedstrijd bij MSE-1 fluit
- **THEN** krijgt het lid 2 punten

### Requirement: Eerlijke verdeling op punten
Het systeem SHALL de punten, inclusief de beginstand en eerdere definitieve taken buiten de gekozen periode, zo gelijk mogelijk verdelen over de leden die taken doen.

#### Scenario: Lager puntentotaal gaat voor
- **WHEN** twee teamgenoten dezelfde plek evengoed kunnen vullen en de een 1 punt heeft en de ander 2
- **THEN** stelt het systeem het lid met 1 punt voor

#### Scenario: Zware taak telt door
- **WHEN** een lid een taak met toeslag heeft gekregen
- **THEN** heeft dit lid een lagere voorrang voor volgende taken dan een teamgenoot met evenveel gewone taken

### Requirement: Uitleg bij het voorstel
Het systeem SHALL per lid het aantal fluit- en tafeltaken, de beginstand en het puntentotaal tonen, en per taak de opbouw van de punten.

#### Scenario: Puntenoverzicht
- **WHEN** een voorstel is gemaakt
- **THEN** ziet de gebruiker per team alle leden die taken doen met hun taken en punten

### Requirement: Herhaalbaar voorstel
Het systeem SHALL bij dezelfde wedstrijden, ledenlijst, instellingen en prioriteiten hetzelfde voorstel geven.

#### Scenario: Twee keer berekenen
- **WHEN** de gebruiker zonder wijzigingen twee keer een voorstel laat maken
- **THEN** zijn beide voorstellen gelijk
