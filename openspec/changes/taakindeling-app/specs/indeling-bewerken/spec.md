# Spec Delta

## Purpose

Geeft de gebruiker het laatste woord over de indeling: aanpassen waar nodig en daarna vastleggen als definitief.

## ADDED Requirements

### Requirement: Toewijzing aanpassen
Het systeem SHALL de gebruiker op elke plek een ander lid laten kiezen, de plek laten leegmaken of twee plekken laten omwisselen, en de punten direct bijwerken.

#### Scenario: Ander lid kiezen
- **WHEN** de gebruiker op een plek een ander lid kiest
- **THEN** staat dat lid op die plek en zijn de punten van beide leden bijgewerkt

### Requirement: Geschikte leden tonen
Het systeem SHALL bij het kiezen eerst de leden tonen die volgens de regels mogen, met het laagste puntentotaal bovenaan, en daarna de overige leden met de reden waarom zij niet mogen.

#### Scenario: Keuzelijst
- **WHEN** de gebruiker een plek opent
- **THEN** staan toegestane leden bovenaan en staat bij de andere leden de reden, zoals "speelt zelf"

### Requirement: Afwijken van de regels
Het systeem SHALL toestaan dat de gebruiker een lid kiest dat volgens de regels niet mag, en die toewijzing zichtbaar markeren met de overtreden regel.

#### Scenario: Open plek zelf invullen
- **WHEN** de gebruiker een lid van M18-1 kiest om bij M22-1 te fluiten
- **THEN** wordt de keuze opgeslagen en gemarkeerd met de regel waarvan wordt afgeweken

### Requirement: Handmatige keuzes vastzetten
Het systeem SHALL een handmatig gekozen toewijzing automatisch vastzetten en de gebruiker elke toewijzing laten vastzetten of losmaken.

#### Scenario: Losmaken
- **WHEN** de gebruiker een vastgezette toewijzing losmaakt en opnieuw laat indelen
- **THEN** mag het systeem op die plek een ander lid voorstellen

### Requirement: Wijziging ongedaan maken
Het systeem SHALL de gebruiker handmatige wijzigingen stap voor stap ongedaan laten maken.

#### Scenario: Laatste wijziging terugdraaien
- **WHEN** de gebruiker na een wijziging "ongedaan maken" kiest
- **THEN** staat de vorige toewijzing er weer en kloppen de punten

### Requirement: Werk blijft bewaard
Het systeem SHALL het voorstel, de wijzigingen, de prioriteiten en de instellingen lokaal bewaren.

#### Scenario: App opnieuw starten
- **WHEN** de gebruiker de app afsluit en opnieuw start
- **THEN** staat de indeling er zoals die is achtergelaten

### Requirement: Definitief maken
Het systeem SHALL de gebruiker een of meer speeldagen definitief laten maken. Bij open plekken of afwijkingen van de regels toont het systeem deze eerst en vraagt het om bevestiging.

#### Scenario: Open plekken
- **WHEN** de gebruiker een speeldag met een open plek definitief maakt
- **THEN** toont het systeem de open plek en wordt de dag pas na bevestiging definitief

#### Scenario: Definitieve dag beschermd
- **WHEN** een speeldag definitief is
- **THEN** is die niet te wijzigen totdat de gebruiker de dag bewust heropent

### Requirement: Definitieve taken tellen door
Het systeem SHALL punten van definitieve taken meetellen bij een voorstel voor een volgende periode, zonder dezelfde taak dubbel te tellen.

#### Scenario: Volgende periode
- **WHEN** een lid in een definitieve periode 2 punten kreeg en er een volgende periode wordt ingedeeld
- **THEN** begint dit lid met de beginstand uit de ledenlijst plus 2 punten
