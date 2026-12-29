# Spec Delta

## MODIFIED Requirements

### Requirement: Punten per taak
Het systeem SHALL elke toegewezen taak waarderen met 1 punt, plus het extra gewicht van elke situatie die geldt volgens de ingestelde zwaarte voor fluiten of tafelen, met hoogstens 3 punten per taak. De volgorde van jong naar oud is X12-1, X14-1, M16-1, M18-1, M22-1, MSE-1.

#### Scenario: Gewone taak
- **WHEN** een lid bij de beginwaarden tafelt op een dag met een eigen thuiswedstrijd
- **THEN** krijgt het lid 1 punt

#### Scenario: Speciaal komen en een ouder team fluiten
- **WHEN** een lid van M22-1 bij de beginwaarden op een dag zonder eigen thuiswedstrijd bij MSE-1 fluit
- **THEN** krijgt het lid 2 punten

#### Scenario: Niet aansluitend
- **WHEN** niet-aansluitend fluiten op 1,5 staat en een lid fluit op een dag met een eigen thuiswedstrijd, met meer dan de ingestelde tijd voor aansluitend (standaard 60 minuten) ertussen
- **THEN** krijgt het lid 1,5 punt

#### Scenario: Geen dubbele toeslag
- **WHEN** een lid een taak doet op een dag zonder eigen thuiswedstrijd
- **THEN** telt alleen de toeslag zonder thuiswedstrijd en niet ook die voor niet-aansluitend

#### Scenario: Hoogstens drie punten
- **WHEN** geen thuiswedstrijd en ouder team allebei op 3 staan en een lid beide tegelijk treft
- **THEN** krijgt het lid 3 punten
