#!/bin/bash
# Dubbelklik om Takenindeling op deze Mac te installeren.
cd "$(dirname "$0")" || exit 1

einde() {
    echo
    read -r -p "Druk op Enter om dit venster te sluiten." _
    exit "$1"
}
mislukt() {
    echo
    echo "Installeren is niet gelukt: $1"
    einde 1
}
goed() { "$1" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 13))' >/dev/null 2>&1; }

echo "Takenindeling installeren"
echo

if ! goed .venv/bin/python; then
    python=""
    for p in /Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13 \
             /usr/local/bin/python3.13 /opt/homebrew/bin/python3.13 python3.13 python3; do
        if goed "$p"; then python="$p"; break; fi
    done
    if [ -z "$python" ]; then
        echo "Python 3.13 ontbreekt. Installeer die eerst; de downloadpagina wordt geopend."
        echo "Dubbelklik daarna opnieuw op Installeren.command."
        open "https://www.python.org/downloads/macos/"
        einde 1
    fi
    # een omgeving van een andere computer of Python-versie werkt niet: opzij zetten, niet wissen
    if [ -e .venv ]; then
        mv .venv ".venv-oud-$(date +%Y%m%d%H%M%S)" || mislukt "de oude map .venv is niet te verplaatsen"
    fi
    echo "1/3 Omgeving aanmaken..."
    "$python" -m venv .venv || mislukt "de omgeving kon niet worden gemaakt"
fi

echo "2/3 Onderdelen ophalen (de eerste keer duurt dit een paar minuten)..."
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt \
    || mislukt "de onderdelen konden niet worden opgehaald; is er internet?"

echo "3/3 Pictogram plaatsen..."
.venv/bin/python -m taken.installeer || mislukt "zie de melding hierboven"

echo
echo "Klaar. Deze map moet blijven staan; verplaats je haar, installeer dan opnieuw."
einde 0
