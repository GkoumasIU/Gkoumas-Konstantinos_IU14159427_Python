@echo off
setlocal
cd /d "%~dp0"
title Studien-Dashboard - Start

REM Legt beim ersten Start eine lokale Python-Umgebung an.
if not exist ".venv\Scripts\python.exe" (
    echo Python-Umgebung wird eingerichtet...
    py -3 -m venv ".venv"
    if errorlevel 1 goto error
)

REM Installiert die benoetigte Bibliothek nur, wenn sie noch fehlt.
".venv\Scripts\python.exe" -c "import customtkinter" >nul 2>&1
if errorlevel 1 (
    echo Bibliotheken werden installiert...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto error
)

REM Startet die grafische Anwendung.
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto error
exit /b 0

:error
echo.
echo Das Dashboard konnte nicht gestartet werden.
echo Bitte Python 3 installieren und die Fehlermeldung pruefen.
pause
exit /b 1
