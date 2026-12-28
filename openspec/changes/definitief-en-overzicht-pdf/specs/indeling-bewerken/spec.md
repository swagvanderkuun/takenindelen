# Spec Delta

## ADDED Requirements

### Requirement: Alles in één keer definitief maken
Het systeem SHALL één knop bieden die alle nog niet definitieve speeldagen in de gekozen periode definitief maakt. Er zijn geen aparte knoppen per speeldag om definitief te maken.

#### Scenario: Volledig voorstel
- **WHEN** het voorstel zes speeldagen zonder open plekken of afwijkingen heeft en de gebruiker op de knop klikt
- **THEN** zijn alle zes speeldagen definitief

#### Scenario: Deel al definitief
- **WHEN** een deel van de speeldagen al definitief is en de gebruiker op de knop klikt
- **THEN** worden de overige speeldagen definitief en veranderen de al definitieve dagen niet

#### Scenario: Niets meer te doen
- **WHEN** alle speeldagen definitief zijn
- **THEN** is de knop niet te gebruiken en is zichtbaar dat alles definitief is

### Requirement: Eén bevestiging voor alle aandachtspunten
Het systeem SHALL bij open plekken of afwijkingen alle aandachtspunten van alle betrokken speeldagen samen tonen en één keer om bevestiging vragen.

#### Scenario: Bevestigen
- **WHEN** er op twee speeldagen open plekken zijn en de gebruiker bevestigt
- **THEN** worden alle speeldagen definitief, met de open plekken als open

#### Scenario: Annuleren
- **WHEN** de gebruiker de bevestiging annuleert
- **THEN** wordt geen enkele speeldag definitief

### Requirement: Speeldag los heropenen
Het systeem SHALL de gebruiker één definitieve speeldag laten heropenen zonder de andere dagen te wijzigen.

#### Scenario: Eén dag corrigeren
- **WHEN** alle speeldagen definitief zijn en de gebruiker er één heropent, aanpast en opnieuw op de knop klikt
- **THEN** is de aangepaste dag weer definitief en zijn de andere dagen ongewijzigd
