"""Einfaches Speichern und Laden des Studiengangs in einer JSON-Datei."""

import datetime
import json
import os

from modelle import (
    Abschlussart, Modul, Pruefungsart, Pruefungsleistung,
    PruefungsStatus, Semester, Studiengang
)


class JsonRepository:
    def __init__(self, dateipfad):
        self.dateipfad = dateipfad

    def speichern(self, studiengang):
        daten = {
            "name": studiengang.name,
            "abschluss": studiengang.abschluss.name,
            "gesamtECTS": studiengang.gesamtECTS,
            "regelSemester": studiengang.regelSemester,
            "zielNotenschnitt": studiengang.zielNotenschnitt,
            "semester": []
        }
        for semester in studiengang.semester:
            semesterDaten = {
                "nummer": semester.nummer,
                "startDatum": semester.startDatum.isoformat(),
                "endDatum": semester.endDatum.isoformat(),
                "module": []
            }
            for modul in semester.module:
                pruefung = modul.pruefung
                modulDaten = {
                    "titel": modul.titel,
                    "ects": modul.ects,
                    "pruefung": {
                        "bezeichnung": pruefung.bezeichnung,
                        "art": pruefung.art.name,
                        "status": pruefung.status.name,
                        "termin": pruefung.termin.isoformat() if pruefung.termin else None,
                        "note": pruefung.note
                    }
                }
                semesterDaten["module"].append(modulDaten)
            daten["semester"].append(semesterDaten)

        ordner = os.path.dirname(self.dateipfad)
        if ordner:
            os.makedirs(ordner, exist_ok=True)
        with open(self.dateipfad, "w", encoding="utf-8") as datei:
            json.dump(daten, datei, ensure_ascii=False, indent=2)

    def laden(self):
        if not os.path.exists(self.dateipfad):
            return None
        with open(self.dateipfad, "r", encoding="utf-8") as datei:
            daten = json.load(datei)

        studiengang = Studiengang(
            daten["name"],
            Abschlussart[daten["abschluss"]],
            daten["gesamtECTS"],
            daten["regelSemester"],
            daten["zielNotenschnitt"]
        )
        for semesterDaten in daten["semester"]:
            semester = Semester(
                semesterDaten["nummer"],
                datetime.date.fromisoformat(semesterDaten["startDatum"]),
                datetime.date.fromisoformat(semesterDaten["endDatum"])
            )
            for modulDaten in semesterDaten["module"]:
                p = modulDaten["pruefung"]
                termin = datetime.date.fromisoformat(p["termin"]) if p["termin"] else None
                pruefung = Pruefungsleistung(
                    p["bezeichnung"],
                    Pruefungsart[p["art"]],
                    PruefungsStatus[p["status"]],
                    termin,
                    p["note"]
                )
                modul = Modul(modulDaten["titel"], modulDaten["ects"], pruefung)
                semester.modulHinzufuegen(modul)
            studiengang.semesterHinzufuegen(semester)
        return studiengang
