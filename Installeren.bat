@echo off
rem Dubbelklik om Takenindeling op deze computer te installeren.
setlocal
cd /d "%~dp0"
echo Takenindeling installeren
echo.

set "CONTROLE=import sys; sys.exit(sys.version_info[:2] != (3, 13) or sys.maxsize < 2**32)"
.venv\Scripts\python.exe -c "%CONTROLE%" >nul 2>&1
if not errorlevel 1 goto onderdelen

set "PY="
py -3.13 -c "%CONTROLE%" >nul 2>&1
if not errorlevel 1 set "PY=py -3.13"
if defined PY goto omgeving
python -c "%CONTROLE%" >nul 2>&1
if not errorlevel 1 set "PY=python"
if defined PY goto omgeving

echo Python 3.13 (64-bits) ontbreekt. Installeer die eerst, met "tcl/tk" aangevinkt.
echo De downloadpagina wordt geopend. Dubbelklik daarna opnieuw op Installeren.bat.
start "" "https://www.python.org/downloads/windows/"
goto einde

:omgeving
rem een omgeving van een andere computer of Python-versie werkt niet: opzij zetten, niet wissen
if exist .venv ren .venv ".venv-oud-%RANDOM%"
if exist .venv goto mislukt
echo 1/3 Omgeving aanmaken...
%PY% -m venv .venv
if errorlevel 1 goto mislukt

:onderdelen
echo 2/3 Onderdelen ophalen (de eerste keer duurt dit een paar minuten)...
.venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto mislukt
.venv\Scripts\python.exe -c "import tkinter" >nul 2>&1
if errorlevel 1 goto geentk
echo 3/3 Pictogram plaatsen...
.venv\Scripts\python.exe -m taken.installeer
if errorlevel 1 goto mislukt
echo.
echo Klaar. Deze map moet blijven staan; verplaats je haar, installeer dan opnieuw.
goto einde

:geentk
echo.
echo Bij Python ontbreekt "tcl/tk". Start de Python-installatie opnieuw, kies Modify,
echo vink "tcl/tk" aan en dubbelklik daarna opnieuw op Installeren.bat.
goto einde

:mislukt
echo.
echo Installeren is niet gelukt. Zie de melding hierboven; is er internet?

:einde
echo.
pause
