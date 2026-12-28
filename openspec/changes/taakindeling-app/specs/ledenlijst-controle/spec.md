# Spec Delta

## Purpose

Spoort merkwaardigheden in de ledenlijst op voordat er wordt ingedeeld, zodat fouten in de lijst niet ongemerkt tot een verkeerde taakindeling leiden.

## ADDED Requirements

### Requirement: Automatische controle na inlezen
Het systeem SHALL iedere ingelezen ledenlijst direct controleren en elke bevinding tonen met regelnummer, naam, een uitleg en de ernst: fout of waarschuwing.

#### Scenario: Lijst met bevindingen
- **WHEN** een ledenlijst met merkwaardigheden wordt ingelezen
- **THEN** toont het systeem alle bevindingen tegelijk, met de fouten bovenaan

#### Scenario: Lijst zonder bevindingen
- **WHEN** een ledenlijst geen merkwaardigheden bevat
- **THEN** meldt het systeem dat er niets bijzonders is gevonden

### Requirement: Fouten blokkeren een voorstel
Het systeem MUST geen voorstel maken zolang de ledenlijst fouten bevat. Waarschuwingen blokkeren niet.

#### Scenario: Openstaande fout
- **WHEN** de ledenlijst een fout bevat en de gebruiker een voorstel vraagt
- **THEN** maakt het systeem geen voorstel en verwijst het naar de op te lossen regels

#### Scenario: Alleen waarschuwingen
- **WHEN** de ledenlijst alleen waarschuwingen bevat
- **THEN** kan de gebruiker een voorstel laten maken

### Requirement: Dubbele leden
Het systeem SHALL een naam die op meer dan één regel staat als fout melden, met alle regels en teams, ongeacht hoofdletters en extra spaties.

#### Scenario: Lid bij twee teams
- **WHEN** dezelfde naam bij XU14-1 en bij MU16-1 staat
- **THEN** meldt het systeem een fout met beide regelnummers en beide teams

#### Scenario: Zelfde naam met andere spaties
- **WHEN** een naam twee keer voorkomt en alleen verschilt in hoofdletters of spaties
- **THEN** meldt het systeem dit als dubbel lid

### Requirement: Ontbrekende of ongeldige gegevens
Het systeem SHALL een fout melden bij een ontbrekende naam, een ontbrekend team, een waarde in Taken anders dan Ja of Nee, en een waarde in Eerdere beurten die geen getal van 0 of hoger is.

#### Scenario: Leeg veld Taken
- **WHEN** bij een lid de kolom Taken leeg is
- **THEN** meldt het systeem een fout voor die regel

#### Scenario: Negatieve beginstand
- **WHEN** bij een lid in Eerdere beurten de waarde -1 staat
- **THEN** meldt het systeem een fout voor die regel

### Requirement: Opvallende bankspelers
Het systeem SHALL een waarschuwing geven als een bankspeler het eigen team als tweede team heeft, bij een jonger team op de bank zit, of bij een team hoort dat niet in de ledenlijst voorkomt.

#### Scenario: Bankspeler bij eigen team
- **WHEN** een lid van MU18-1 als bankspeler bij MU18-1 staat
- **THEN** geeft het systeem een waarschuwing

#### Scenario: Bankspeler bij jonger team
- **WHEN** een lid van MU18-1 als bankspeler bij MU16-1 staat
- **THEN** geeft het systeem een waarschuwing

### Requirement: Sterk gelijkende namen
Het systeem SHALL een waarschuwing geven bij twee verschillende namen die zo weinig verschillen dat een typefout waarschijnlijk is.

#### Scenario: Mogelijke typefout
- **WHEN** de namen "Jan Jansen" en "Jan Janssen" allebei voorkomen
- **THEN** geeft het systeem een waarschuwing met beide regels

### Requirement: Teams vergelijken met het programma
Het systeem SHALL een waarschuwing geven voor teams in de ledenlijst zonder wedstrijden in de gekozen periode en voor onbekende teamnamen.

#### Scenario: Team zonder wedstrijden
- **WHEN** wedstrijden zijn opgehaald en een team uit de ledenlijst daarin niet voorkomt
- **THEN** geeft het systeem een waarschuwing met de naam van dat team

### Requirement: Te weinig inzetbare leden
Het systeem SHALL een waarschuwing geven als een team minder dan twee leden heeft die volgens hun geldende regels taken doen.

#### Scenario: Team bijna volledig vrijgesteld
- **WHEN** in een team maar één lid de waarde "Ja" heeft in de kolom Taken
- **THEN** geeft het systeem een waarschuwing voor dat team

### Requirement: Aanpassing zonder lid
Het systeem SHALL een waarschuwing geven als er een eigen aanpassing bestaat voor een lid dat niet in de ingelezen ledenlijst voorkomt, en die aanpassing bewaren totdat de gebruiker haar verwijdert.

#### Scenario: Lid ontbreekt
- **WHEN** een lid met een eigen aanpassing niet meer in de nieuwe ledenlijst staat
- **THEN** geeft het systeem een waarschuwing met de naam en de bewaarde aanpassing
