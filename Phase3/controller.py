"""Verbindet Oberfläche, fachliche Klassen und JSON-Speicherung."""

import datetime
import json

from beispieldaten import erstelleBeispielStudiengang
from modelle import Modul, Pruefungsart, Pruefungsleistung, PruefungsStatus


class DashboardController:
    def __init__(self, repository):
        self.repository = repository
        self.view = None
        self.studium = self.repository.laden()
        if self.studium is None:
            self.studium = erstelleBeispielStudiengang()
            self.repository.speichern(self.studium)

    def verbindeView(self, view):
        self.view = view
        # Die View bekommt nur Callback-Funktionen und keine Fachobjekte.
        view.setzeCallbacks(
            self.modulSpeichern,
            self.modulLoeschen,
            self.speichereDaten,
            self.ladeDaten,
            self.demoZuruecksetzen
        )

    def aktualisiereDashboard(self):
        daten = self.erstelleAnzeigedaten()
        if self.view is not None:
            self.view.zeigeDashboard(daten)
        return daten

    def erstelleAnzeigedaten(self):
        heute = datetime.date.today()
        aktuelles = self.studium.aktuellesSemester(heute)
        naechste = self.studium.ermittleNaechsteOffenePruefung(heute)
        schnitt = self.studium.berechneNotenschnitt()
        module = []

        for semester in self.studium.semester:
            for index, modul in enumerate(semester.module):
                pruefung = modul.pruefung
                module.append({
                    "semester": semester.nummer,
                    "index": index,
                    "titel": modul.titel,
                    "ects": modul.ects,
                    "bezeichnung": pruefung.bezeichnung,
                    "art": pruefung.art.value,
                    "status": pruefung.status.value,
                    "termin": pruefung.termin.strftime("%d.%m.%Y") if pruefung.termin else "",
                    "note": pruefung.note
                })

        details = None
        if naechste is not None:
            details = {
                "bezeichnung": naechste.bezeichnung,
                "datum": naechste.termin.strftime("%d.%m.%Y"),
                "tage": naechste.berechneTageBisPruefung(heute)
            }

        return {
            "name": self.studium.name,
            "abschluss": self.studium.abschluss.value,
            "semesterAktuell": aktuelles.nummer if aktuelles else None,
            "gesamtECTS": self.studium.gesamtECTS,
            "erreichteECTS": self.studium.berechneErreichteECTS(),
            "fortschritt": min(100, self.studium.berechneFortschritt()),
            "regelSemester": self.studium.regelSemester,
            "moduleGesamt": self.studium.anzahlModule(),
            "moduleFertig": self.studium.anzahlAbgeschlosseneModule(),
            "notenschnitt": schnitt,
            "zielNotenschnitt": self.studium.zielNotenschnitt,
            "naechstePruefung": details,
            "semesterWerte": [s.nummer for s in self.studium.semester],
            "module": module,
            "demoHinweis": "Lokal gespeichert | Beispielmodule beim ersten Start"
        }

    def modulSpeichern(self, eingabe, bisher=None):
        """Legt ein Modul an oder ersetzt eine bestehende Modulzeile."""
        try:
            titel = eingabe["titel"].strip()
            bezeichnung = eingabe["bezeichnung"].strip()
            ects = int(eingabe["ects"])
            semesterNummer = int(eingabe["semester"])
            semester = self.studium.findeSemester(semesterNummer)
            art = Pruefungsart(eingabe["art"])
            status = PruefungsStatus(eingabe["status"])

            termin = None
            if eingabe["termin"].strip():
                termin = datetime.datetime.strptime(
                    eingabe["termin"].strip(), "%d.%m.%Y"
                ).date()

            note = None
            if eingabe["note"].strip():
                note = float(eingabe["note"].replace(",", "."))

            pruefung = Pruefungsleistung(bezeichnung, art, status, termin, note)
            neuesModul = Modul(titel, ects, pruefung)

            if bisher is not None:
                alt = self.studium.findeSemester(bisher["semester"])
                altModul = alt.module[bisher["index"]]
                # Das neue Modul wurde zuvor vollständig geprüft.
                alt.modulEntfernen(altModul)
            semester.modulHinzufuegen(neuesModul)
            gespeichert = self.speichereDaten(mitMeldung=False)
            self.aktualisiereDashboard()
            return gespeichert
        except (ValueError, KeyError, IndexError, TypeError) as fehler:
            self._meldung("Eingabe prüfen", str(fehler), fehler=True)
            return False

    def modulLoeschen(self, eintrag):
        try:
            semester = self.studium.findeSemester(eintrag["semester"])
            modul = semester.module[eintrag["index"]]
            semester.modulEntfernen(modul)
            self.speichereDaten(mitMeldung=False)
            self.aktualisiereDashboard()
        except (ValueError, IndexError) as fehler:
            self._meldung("Fehler", str(fehler), fehler=True)

    def speichereDaten(self, mitMeldung=True):
        try:
            self.repository.speichern(self.studium)
            if mitMeldung:
                self._meldung("Gespeichert", "Die Studiendaten wurden gespeichert.")
            return True
        except OSError as fehler:
            self._meldung("Speichern fehlgeschlagen", str(fehler), fehler=True)
            return False

    def ladeDaten(self):
        try:
            geladen = self.repository.laden()
            if geladen is None:
                raise ValueError("Es wurde noch keine JSON-Datei gefunden.")
            self.studium = geladen
            self.aktualisiereDashboard()
            self._meldung("Geladen", "Die Studiendaten wurden neu geladen.")
        except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as fehler:
            self._meldung("Laden fehlgeschlagen", str(fehler), fehler=True)

    def demoZuruecksetzen(self):
        self.studium = erstelleBeispielStudiengang()
        self.speichereDaten(mitMeldung=False)
        self.aktualisiereDashboard()
        self._meldung("Beispieldaten", "Die Beispieldaten wurden wiederhergestellt.")

    def _meldung(self, titel, text, fehler=False):
        if self.view is not None:
            self.view.zeigeMeldung(titel, text, fehler)
