# Spec Delta

## ADDED Requirements

### Requirement: Lid toevoegen in de app
Het systeem SHALL de gebruiker op het tabblad Regels een lid laten toevoegen met naam, team, eventueel een team als bankspeler, wel of geen taken, en eerdere beurten. Standaard doet het lid taken en zijn de eerdere beurten 0. Het Excel-bestand blijft ongewijzigd.

#### Scenario: Lid toegevoegd
- **WHEN** de gebruiker een naam en team invult en het lid toevoegt
- **THEN** staat het lid in het overzicht met de regels van dat team en telt het mee bij een volgend voorstel

#### Scenario: Bestaand voorstel
- **WHEN** er al een voorstel is en de gebruiker een lid toevoegt
- **THEN** blijft het voorstel gelijk en is het nieuwe lid te kiezen bij handmatig wijzigen

#### Scenario: Uitzondering bij toevoegen
- **WHEN** de gebruiker een lid toevoegt dat geen taken doet of bankspeler is
- **THEN** geldt dit als uitzondering met als herkomst dat het in de app is toegevoegd

### Requirement: Invoer van een toegevoegd lid controleren
Het systeem MUST een lid weigeren zonder naam, met een onbekend team, met het eigen team als bankspelerteam, met een ongeldige waarde voor eerdere beurten of met een naam die al voorkomt, ongeacht hoofdletters en extra spaties.

#### Scenario: Naam bestaat al
- **WHEN** de gebruiker een naam toevoegt die al in de ledenlijst staat
- **THEN** voegt het systeem niets toe, meldt het bij welk team die naam al staat en blijft de invoer staan

#### Scenario: Sterk gelijkende naam
- **WHEN** de toegevoegde naam sterk lijkt op die van een ander lid
- **THEN** voegt het systeem het lid toe en geeft het de bestaande waarschuwing voor gelijkende namen

### Requirement: Toegevoegde leden blijven bewaard
Het systeem SHALL toegevoegde leden bewaren bij opnieuw starten en bij het opnieuw inlezen van de ledenlijst, en in het overzicht herkenbaar maken dat zij in de app zijn toegevoegd.

#### Scenario: Nieuwe ledenlijst zonder dit lid
- **WHEN** de gebruiker een ledenlijst inleest waarin een toegevoegd lid niet voorkomt
- **THEN** blijft het toegevoegde lid bestaan

#### Scenario: Lid staat nu ook in Excel
- **WHEN** de gebruiker een ledenlijst inleest waarin een toegevoegd lid wel voorkomt
- **THEN** gelden de gegevens uit Excel, vervalt het toegevoegde lid zonder dubbel te tellen en meldt het systeem dit

### Requirement: Toegevoegd lid verwijderen
Het systeem SHALL een in de app toegevoegd lid na bevestiging laten verwijderen, samen met de eigen aanpassingen van dat lid. Leden uit Excel zijn niet in de app te verwijderen.

#### Scenario: Verwijderen
- **WHEN** de gebruiker een toegevoegd lid verwijdert en dit bevestigt
- **THEN** staat het lid niet meer in het overzicht en krijgt het geen nieuwe taken

#### Scenario: Lid is al ingedeeld
- **WHEN** het verwijderde lid in het huidige voorstel staat
- **THEN** blijft de toewijzing staan met de markering dat het lid niet meer in de ledenlijst staat, en veranderen definitieve speeldagen niet
