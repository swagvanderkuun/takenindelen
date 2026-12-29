# Spec Delta

## ADDED Requirements

### Requirement: Datum en tijd aanpassen
Het systeem SHALL de gebruiker de datum en aanvangstijd van elke nog niet gespeelde thuis- en uitwedstrijd laten aanpassen. De aangepaste waarden gelden overal: bij het indelen, bij het bepalen wie bezet is en in publicaties.

#### Scenario: Thuiswedstrijd verplaatsen
- **WHEN** de gebruiker een thuiswedstrijd van 15:00 naar 19:00 verplaatst en een voorstel laat maken
- **THEN** deelt het systeem de taken in voor 19:00 en zijn de spelers van dat team rond 15:00 niet meer bezet door deze wedstrijd

#### Scenario: Uitwedstrijd verplaatsen
- **WHEN** de gebruiker een uitwedstrijd naar een andere dag verplaatst
- **THEN** zijn de leden van dat team op de nieuwe dag bezet en op de oude dag niet meer door deze wedstrijd

#### Scenario: Onbekende tijd invullen
- **WHEN** een wedstrijd nog geen bekende aanvangstijd heeft en de gebruiker een tijd invult
- **THEN** behandelt het systeem de wedstrijd als een wedstrijd met die tijd

### Requirement: Ongeldige aanpassing weigeren
Het systeem MUST een aanpassing weigeren met een ongeldige datum of tijd, met een datum buiten de opgehaalde periode, of als de oude of nieuwe datum een definitieve speeldag is. De melding noemt de reden en wat de gebruiker kan doen.

#### Scenario: Buiten de periode
- **WHEN** de gebruiker een datum kiest buiten de opgehaalde periode
- **THEN** verandert er niets en meldt het systeem dat eerst een ruimere periode moet worden opgehaald

#### Scenario: Definitieve speeldag
- **WHEN** de gebruiker een wedstrijd van of naar een definitieve speeldag wil verplaatsen
- **THEN** verandert er niets en meldt het systeem welke speeldag eerst heropend moet worden

### Requirement: Aanpassing herkennen en terugzetten
Het systeem SHALL een aangepaste wedstrijd herkenbaar tonen met de oorspronkelijke datum en tijd, en de aanpassing op verzoek terugzetten.

#### Scenario: Terugzetten
- **WHEN** de gebruiker een aanpassing terugzet
- **THEN** gelden weer de datum en tijd van basketball.nl

### Requirement: Aanpassing blijft na opnieuw ophalen
Het systeem SHALL aanpassingen bewaren bij opnieuw starten en opnieuw ophalen. Heeft basketball.nl inmiddels dezelfde datum en tijd, dan vervalt de aanpassing.

#### Scenario: Bron ongewijzigd
- **WHEN** de gebruiker opnieuw ophaalt en basketball.nl nog de oude tijd heeft
- **THEN** blijft de aangepaste tijd gelden

#### Scenario: Bron bijgewerkt naar dezelfde waarde
- **WHEN** basketball.nl nu de datum en tijd heeft die de gebruiker had ingevuld
- **THEN** is de wedstrijd niet meer als aangepast gemarkeerd

#### Scenario: Bron bijgewerkt naar een andere waarde
- **WHEN** basketball.nl een andere datum of tijd krijgt dan toen de gebruiker de wedstrijd aanpaste, en die afwijkt van de aanpassing
- **THEN** blijft de aanpassing gelden en meldt het systeem beide waarden, zodat de gebruiker kan terugzetten

#### Scenario: Wedstrijd afgelast
- **WHEN** een aangepaste wedstrijd volgens basketball.nl is afgelast
- **THEN** krijgt de wedstrijd geen taken en meldt het systeem dit zoals bij andere wedstrijden

### Requirement: Gevolg van een aanpassing voor een bestaand voorstel
Het systeem SHALL bij het aanpassen of terugzetten van een wedstrijd bestaande toewijzingen laten staan en de toewijzingen markeren die daardoor niet meer aan de regels voldoen, ook bij andere wedstrijden.

#### Scenario: Toewijzing botst
- **WHEN** een ingedeelde wedstrijd wordt verplaatst naar een tijdstip waarop een van de ingedeelde leden zelf speelt
- **THEN** blijft dit lid staan met de markering dat het bezet is, totdat de gebruiker dit wijzigt of opnieuw laat indelen
