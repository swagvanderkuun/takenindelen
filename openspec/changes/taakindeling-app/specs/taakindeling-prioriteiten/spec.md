# Spec Delta

## Purpose

Laat de gebruiker bepalen welke wensen het zwaarst wegen bij het indelen en maakt op basis van die volgorde een nieuwe taakindeling.

## ADDED Requirements

### Requirement: Prioriteiten ordenen
Het systeem SHALL de volgende prioriteiten als geordende lijst tonen en de gebruiker de volgorde laten wijzigen: hooguit één taak per lid per dag, een taak aansluitend op de eigen thuiswedstrijd, punten eerlijk verdelen, en de voorkeur voor fluiten of tafelen per lid volgen.

#### Scenario: Standaardvolgorde
- **WHEN** de gebruiker nog niets heeft aangepast
- **THEN** staan de prioriteiten in de hierboven genoemde volgorde, met hooguit één taak per lid per dag bovenaan

#### Scenario: Volgorde wijzigen
- **WHEN** de gebruiker "aansluitend op de eigen thuiswedstrijd" bovenaan zet
- **THEN** toont het systeem de nieuwe volgorde en bewaart het die voor een volgende keer

### Requirement: Volgorde is bepalend
Het systeem SHALL een hogere prioriteit altijd voor laten gaan: een lagere prioriteit mag het resultaat van een hogere niet verslechteren.

#### Scenario: Eerlijk boven aansluitend
- **WHEN** eerlijk verdelen boven aansluitend staat en beide botsen
- **THEN** kiest het systeem de eerlijkste verdeling, ook als iemand daardoor speciaal moet komen

#### Scenario: Aansluitend boven eerlijk
- **WHEN** aansluitend boven eerlijk verdelen staat en beide botsen
- **THEN** kiest het systeem de meeste aansluitende taken, ook als de punten daardoor ongelijker verdeeld zijn

### Requirement: Geldende regels gaan altijd voor
Het systeem MUST de geldende indelingsregels en het zo min mogelijk openlaten van plekken altijd boven alle prioriteiten stellen. De volgorde van prioriteiten verandert niets aan die regels.

#### Scenario: Andere volgorde, zelfde regels
- **WHEN** de gebruiker de prioriteiten in een willekeurige volgorde zet en opnieuw laat indelen
- **THEN** voldoet elke door het systeem voorgestelde taak aan alle geldende regels

### Requirement: Prioriteit uitzetten
Het systeem SHALL de gebruiker een prioriteit laten uitzetten, waarna deze geen invloed heeft op het voorstel.

#### Scenario: Voorkeurstaak uit
- **WHEN** de prioriteit voor de voorkeurstaak is uitgezet
- **THEN** weegt het systeem de voorkeur van leden voor fluiten of tafelen niet mee

### Requirement: Opnieuw indelen
Het systeem SHALL op verzoek een nieuw voorstel maken volgens de actuele volgorde. Vastgezette toewijzingen en definitieve speeldagen blijven daarbij ongewijzigd.

#### Scenario: Vastgezette toewijzing
- **WHEN** een toewijzing is vastgezet en de gebruiker opnieuw laat indelen
- **THEN** staat hetzelfde lid in het nieuwe voorstel op dezelfde plek

#### Scenario: Volgorde gewijzigd maar niet opnieuw ingedeeld
- **WHEN** de gebruiker de volgorde wijzigt zonder opnieuw in te delen
- **THEN** blijft het huidige voorstel staan en is zichtbaar dat het op een eerdere volgorde is gebaseerd

### Requirement: Voorstellen vergelijken
Het systeem SHALL na opnieuw indelen het nieuwe voorstel met het vorige vergelijken en de gebruiker laten kiezen welke van de twee blijft.

#### Scenario: Vergelijking
- **WHEN** een nieuw voorstel is berekend
- **THEN** toont het systeem voor beide het aantal open plekken, het laagste en hoogste puntentotaal, het aantal aansluitende taken en het aantal gewijzigde toewijzingen

#### Scenario: Vorige behouden
- **WHEN** de gebruiker het vorige voorstel kiest
- **THEN** blijven alle toewijzingen zoals ze voor het opnieuw indelen waren
