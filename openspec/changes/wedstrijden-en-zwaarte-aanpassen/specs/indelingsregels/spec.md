# Spec Delta

## ADDED Requirements

### Requirement: Zwaarte van taken instellen
Het systeem SHALL de gebruiker op het tabblad Regels per situatie de zwaarte van een taak laten kiezen, apart voor fluiten en tafelen: geen eigen thuiswedstrijd die dag, wel een thuiswedstrijd maar de taak sluit niet aan, en alleen voor fluiten een ouder team. Een gewone taak telt altijd 1.

#### Scenario: Fluiten zonder thuiswedstrijd zwaarder maken
- **WHEN** de gebruiker fluiten zonder eigen thuiswedstrijd op 2 zet
- **THEN** telt zo'n fluittaak 2 punten en verandert er niets voor tafelen

#### Scenario: Nog niets aangepast
- **WHEN** de gebruiker de zwaarte nooit heeft aangepast
- **THEN** staan geen thuiswedstrijd en een ouder team op 1,5 en niet aansluitend op 1

### Requirement: Keuze uit vijf zwaartes
Het systeem MUST alleen de zwaartes 1, 1,5, 2, 2,5 en 3 aanbieden en accepteren.

#### Scenario: Andere waarde
- **WHEN** een andere waarde dan deze vijf wordt aangeboden
- **THEN** blijft de oude waarde gelden en meldt het systeem welke waarden mogen

### Requirement: Zwaarte bewaren en terugzetten
Het systeem SHALL de ingestelde zwaarte bewaren bij opnieuw starten en de gebruiker alle waarden in één keer laten terugzetten naar de beginwaarden.

#### Scenario: Terugzetten
- **WHEN** de gebruiker de zwaarte terugzet
- **THEN** gelden alle beginwaarden weer

### Requirement: Gevolg van een andere zwaarte
Het systeem SHALL na een wijziging van de zwaarte de punten van niet-definitieve taken direct bijwerken en melden dat het voorstel met een andere zwaarte is gemaakt. Toewijzingen en de punten van definitieve speeldagen veranderen niet.

#### Scenario: Bestaand voorstel
- **WHEN** er een voorstel is en de gebruiker de zwaarte wijzigt
- **THEN** blijven dezelfde leden ingedeeld, tonen zij de nieuwe punten en stelt het systeem voor om opnieuw in te delen

#### Scenario: Definitieve speeldag
- **WHEN** een speeldag definitief is en de gebruiker de zwaarte wijzigt
- **THEN** houden de taken op die dag de punten van het moment van definitief maken

### Requirement: Uitleg over de werking van zwaarte
Het systeem SHALL bij de zwaarte uitleggen dat die alleen meetelt via de prioriteit om punten eerlijk te verdelen, en melden als die prioriteit uit staat.

#### Scenario: Prioriteit staat uit
- **WHEN** de prioriteit om punten eerlijk te verdelen uit staat
- **THEN** meldt het tabblad Regels dat de zwaarte de indeling nu niet beïnvloedt
