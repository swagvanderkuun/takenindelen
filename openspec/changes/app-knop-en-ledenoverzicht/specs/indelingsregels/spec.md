# Spec Delta

## ADDED Requirements

### Requirement: Overzicht van alle leden
Het systeem SHALL op het tabblad Regels alle leden tonen, gegroepeerd per team van jong naar oud en daarbinnen op naam, met per lid of het taken doet, mag tafelen, waar het mag fluiten en welke voorkeur geldt.

#### Scenario: Alle leden bekijken
- **WHEN** de gebruiker het tabblad Regels opent
- **THEN** staan alle leden in het overzicht, ook leden die geen taken doen, met het totale aantal

#### Scenario: Nog geen leden
- **WHEN** er nog geen ledenlijst is ingelezen en geen lid is toegevoegd
- **THEN** meldt het overzicht dat er nog geen leden zijn

### Requirement: Overzicht van leden met uitzonderingen
Het systeem SHALL een weergave bieden met alleen de leden bij wie minstens één regel niet uit de teaminstelling komt, met per uitzondering de regel, de waarde en de herkomst.

#### Scenario: Uitzondering uit Excel
- **WHEN** een lid "Nee" heeft bij Taken of een team bij Bankspeler
- **THEN** staat dit lid in de weergave met die uitzondering en herkomst Excel

#### Scenario: Eigen aanpassing
- **WHEN** de gebruiker een regel van een lid aanpast
- **THEN** staat dit lid in de weergave met die regel en herkomst eigen aanpassing

#### Scenario: Aanpassing teruggezet
- **WHEN** de laatste uitzondering van een lid wordt teruggezet
- **THEN** staat dit lid niet meer in deze weergave en nog wel tussen alle leden

#### Scenario: Geen uitzonderingen
- **WHEN** voor geen enkel lid een uitzondering geldt
- **THEN** meldt de weergave dat er geen uitzonderingen zijn

### Requirement: Regels openen vanuit het overzicht
Het systeem SHALL de regels van een lid tonen en laten aanpassen als de gebruiker dat lid in een van beide weergaven kiest.

#### Scenario: Lid kiezen
- **WHEN** de gebruiker een lid in het overzicht kiest
- **THEN** verschijnen bij dat lid alle geldende regels met hun herkomst en zijn ze aan te passen
