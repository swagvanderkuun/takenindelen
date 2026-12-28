# Spec Delta

## Purpose

Leest uit een Excel-bestand wie er lid is, in welk team iemand speelt en wie taken doet, als basis voor de taakindeling.

## ADDED Requirements

### Requirement: Ledenlijst inlezen
Het systeem SHALL een Excel-bestand inlezen met de kolommen Naam, Team, Bankspeler en Taken en, indien aanwezig, Eerdere beurten. Het bronbestand blijft ongewijzigd.

#### Scenario: Geldige ledenlijst
- **WHEN** de gebruiker een ledenlijst met deze kolommen kiest
- **THEN** toont het systeem het aantal leden per team en hoeveel van hen taken doen

#### Scenario: Verplichte kolom ontbreekt
- **WHEN** de kolom Naam, Team, Bankspeler of Taken ontbreekt
- **THEN** wijst het systeem het bestand af en noemt het de ontbrekende kolom

#### Scenario: Bestand opnieuw inlezen
- **WHEN** de gebruiker een aangepaste ledenlijst opnieuw inleest
- **THEN** gebruikt het systeem de nieuwe gegevens en meldt het welke bestaande toewijzingen daardoor niet meer aan de regels voldoen

### Requirement: Kolom Taken als uitzondering
Het systeem SHALL de waarde "Nee" in de kolom Taken doorgeven als uitzondering op de standaardregels van dat lid. Bij "Ja" gelden de standaardregels van het team.

#### Scenario: Vrijgesteld lid
- **WHEN** een lid de waarde "Nee" heeft in de kolom Taken en er geen eigen aanpassing is
- **THEN** komt dit lid in geen enkel voorstel voor

### Requirement: Kolom Bankspeler als uitzondering
Het systeem SHALL een team in de kolom Bankspeler doorgeven als uitzondering op de standaardregels: het lid is ook bezet wanneer dat team speelt. De overige regels volgen uit het eigen team.

#### Scenario: Tweede team speelt
- **WHEN** een lid van MU16-1 bankspeler is bij MU18-1 en MU18-1 speelt
- **THEN** krijgt dit lid geen taak tijdens die wedstrijd

### Requirement: Eerdere beurten als beginstand
Het systeem SHALL de waarde in Eerdere beurten gebruiken als beginstand in punten. Een lege cel of een ontbrekende kolom telt als 0.

#### Scenario: Geen historie
- **WHEN** de kolom Eerdere beurten ontbreekt
- **THEN** begint ieder lid met 0 punten

#### Scenario: Wel historie
- **WHEN** een lid de waarde 3 heeft in Eerdere beurten
- **THEN** begint dit lid met 3 punten en krijgt het bij verder gelijke mogelijkheden minder nieuwe taken dan een teamgenoot met 0
