# Tasks

## 1. Starten en stoppen

- [x] 1.1 Maak het standaardpad van de database onafhankelijk van de huidige map en controleer met een test dat starten vanuit een andere map dezelfde database gebruikt en dat `--data` blijft werken
- [x] 1.2 Voeg de herkenningsroute toe en laat het starten onderscheid maken tussen poort vrij, eigen app en ander programma; controleer alle drie met tests
- [x] 1.3 Open de browser pas als de server antwoordt en controleer dit met een test
- [x] 1.4 Laat de server stoppen als het meegegeven proces verdwijnt en controleer met een test met een echt proces dat dit binnen 5 seconden gebeurt, en dat de server zonder die optie blijft draaien

## 2. Pictogram en installatie

- [x] 2.1 Ontwerp één eigen pictogram, bewaar het als `.icns` en `.ico` in het project en controleer beide op klein en groot formaat
- [x] 2.2 Bouw `python -m taken.installeer` met de keuze per systeem en controleer met tests dat Mac en Windows de juiste variant krijgen en een ander systeem een melding geeft
- [x] 2.3 Bouw de Mac-variant en controleer met tests in een tijdelijke map dat de app ontstaat, een eerdere versie wordt vervangen en een andere app met dezelfde naam ongemoeid blijft
- [x] 2.4 Installeer op de Mac en controleer via Finder: starten zonder terminalvenster, opnieuw klikken, afsluiten, geforceerd stoppen, een app die al via de terminal draait, een bezette poort en een ontbrekende projectmap
- [x] 2.5 Bouw de snelkoppelingen voor Windows en controleer met tests de inhoud van de opdracht, ook met spaties en accenten in het pad, en dat een andere snelkoppeling met dezelfde naam ongemoeid blijft
- [x] 2.6 Bouw het venster met Openen en Afsluiten en controleer op de Mac dat de server start zonder uitvoerkanaal, stopt bij sluiten en bij geforceerd stoppen, en dat een al draaiende app alleen wordt geopend
- [x] 2.7 Beschrijf in `README.md` voor Mac en Windows apart het installeren (ook Python en `.venv`), starten, afsluiten en opnieuw installeren na verplaatsen, en hoe gegevens naar een andere computer gaan; pas de rekentijd aan naar ongeveer anderhalve minuut vermeld dat Windows nog niet is gecontroleerd, en voer de Mac-opdrachten letterlijk uit

- [x] 2.8 Zet `Installeren.command` en `Installeren.bat` in de hoofdmap en controleer op de Mac in een schone kopie de eerste installatie, opnieuw installeren, een onwerkbare omgeving en ontbrekende Python

## 3. Leden toevoegen

- [x] 3.1 Sla toegevoegde leden apart op, voeg ze samen met de Excel-leden en controleer met tests dat ze herstarten en opnieuw inlezen overleven en meedoen in een voorstel
- [x] 3.2 Controleer de invoer en test elke weigering uit de spec, ook dezelfde naam met andere hoofdletters of spaties
- [x] 3.3 Laat Excel voorgaan bij dezelfde naam en controleer met tests dat het lid één keer telt, eigen aanpassingen blijven en er een melding komt
- [x] 3.4 Bouw verwijderen en controleer met tests dat aanpassingen mee verdwijnen, bestaande toewijzingen gemarkeerd blijven, definitieve dagen gelijk blijven en Excel-leden niet te verwijderen zijn
- [x] 3.5 Toon de herkomst "in de app toegevoegd" bij regels en bevindingen en controleer met tests dat er nergens een leeg regelnummer in een tekst staat

## 4. Overzicht op het tabblad Regels

- [x] 4.1 Vervang de keuzelijst door de tabel met "Alle leden" en "Met uitzonderingen", en controleer in de browser dat de aantallen en uitzonderingen kloppen met de ledenlijst
- [x] 4.2 Open de regels onder de gekozen rij en controleer in de browser dat aanpassen en terugzetten werken, de weergaven direct bijwerken en de plek in de lijst behouden blijft
- [x] 4.3 Voeg het formulier voor een nieuw lid en de knop voor verwijderen toe, en controleer in de browser dat een geweigerde invoer blijft staan en namen veilig worden weergegeven
- [x] 4.4 Beschrijf het overzicht en het toevoegen van leden in `README.md` en controleer dat de stappen kloppen met de app

## 5. Eindcontrole

- [x] 5.1 Maak alle bestandstoegang in code en tests onafhankelijk van systeem en tekencodering, en controleer dat de tests ook slagen met een andere standaardcodering dan UTF-8
- [x] 5.2 Doorloop op de Mac met een kopie van de echte gegevens: starten met het pictogram, een lid toevoegen, een uitzondering instellen, een voorstel maken binnen 2 minuten en afsluiten; controleer dat alle tests slagen en `git status` geen ledengegevens toont

## Workflow follow-up

- Archiveer eerst `taakindeling-app`, dan `definitief-en-overzicht-pdf` en daarna deze wijziging.
- Later, op een Windows-computer: doorloop op een Windows-computer met de stappen uit `README.md`: installeren, alle tests, starten via bureaublad en Startmenu, opnieuw openen, afsluiten, geforceerd stoppen, een bezette poort, een ontbrekende projectmap, een voorstel binnen 2 minuten, namen met accenten, en beide PDF's en de PNG. Tot dan vermeldt `README.md` dat Windows nog niet is gecontroleerd.
