"""Einfache Tests der Fachlogik, JSON-Speicherung und Steuerung.

Ausführen im Projektordner: python -m unittest discover -s tests -v
"""

import datetime
import json
import os
import tempfile
import unittest

from beispieldaten import erstelleBeispielStudiengang
from controller import DashboardController
from modelle import (
    Abschlussart, Modul, ModulStatus, Pruefungsart,
    Pruefungsleistung, PruefungsStatus, Semester, Studiengang
)
from repository import JsonRepository


class TestFachklassen(unittest.TestCase):
    def setUp(self):
        self.heute = datetime.date(2026, 11, 30)
        self.studium = Studiengang("Cybersecurity", Abschlussart.BACHELOR, 180, 6, 2.0)
        self.sem1 = Semester(1, datetime.date(2026, 9, 1), datetime.date(2027, 2, 28))
        self.sem2 = Semester(2, datetime.date(2027, 3, 1), datetime.date(2027, 8, 31))
        self.studium.semesterHinzufuegen(self.sem1)
        self.studium.semesterHinzufuegen(self.sem2)

    def pruefung(self, status=PruefungsStatus.OFFEN, note=None, termin=None):
        return Pruefungsleistung("Prüfung", Pruefungsart.KLAUSUR, status, termin, note)

    def test_leerer_notenschnitt(self):
        self.assertIsNone(self.studium.berechneNotenschnitt())

    def test_ects_und_fortschritt(self):
        bestanden = Modul("IT", 5, self.pruefung(PruefungsStatus.BESTANDEN, 1.7))
        offen = Modul("OOP", 5, self.pruefung())
        self.sem1.modulHinzufuegen(bestanden)
        self.sem1.modulHinzufuegen(offen)
        self.assertEqual(self.studium.berechneErreichteECTS(), 5)
        self.assertAlmostEqual(self.studium.berechneFortschritt(), 5 / 180 * 100)
        self.assertEqual(self.studium.anzahlAbgeschlosseneModule(), 1)

    def test_notenschnitt_nur_bestandene_benotete_pruefungen(self):
        self.sem1.modulHinzufuegen(Modul("IT", 5, self.pruefung(PruefungsStatus.BESTANDEN, 1.7)))
        self.sem1.modulHinzufuegen(Modul("OOP", 5, self.pruefung(PruefungsStatus.BESTANDEN, 2.3)))
        self.sem1.modulHinzufuegen(Modul("Kurs", 5, self.pruefung(PruefungsStatus.BESTANDEN)))
        self.sem1.modulHinzufuegen(Modul("Mathe", 5, self.pruefung(PruefungsStatus.NICHT_BESTANDEN, 5)))
        self.assertEqual(self.studium.berechneNotenschnitt(), 2.0)

    def test_abgeleiteter_modulstatus(self):
        modul = Modul("Test", 5, self.pruefung(PruefungsStatus.BESTANDEN, 1.3))
        self.assertEqual(modul.status, ModulStatus.ABGESCHLOSSEN)
        self.assertTrue(modul.istAbgeschlossen())

    def test_termin_und_tage(self):
        pruefung = self.pruefung(termin=self.heute + datetime.timedelta(days=12))
        self.assertEqual(pruefung.berechneTageBisPruefung(self.heute), 12)
        self.assertIsNone(self.pruefung().berechneTageBisPruefung(self.heute))

    def test_naechste_offene_pruefung(self):
        self.sem1.modulHinzufuegen(Modul("Spät", 5, self.pruefung(termin=self.heute + datetime.timedelta(days=30))))
        self.sem1.modulHinzufuegen(Modul("Früh", 5, self.pruefung(termin=self.heute + datetime.timedelta(days=10))))
        self.sem1.modulHinzufuegen(Modul("Vergangen", 5, self.pruefung(termin=self.heute - datetime.timedelta(days=1))))
        self.sem1.modulHinzufuegen(Modul("Bestanden", 5, self.pruefung(
            PruefungsStatus.BESTANDEN, 1.7, self.heute + datetime.timedelta(days=1))))
        self.assertEqual(self.studium.ermittleNaechsteOffenePruefung(self.heute).termin,
                         self.heute + datetime.timedelta(days=10))

    def test_semester_aktuell(self):
        self.assertTrue(self.sem1.istAktuell(self.heute))
        self.assertFalse(self.sem2.istAktuell(self.heute))

    def test_modul_kann_nicht_zweimal_zugeordnet_werden(self):
        modul = Modul("IT", 5, self.pruefung())
        self.sem1.modulHinzufuegen(modul)
        with self.assertRaises(ValueError):
            self.sem2.modulHinzufuegen(modul)

    def test_modul_zwischen_semestern_verschieben(self):
        modul = Modul("IT", 5, self.pruefung())
        self.sem1.modulHinzufuegen(modul)
        self.studium.verschiebeModul(modul, 2)
        self.assertEqual(len(self.sem1.module), 0)
        self.assertEqual(self.sem2.module[0], modul)

    def test_pruefungsleistung_nicht_teilen(self):
        pruefung = self.pruefung()
        Modul("Modul A", 5, pruefung)
        with self.assertRaises(ValueError):
            Modul("Modul B", 5, pruefung)

    def test_enum_und_ects_validierung(self):
        with self.assertRaises(ValueError):
            Pruefungsleistung("Prüfung", "Klausur", PruefungsStatus.OFFEN)
        with self.assertRaises(ValueError):
            Pruefungsleistung("Prüfung", Pruefungsart.KLAUSUR, "Offen")
        with self.assertRaises(ValueError):
            Modul("Falsch", -5, self.pruefung())
        with self.assertRaises(ValueError):
            Modul("Falsch", 0, self.pruefung())

    def test_status_und_note_muessen_zusammenpassen(self):
        with self.assertRaises(ValueError):
            self.pruefung(PruefungsStatus.OFFEN, 1.7)
        with self.assertRaises(ValueError):
            self.pruefung(PruefungsStatus.BESTANDEN, 5.0)
        with self.assertRaises(ValueError):
            self.pruefung(PruefungsStatus.NICHT_BESTANDEN, 2.3)

    def test_zwei_semester_mit_gleicher_nummer_verhindern(self):
        with self.assertRaises(ValueError):
            self.studium.semesterHinzufuegen(Semester(1, self.heute, self.heute))


class TestSpeicherungUndController(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.pfad = os.path.join(self.temp.name, "daten", "studium.json")
        self.repository = JsonRepository(self.pfad)

    def tearDown(self):
        self.temp.cleanup()

    def test_json_roundtrip(self):
        studium = erstelleBeispielStudiengang(datetime.date(2026, 11, 30))
        self.repository.speichern(studium)
        geladen = self.repository.laden()
        self.assertEqual(geladen.name, "Cybersecurity")
        self.assertEqual(len(geladen.semester), 6)
        self.assertEqual(geladen.anzahlModule(), 4)
        self.assertEqual(geladen.berechneErreichteECTS(), 5)
        self.assertEqual(geladen.berechneNotenschnitt(), 1.7)
        self.assertEqual(geladen.findeSemester(1).module[0].pruefung.art, Pruefungsart.KLAUSUR)

    def test_datei_zu_beginn_nicht_vorhanden(self):
        self.assertIsNone(self.repository.laden())

    def test_controller_legt_beispieldatei_an(self):
        controller = DashboardController(self.repository)
        self.assertTrue(os.path.isfile(self.pfad))
        self.assertGreater(controller.studium.anzahlModule(), 0)

    def test_anzeigedaten_ohne_gui(self):
        controller = DashboardController(self.repository)
        daten = controller.aktualisiereDashboard()
        self.assertIn("erreichteECTS", daten)
        self.assertIn("naechstePruefung", daten)
        self.assertEqual(daten["moduleFertig"], 1)

    def test_modul_anlegen_und_bearbeiten(self):
        controller = DashboardController(self.repository)
        eingabe = {"titel": "Datenbanken", "ects": "5", "bezeichnung": "Klausur Datenbanken",
                   "semester": "1", "art": "Klausur", "status": "Offen", "termin": "", "note": ""}
        alt = controller.studium.anzahlModule()
        self.assertTrue(controller.modulSpeichern(eingabe))
        self.assertEqual(controller.studium.anzahlModule(), alt + 1)
        index = len(controller.studium.findeSemester(1).module) - 1
        neueEingabe = dict(eingabe)
        neueEingabe.update({"titel": "Datenbanken 1", "semester": "2", "status": "Bestanden", "note": "2,0"})
        self.assertTrue(controller.modulSpeichern(neueEingabe, {"semester": 1, "index": index}))
        self.assertEqual(controller.studium.anzahlModule(), alt + 1)
        self.assertEqual(controller.studium.findeSemester(2).module[-1].titel, "Datenbanken 1")
        self.assertEqual(controller.studium.findeSemester(2).module[-1].pruefung.note, 2.0)
        self.assertEqual(self.repository.laden().anzahlModule(), alt + 1)

    def test_falsche_eingabe_und_verhindert_doppelte_note(self):
        controller = DashboardController(self.repository)
        vorher = controller.studium.anzahlModule()
        fehler = {"titel": "Datenbanken", "ects": "5", "bezeichnung": "Klausur",
                  "semester": "1", "art": "Klausur", "status": "Offen", "termin": "", "note": "1,0"}
        self.assertFalse(controller.modulSpeichern(fehler))
        self.assertEqual(controller.studium.anzahlModule(), vorher)

    def test_ungültiges_json_wird_nicht_stillschweigend_ersetzt(self):
        controller = DashboardController(self.repository)
        with open(self.pfad, "w", encoding="utf-8") as datei:
            datei.write("{ kaputt")
        controller.ladeDaten()  # Fehler wird abgefangen, bestehende Daten bleiben im Speicher.
        self.assertEqual(controller.studium.anzahlModule(), 4)


if __name__ == "__main__":
    unittest.main()
