# Tasks

## 1. Wedstrijden aanpassen

- [x] 1.1 Bewaar aanpassingen apart en leg ze over de lijst van de bron; controleer met tests dat ze gelden bij indelen, bezet zijn (thuis en uit), een onbekende tijd en publiceren, en een herstart overleven
- [x] 1.2 Weiger ongeldige aanpassingen en controleer met tests elke reden uit de spec, ook van en naar een definitieve dag en een al gespeelde wedstrijd
- [x] 1.3 Verwerk aanpassingen bij opnieuw ophalen en controleer met tests alle gevallen uit de spec, plus een andere periode en een verdwenen wedstrijd
- [x] 1.4 Controleer met tests dat toewijzingen na aanpassen en terugzetten blijven staan, de juiste markeringen krijgen en het voorstel als verouderd geldt
- [x] 1.5 Maak het aanpassen en terugzetten op het tabblad Gegevens, met de oorspronkelijke waarde erbij, en controleer in de browser dat een geweigerde invoer blijft staan en de tabel open blijft

## 2. Zwaarte van taken

- [x] 2.1 Geef `[punten]` in `config.toml` waarden voor fluiten en tafelen en controleer met tests dat de beginwaarden exact dezelfde punten geven als nu en een fout in het bestand een duidelijke melding geeft
- [x] 2.2 Pas de puntentelling aan met de nieuwe toeslag en controleer met tests alle scenario's uit de spec, waaronder precies op de grens van aansluitend en tafelen bij de eigen wedstrijd
- [x] 2.3 Bewaar, controleer en herstel de ingestelde zwaarte en controleer met tests de vijf keuzes, het maximum van 3, de herstart, dat definitieve punten gelijk blijven en dat het voorstel als verouderd geldt
- [x] 2.4 Controleer met de bestaande vergelijking met alle mogelijkheden dat de solver ook met andere zwaarten de beste verdeling vindt
- [x] 2.5 Maak de tabel "Zwaarte van taken" op het tabblad Regels met uitleg en terugzetten, en controleer in de browser dat punten direct bijwerken en de melding verschijnt als eerlijk verdelen uit staat

## 3. Eindcontrole

- [x] 3.1 Beschrijf beide mogelijkheden in `README.md` en controleer dat de stappen kloppen met de app
- [x] 3.2 Reken op een kopie van de echte gegevens de beginwaarden en ten minste drie andere zwaarten door, controleer dat de beginwaarden hetzelfde voorstel geven als vóór deze wijziging en dat elke berekening hooguit 2 minuten duurt
- [x] 3.3 Doorloop op die kopie in de browser: een wedstrijd verplaatsen, de zwaarte wijzigen, opnieuw indelen, definitief maken en beide PDF's met de nieuwe tijd openen; controleer dat alle tests slagen en `git status` geen ledengegevens toont

## Workflow follow-up

- Archiveer eerst `taakindeling-app`, dan `definitief-en-overzicht-pdf`, dan `app-knop-en-ledenoverzicht` en daarna deze wijziging.
