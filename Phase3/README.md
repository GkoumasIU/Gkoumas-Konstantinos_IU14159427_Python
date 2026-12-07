# Studien-Dashboard (Python-Prototyp)

Das Programm zeigt den Studienfortschritt für einen einzelnen Studiengang an. Es wurde für das IU-Portfolio „Objektorientierte und funktionale Programmierung mit Python“ (DLBDSOOFPP01_D) prototypisch umgesetzt. Die Oberfläche orientiert sich an der Skizze aus Phase 1; die Klassen orientieren sich an der Gesamtarchitektur aus Phase 2.

## Start unter Windows

**Voraussetzungen:** Windows, Python **3.12 oder neuer** mit Python Launcher (`py`). Beim ersten Start ist eine Internetverbindung erforderlich, damit CustomTkinter installiert werden kann.

**Einfacher Start (empfohlen):**

1. Das Projekt herunterladen bzw. entpacken und den Ordner `Phase3` öffnen.
2. Die Datei `start_dashboard.bat` per Doppelklick ausführen.
3. Beim ersten Start wird automatisch eine lokale Python-Umgebung (`.venv`) angelegt und die benötigte Bibliothek installiert. Anschließend öffnet sich das Dashboard.

Die Startdatei muss im selben Ordner wie `main.py` und `requirements.txt` liegen.

**Alternativer manueller Start:** In PowerShell oder CMD im Ordner `Phase3` folgende Befehle eingeben:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Falls Python 3.12 nicht installiert ist, kann bei einer neueren kompatiblen Version auch `py -3` verwendet werden. Es ist nur **CustomTkinter 6.0.0** als zusätzliche Bibliothek notwendig. `datetime`, `json`, `os`, `enum`, `tkinter` und `unittest` gehören zur Python-Standardbibliothek.

## Was kann das Dashboard?

- ECTS-Fortschritt als Zahl, Prozentwert und Balken anzeigen.
- Abgeschlossene und erfasste Module zählen.
- Durchschnitt der benoteten, bestandenen Prüfungen mit der Zielnote vergleichen.
- Module, Prüfungsart, Semester, Termin, Status und Note in einer Tabelle zeigen.
- Nächste offene Prüfung mit Termin und verbleibenden Tagen ermitteln.
- Module hinzufügen, ändern, einem anderen Semester zuordnen oder löschen.
- Daten automatisch und manuell in `daten/studium.json` speichern sowie neu laden.

Beim ersten Start wird automatisch eine JSON-Datei mit **fiktiven Beispieldaten** erzeugt. Diese dienen nur als Testinhalt und entsprechen **keinem persönlichen Studienstand**. Die Module können über die Oberfläche geändert oder gelöscht werden. „Demo zurücksetzen“ überschreibt die vorhandenen Studiendaten; davor fragt die Oberfläche nach.

## Aufbau des Projekts

| Datei                     | Aufgabe                                                                           |
| ------------------------- | --------------------------------------------------------------------------------- |
| `start_dashboard.bat`     | Automatischer Start unter Windows, einschließlich Einrichtung der Python-Umgebung |
| `modelle.py`              | Fachklassen, Enumerationen, Validierung und Berechnungen                          |
| `repository.py`           | `JsonRepository`: Lesen/Schreiben der JSON-Datei                                  |
| `controller.py`           | `DashboardController`: Steuerung und Datenaufbereitung                            |
| `oberflaeche.py`          | `DashboardView`: CustomTkinter-Oberfläche, Darstellung und Callbacks              |
| `beispieldaten.py`        | Fiktive Anfangsdaten                                                              |
| `tests/test_dashboard.py` | Automatisierte Tests ohne grafische Oberfläche                                    |
| `main.py`                 | `DashboardApp`, Einstiegspunkt und Zusammenbau der Teile                          |

Die Fachklassen sind `Studiengang`, `Semester`, `Modul` und `Pruefungsleistung` (`Prüfungsleistung` im UML-Diagramm). `ModulStatus`, `PruefungsStatus`, `Pruefungsart` und `Abschlussart` sind `Enum`-Klassen. Es werden bewusst keine abstrakten Basisklassen, Data Classes oder komplexen Frameworks eingesetzt.

## Nachvollziehbare Berechnungen

- **Erreichte ECTS:** Summe der ECTS aller bestandenen Module.
- **Fortschritt:** Erreichte ECTS / Gesamt-ECTS × 100.
- **Notenschnitt:** Arithmetisches Mittel der vorhandenen Noten **bestandener** Prüfungen. Unbenotete und nicht bestandene Prüfungen zählen nicht zum Schnitt. Es findet **keine ECTS-Gewichtung** statt; das entspricht dem Modell aus Phase 2.
- **Nächster Termin:** Frühester zukünftiger oder heutiger Termin einer **offenen** Prüfung. Prüfungen ohne Termin und bereits vergangene Termine zählen nicht dazu.

## Validierung und Tutorfeedback

1. `Pruefungsart`, `PruefungsStatus` und `Abschlussart` werden beim Anlegen auf gültige Enum-Werte geprüft. Prüfungsart, -status und Note sind über schreibgeschützte Properties zugänglich.
2. Eine Prüfungsleistung kann nicht mit zwei Modulen verbunden werden. Ein Modul kann nur in einem Semester liegen; die fachliche Methode `verschiebeModul()` ermöglicht einen kontrollierten Wechsel.
3. ECTS, Termin, Status und Note werden auf Plausibilität geprüft (beispielsweise keine Note bei einer offenen Prüfung und keine 5,0 bei „Bestanden“).
4. `berechneNotenschnitt()` gibt `None` zurück, solange keine benotete bestandene Prüfung vorliegt.
5. Schaltflächen übermitteln Eingaben über Callback-Funktionen an den Controller; die View enthält keine Fachberechnungen.
6. `zeigeDashboard(daten)` erhält sämtliche Anzeigedaten ausdrücklich vom Controller und greift nicht selbst auf Fachobjekte zu.

## Tests

Ohne GUI-Bibliothek möglich:

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.12 main.py --check
```

Die Unit-Tests prüfen die Validierung, berechnete Werte, Terminlogik, Zuordnungen, Bearbeitung und das Speichern/Laden. Der grafische Windows-Test muss auf einem Windows-PC mit installiertem CustomTkinter ausgeführt werden.

## Grenzen des Prototyps

Die Anwendung dient einem Studienverlauf und einem lokalen Einzelbenutzer. Es gibt keine Hochschul-API, keine Mehrbenutzerverwaltung, keine Datensynchronisation, keine Prüfungswiederholungen, keine Prüfungsleistungen mit mehreren Teilprüfungen und keine automatische Semesterplanung. Semesterzeitfenster, Gesamt-ECTS und Zielnote werden durch die Beispieldaten vorgegeben. Für eine produktive Nutzung wären weitere Funktionen und Tests erforderlich.

## Veröffentlichung auf GitHub

Das Projektverzeichnis mit den Ordnern `Phase1`, `Phase2` und `Phase3` wurde in folgendem GitHub-Repository abgelegt:

https://github.com/GkoumasIU/Gkoumas-Konstantinos_IU14159427_Python

Das Repository muss für die prüfende Person zugänglich sein. Bei einem privaten Repository ist eine ausdrückliche Freigabe erforderlich. Alternativ kann das Repository öffentlich gestellt werden.

Die Datei `daten/studium.json` wird per `.gitignore` bewusst nicht hochgeladen, weil sie persönliche Studiendaten enthalten kann. Beim ersten Start erzeugt das Programm selbst eine Datei mit Beispieldaten.

Nach Änderungen am Projekt müssen die Dateien in GitHub Desktop erneut **committet** und per **Push origin** hochgeladen werden.
