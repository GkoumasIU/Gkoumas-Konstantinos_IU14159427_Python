# Quellcode auf GitHub bereitstellen

Die IU-Aufgabenstellung verlangt einen GitHub-Link zum **gesamten Quellcode**. Das tatsächliche GitHub-Repository muss mit dem eigenen Konto erstellt werden; in dieser Projektkopie wurde kein GitHub-Upload durchgeführt.

1. Auf GitHub ein neues Repository erstellen, beispielsweise `studien-dashboard-python` (ohne README erzeugen, da hier bereits eine README vorliegt).
2. In einem Terminal den lokalen Ordner `Phase3` öffnen. Dieser Ordner enthält `main.py`.
3. Die folgenden Befehle ausführen. Beim `remote` die **eigene** URL verwenden:

```bash
git init
git add .
git commit -m "Studien-Dashboard Prototyp Phase 3"
git branch -M main
git remote add origin https://github.com/DEIN-BENUTZERNAME/studien-dashboard-python.git
git push -u origin main
```

4. Im GitHub-Repository prüfen, ob `main.py`, `modelle.py`, `oberflaeche.py`, `controller.py`, `repository.py`, `beispieldaten.py`, `requirements.txt` und `tests/` sichtbar sind.
5. Den echten Link in der **bearbeitbaren Word-Datei** `*_Phase3_Installationsanleitung.docx` anstelle von `GITHUB-LINK-EINTRAGEN` einfügen. Danach erneut als PDF exportieren.
6. Die geänderte PDF-Datei in `Phase3` ablegen und das komplette Hauptverzeichnis mit `Phase1`, `Phase2` und `Phase3` erneut zur Abgabe als ZIP packen.

**Datenschutz:** Die lokale Datei `daten/studium.json` wird über `.gitignore` ausgeschlossen. Sie kann echte Studien- und Prüfungsdaten enthalten und sollte nicht unüberlegt veröffentlicht werden. Auch die Dokumente aus Phase 1/2 müssen nicht auf GitHub veröffentlicht werden, wenn das Repository nur den vollständigen Quellcode aus `Phase3` enthält.
