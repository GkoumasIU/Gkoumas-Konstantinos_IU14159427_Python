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
        self.bezeichnung = bezeichnung
        self.art = art
        self.status = status
        self.termin = termin
        self.note = note

    def istBestanden(self):
        return self.status == PruefungsStatus.BESTANDEN

    def berechneTageBisPruefung(self, heute=None):
        if self.termin is None:
            return None

        if heute is None:
            heute = datetime.date.today()

        differenz = self.termin - heute
        return differenz.days


class Modul:

    def __init__(self, titel, ects, pruefung):
        self.titel = titel
        self.ects = ects
        self.pruefung = pruefung

    @property
    def status(self):
        if self.pruefung.istBestanden():
            return ModulStatus.ABGESCHLOSSEN
        return ModulStatus.OFFEN

    def istAbgeschlossen(self):
        return self.status == ModulStatus.ABGESCHLOSSEN


class Semester:

    def __init__(self, nummer, startDatum, endDatum):
        self.nummer = nummer
        self.startDatum = startDatum
        self.endDatum = endDatum
        self.module = []

    def modulHinzufuegen(self, modul):
        self.module.append(modul)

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
        self.name = name
        self.abschluss = abschluss
        self.gesamtECTS = gesamtECTS
        self.regelSemester = regelSemester
        self.zielNotenschnitt = zielNotenschnitt
        self.semester = []

    def semesterHinzufuegen(self, semester):
        self.semester.append(semester)

    def berechneErreichteECTS(self):
        summe = 0

        for semester in self.semester:
            summe += semester.berechneECTS()

        return summe

    def berechneFortschritt(self):
        if self.gesamtECTS == 0:
            return 0

        return self.berechneErreichteECTS() / self.gesamtECTS * 100

    def berechneNotenschnitt(self):
        noten = []

        for semester in self.semester:
            for modul in semester.module:
                if modul.pruefung.note is not None:
                    noten.append(modul.pruefung.note)

        if len(noten) == 0:
            return None

        return sum(noten) / len(noten)

    def ermittleNaechsteOffenePruefung(self, heute=None):
        if heute is None:
            heute = datetime.date.today()

        naechste_pruefung = None

        for semester in self.semester:
            for modul in semester.module:
                pruefung = modul.pruefung

                if pruefung.status != PruefungsStatus.OFFEN:
                    continue

                if pruefung.termin is None:
                    continue

                if pruefung.termin < heute:
                    continue

                if naechste_pruefung is None:
                    naechste_pruefung = pruefung
                elif pruefung.termin < naechste_pruefung.termin:
                    naechste_pruefung = pruefung

        return naechste_pruefung


# --------------------------------------------------
# TESTFÄLLE
# --------------------------------------------------

heute = datetime.date(2026, 10, 27)

pruefung_oop = Pruefungsleistung(
    "Python Portfolio",
    Pruefungsart.ABGABE,
    PruefungsStatus.OFFEN,
    datetime.date(2026, 11, 5)
)

pruefung_it = Pruefungsleistung(
    "IT Grundlagen",
    Pruefungsart.KLAUSUR,
    PruefungsStatus.BESTANDEN,
    datetime.date(2026, 9, 15),
    1.7
)

pruefung_statistik = Pruefungsleistung(
    "Statistik",
    Pruefungsart.KLAUSUR,
    PruefungsStatus.OFFEN
)

modul_oop = Modul("OOP mit Python", 5, pruefung_oop)
modul_it = Modul("IT Grundlagen", 5, pruefung_it)
modul_statistik = Modul("Statistik", 5, pruefung_statistik)

semester1 = Semester(
    1,
    datetime.date(2026, 9, 1),
    datetime.date(2027, 2, 28)
)

semester1.modulHinzufuegen(modul_oop)
semester1.modulHinzufuegen(modul_it)
semester1.modulHinzufuegen(modul_statistik)

studium = Studiengang(
    "Cybersecurity",
    Abschlussart.BACHELOR,
    180,
    6,
    2.0
)

studium.semesterHinzufuegen(semester1)

print("Semester aktuell:", semester1.istAktuell(heute))
print("Tage bis OOP-Prüfung:", pruefung_oop.berechneTageBisPruefung(heute))
print("Statistik-Termin:", pruefung_statistik.berechneTageBisPruefung(heute))
print("Status OOP-Modul:", modul_oop.status.value)
print("Status IT-Modul:", modul_it.status.value)
print("Erreichte ECTS:", studium.berechneErreichteECTS())
print("Fortschritt in Prozent:", round(studium.berechneFortschritt(), 2))
print("Notenschnitt:", studium.berechneNotenschnitt())

naechste_pruefung = studium.ermittleNaechsteOffenePruefung(heute)

if naechste_pruefung is not None:
    print("Nächste offene Prüfung:", naechste_pruefung.bezeichnung)
else:
    print("Keine kommende offene Prüfung gefunden.")
