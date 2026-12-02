"""Fachliche Klassen für das Studien-Dashboard.

Die Berechnungen liegen bei den Objekten, zu denen die Daten gehören.
Die Oberfläche und das Lesen von Dateien sind hier bewusst nicht enthalten.
"""

import datetime
from enum import Enum


class Abschlussart(Enum):
    BACHELOR = "Bachelor"
    MASTER = "Master"


class Pruefungsart(Enum):
    KLAUSUR = "Klausur"
    ABGABE = "Abgabe"


class PruefungsStatus(Enum):
    OFFEN = "Offen"
    BESTANDEN = "Bestanden"
    NICHT_BESTANDEN = "Nicht bestanden"


class ModulStatus(Enum):
    OFFEN = "Offen"
    ABGESCHLOSSEN = "Abgeschlossen"


class Pruefungsleistung:
    def __init__(self, bezeichnung, art, status, termin=None, note=None):
        if not isinstance(bezeichnung, str) or not bezeichnung.strip():
            raise ValueError("Die Prüfungsbezeichnung darf nicht leer sein.")
        if not isinstance(art, Pruefungsart):
            raise ValueError("Ungültige Prüfungsart.")
        if not isinstance(status, PruefungsStatus):
            raise ValueError("Ungültiger Prüfungsstatus.")
        if termin is not None and not isinstance(termin, datetime.date):
            raise ValueError("Der Prüfungstermin muss ein Datum sein.")
        if note is not None:
            if isinstance(note, bool) or not isinstance(note, (int, float)):
                raise ValueError("Die Note muss eine Zahl sein.")
            note = float(note)
            if not 1.0 <= note <= 5.0:
                raise ValueError("Die Note muss zwischen 1,0 und 5,0 liegen.")
        if status == PruefungsStatus.OFFEN and note is not None:
            raise ValueError("Eine offene Prüfung darf noch keine Note haben.")
        if status == PruefungsStatus.BESTANDEN and note is not None and note > 4.0:
            raise ValueError("Eine bestandene Prüfung muss eine Note von 1,0 bis 4,0 haben.")
        if status == PruefungsStatus.NICHT_BESTANDEN and note is not None and note < 5.0:
            raise ValueError("Eine nicht bestandene Prüfung darf nur die Note 5,0 haben.")

        self.bezeichnung = bezeichnung.strip()
        self._art = art
        self._status = status
        self.termin = termin
        self._note = note
        self._modul = None  # Eine Prüfungsleistung gehört zu genau einem Modul.

    @property
    def art(self):
        return self._art

    @property
    def status(self):
        return self._status

    @property
    def note(self):
        return self._note

    def istBestanden(self):
        return self.status == PruefungsStatus.BESTANDEN

    def berechneTageBisPruefung(self, heute=None):
        if self.termin is None:
            return None
        if heute is None:
            heute = datetime.date.today()
        return (self.termin - heute).days


class Modul:
    def __init__(self, titel, ects, pruefung):
        if not isinstance(titel, str) or not titel.strip():
            raise ValueError("Der Modultitel darf nicht leer sein.")
        if type(ects) is not int or ects <= 0:
            raise ValueError("ECTS müssen eine positive ganze Zahl sein.")
        if not isinstance(pruefung, Pruefungsleistung):
            raise ValueError("Das Modul benötigt eine Prüfungsleistung.")
        if pruefung._modul is not None:
            raise ValueError("Die Prüfungsleistung ist bereits einem Modul zugeordnet.")

        self.titel = titel.strip()
        self.ects = ects
        self.pruefung = pruefung
        self._semester = None
        pruefung._modul = self

    @property
    def status(self):
        if self.pruefung.istBestanden():
            return ModulStatus.ABGESCHLOSSEN
        return ModulStatus.OFFEN

    def istAbgeschlossen(self):
        return self.status == ModulStatus.ABGESCHLOSSEN


class Semester:
    def __init__(self, nummer, startDatum, endDatum):
        if type(nummer) is not int or nummer <= 0:
            raise ValueError("Die Semesternummer muss positiv sein.")
        if not isinstance(startDatum, datetime.date) or not isinstance(endDatum, datetime.date):
            raise ValueError("Semesterbeginn und -ende müssen Datumswerte sein.")
        if startDatum > endDatum:
            raise ValueError("Semesterbeginn darf nicht nach dem Ende liegen.")

        self.nummer = nummer
        self.startDatum = startDatum
        self.endDatum = endDatum
        self.module = []

    def modulHinzufuegen(self, modul):
        if not isinstance(modul, Modul):
            raise ValueError("Es kann nur ein Modul hinzugefügt werden.")
        if modul._semester is not None:
            raise ValueError("Das Modul ist bereits einem Semester zugeordnet.")
        self.module.append(modul)
        modul._semester = self

    def modulEntfernen(self, modul):
        self.module.remove(modul)
        modul._semester = None

    def istAktuell(self, heute=None):
        if heute is None:
            heute = datetime.date.today()
        return self.startDatum <= heute <= self.endDatum

    def berechneECTS(self):
        summe = 0
        for modul in self.module:
            if modul.istAbgeschlossen():
                summe += modul.ects
        return summe


class Studiengang:
    def __init__(self, name, abschluss, gesamtECTS, regelSemester, zielNotenschnitt):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Der Studiengang braucht einen Namen.")
        if not isinstance(abschluss, Abschlussart):
            raise ValueError("Ungültige Abschlussart.")
        if type(gesamtECTS) is not int or gesamtECTS <= 0:
            raise ValueError("Gesamt-ECTS müssen positiv sein.")
        if type(regelSemester) is not int or regelSemester <= 0:
            raise ValueError("Die Regelstudienzeit muss positiv sein.")
        if not isinstance(zielNotenschnitt, (int, float)) or not 1 <= zielNotenschnitt <= 4:
            raise ValueError("Die Zielnote muss zwischen 1,0 und 4,0 liegen.")
        self.name = name.strip()
        self.abschluss = abschluss
        self.gesamtECTS = gesamtECTS
        self.regelSemester = regelSemester
        self.zielNotenschnitt = float(zielNotenschnitt)
        self.semester = []

    def semesterHinzufuegen(self, semester):
        if not isinstance(semester, Semester):
            raise ValueError("Ungültiges Semester.")
        for vorhanden in self.semester:
            if vorhanden.nummer == semester.nummer or vorhanden is semester:
                raise ValueError("Das Semester ist bereits vorhanden.")
        self.semester.append(semester)
        self.semester.sort(key=lambda s: s.nummer)

    def findeSemester(self, nummer):
        for semester in self.semester:
            if semester.nummer == nummer:
                return semester
        raise ValueError("Semester nicht gefunden.")

    def verschiebeModul(self, modul, neueNummer):
        ziel = self.findeSemester(neueNummer)
        quelle = modul._semester
        if quelle is None or quelle not in self.semester:
            raise ValueError("Das Modul gehört nicht zu diesem Studiengang.")
        if quelle is ziel:
            return
        quelle.modulEntfernen(modul)
        ziel.modulHinzufuegen(modul)

    def berechneErreichteECTS(self):
        summe = 0
        for semester in self.semester:
            summe += semester.berechneECTS()
        return summe

    def berechneFortschritt(self):
        return self.berechneErreichteECTS() / self.gesamtECTS * 100

    def berechneNotenschnitt(self):
        # Nicht benotete oder nicht bestandene Prüfungen zählen nicht zum Schnitt.
        noten = []
        for semester in self.semester:
            for modul in semester.module:
                pruefung = modul.pruefung
                if pruefung.istBestanden() and pruefung.note is not None:
                    noten.append(pruefung.note)
        if noten == []:
            return None
        return sum(noten) / len(noten)

    def ermittleNaechsteOffenePruefung(self, heute=None):
        if heute is None:
            heute = datetime.date.today()
        naechste = None
        for semester in self.semester:
            for modul in semester.module:
                pruefung = modul.pruefung
                if pruefung.status != PruefungsStatus.OFFEN or pruefung.termin is None:
                    continue
                if pruefung.termin < heute:
                    continue
                if naechste is None or pruefung.termin < naechste.termin:
                    naechste = pruefung
        return naechste

    def anzahlAbgeschlosseneModule(self):
        anzahl = 0
        for semester in self.semester:
            for modul in semester.module:
                if modul.istAbgeschlossen():
                    anzahl += 1
        return anzahl

    def anzahlModule(self):
        anzahl = 0
        for semester in self.semester:
            anzahl += len(semester.module)
        return anzahl

    def aktuellesSemester(self, heute=None):
        for semester in self.semester:
            if semester.istAktuell(heute):
                return semester
        return None
