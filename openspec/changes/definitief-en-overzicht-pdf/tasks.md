# Tasks

## 1. Definitief maken met één knop

- [x] 1.1 Leg met tests in `tests/test_dienst.py` vast dat alle open speeldagen in één keer definitief worden, dat zonder bevestiging geen enkele dag definitief wordt en dat al definitieve dagen gelijk blijven
- [x] 1.2 Vervang de knoppen per speeldag door één knop boven de indeling, die niet te gebruiken is als alles definitief is, en controleer dit in de browser
- [x] 1.3 Toon alle aandachtspunten in één venster met bevestigen en annuleren, en controleer in de browser dat annuleren niets wijzigt en bevestigen alle dagen vergrendelt
- [x] 1.4 Controleer in de browser dat één dag te heropenen, aan te passen en met dezelfde knop weer definitief te maken is

## 2. Totaaloverzicht

- [x] 2.1 Bouw het deel per wedstrijd in `taken/publicatie.py` en controleer met tests de volgorde, open plekken en dat alle wedstrijden van de gekozen dagen erin staan
- [x] 2.2 Bouw het deel per lid en controleer met tests de volgorde, dat leden zonder taak ontbreken en dat elke ingevulde taak in beide delen precies één keer voorkomt
- [x] 2.3 Pas verkorte namen over alle gekozen dagen toe en controleer met tests dat namen uniek zijn en dat er geen punten, vrijstellingen of afwijkingen in staan
- [x] 2.4 Voeg de route `/publicatie/totaal` toe en controleer met tests dat niet-definitieve dagen worden geweigerd en namen veilig worden weergegeven
- [x] 2.5 Maak de A4-opmaak met het deel per lid op een nieuwe pagina, en controleer in een PDF uit Chrome met 30 wedstrijden dat geen wedstrijd of lid over twee pagina's is gesplitst

## 3. Publicatiescherm

- [x] 3.1 Selecteer alle definitieve speeldagen vooraf en toon twee knoppen, "PDF per speelronde" en "PDF totaaloverzicht", en controleer in de browser dat beide de selectie en de naamkeuze volgen
- [x] 3.2 Werk `README.md` bij met de nieuwe knop en beide soorten PDF, en controleer dat de beschreven stappen kloppen met de app

## 4. Eindcontrole

- [x] 4.1 Doorloop met echte gegevens alles definitief maken en beide PDF's openen, en controleer dat alle tests slagen en `git status` geen ledengegevens toont
