# Spec Delta

## Purpose

Bepaalt per lid welke taken iemand mag en moet doen, met teaminstellingen als standaard en ruimte voor uitzonderingen per lid.

## ADDED Requirements

### Requirement: Regels per lid
Het systeem SHALL voor elk lid de volgende geldende regels bepalen: taken doen, mogen tafelen, bij welke teams het lid mag fluiten, voorkeur voor fluiten of tafelen of geen voorkeur, mogen tafelen bij de eigen wedstrijd, en van welke teams de wedstrijden het lid bezet houden.

#### Scenario: Regels bekijken
- **WHEN** de gebruiker een lid opent
- **THEN** toont het systeem alle geldende regels van dat lid

### Requirement: Teaminstelling als standaard
Het systeem SHALL de regels van een lid standaard overnemen van de instelling van het eigen team.

#### Scenario: Lid zonder uitzonderingen
- **WHEN** een lid van M18-1 geen uitzondering in Excel en geen eigen aanpassing heeft
- **THEN** gelden voor dit lid precies de regels van M18-1

### Requirement: Beginwaarden van de teams
Het systeem SHALL beginnen met deze teaminstellingen: X12-1, X14-1 en M16-1 tafelen en fluiten niet; M18-1, M22-1 en MSE-1 mogen tafelen, hebben voorkeur voor fluiten en fluiten jongere teams; M22-1 mag daarnaast MSE-1 fluiten; alleen X12-1 mag bij de eigen wedstrijd tafelen. Alle teams doen taken.

#### Scenario: M18-1
- **WHEN** er nog niets is aangepast
- **THEN** mag M18-1 fluiten bij X12-1, X14-1 en M16-1 en niet bij M22-1 en MSE-1

#### Scenario: M22-1
- **WHEN** er nog niets is aangepast
- **THEN** mag M22-1 fluiten bij alle andere teams, ook bij MSE-1

### Requirement: Teaminstelling aanpassen
Het systeem SHALL de gebruiker elke teaminstelling laten wijzigen. De wijziging geldt voor alle leden van dat team voor wie die regel niet door Excel of een eigen aanpassing is bepaald.

#### Scenario: Teamregel wijzigen
- **WHEN** de gebruiker instelt dat M16-1 bij X12-1 mag fluiten
- **THEN** geldt dat voor alle leden van M16-1, behalve voor leden bij wie die regel zelf is aangepast

### Requirement: Uitzonderingen uit Excel
Het systeem SHALL de standaard van een lid wijzigen op basis van de ledenlijst: "Nee" bij Taken betekent dat het lid geen taken doet, en een team bij Bankspeler betekent dat ook wedstrijden van dat team het lid bezet houden.

#### Scenario: Geen taken
- **WHEN** een lid van M22-1 in de ledenlijst "Nee" heeft bij Taken
- **THEN** doet dit lid geen taken, terwijl de teaminstelling voor de andere leden blijft gelden

#### Scenario: Bankspeler
- **WHEN** een lid van M16-1 in de ledenlijst als bankspeler bij M18-1 staat
- **THEN** is dit lid bezet bij wedstrijden van M16-1 en M18-1, en blijven de overige regels die van M16-1

### Requirement: Aanpassing per lid
Het systeem SHALL de gebruiker elke regel per lid laten aanpassen. Een eigen aanpassing gaat voor op Excel, en Excel gaat voor op de teaminstelling.

#### Scenario: Eén lid mag fluiten
- **WHEN** de gebruiker instelt dat één lid van M16-1 bij X12-1 mag fluiten
- **THEN** mag alleen dit lid daar fluiten en verandert er niets voor de teamgenoten

#### Scenario: Uitzondering uit Excel opheffen
- **WHEN** een lid "Nee" heeft bij Taken en de gebruiker in de app instelt dat dit lid wel taken doet
- **THEN** kan het systeem dit lid indelen en blijft het Excel-bestand ongewijzigd

### Requirement: Herkomst van een regel
Het systeem SHALL bij elke geldende regel tonen of die van het team, uit Excel of uit een eigen aanpassing komt, en de gebruiker een eigen aanpassing laten terugzetten.

#### Scenario: Aanpassing terugzetten
- **WHEN** de gebruiker een eigen aanpassing terugzet
- **THEN** geldt weer de regel uit Excel of, als die er niet is, de teaminstelling

### Requirement: Aanpassingen blijven bewaard
Het systeem SHALL teaminstellingen en eigen aanpassingen bewaren bij het opnieuw starten van de app en bij het opnieuw inlezen van de ledenlijst.

#### Scenario: Nieuwe ledenlijst
- **WHEN** de gebruiker een nieuwe ledenlijst inleest waarin een lid met een eigen aanpassing nog voorkomt
- **THEN** blijft de aanpassing voor dit lid gelden

### Requirement: Gevolg voor een bestaand voorstel
Het systeem SHALL na een regelwijziging het bestaande voorstel laten staan en de toewijzingen markeren die niet meer aan de geldende regels voldoen. Definitieve speeldagen veranderen niet.

#### Scenario: Toewijzing voldoet niet meer
- **WHEN** een lid als scheidsrechter is voorgesteld en de gebruiker instelt dat dit lid niet meer mag fluiten
- **THEN** blijft de toewijzing staan met een markering totdat de gebruiker deze wijzigt of opnieuw laat indelen
