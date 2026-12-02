"""Anonyme Beispieldaten für den ersten Programmstart.

Die Werte sind rein fiktiv und können über die Oberfläche geändert werden.
"""

import datetime
from modelle import (
    Abschlussart, Modul, Pruefungsart, Pruefungsleistung,
    PruefungsStatus, Semester, Studiengang
)


def erstelleBeispielStudiengang(heute=None):
    if heute is None:
        heute = datetime.date.today()

    studium = Studiengang("Cybersecurity", Abschlussart.BACHELOR, 180, 6, 2.0)

    # Sechs Semester als einfache Zeiträume von jeweils 180 Tagen.
    start = heute - datetime.timedelta(days=30)
    for nummer in range(1, 7):
        anfang = start + datetime.timedelta(days=(nummer - 1) * 180)
        ende = anfang + datetime.timedelta(days=179)
        studium.semesterHinzufuegen(Semester(nummer, anfang, ende))

    p1 = Pruefungsleistung("Prüfung IT-Grundlagen", Pruefungsart.KLAUSUR,
                            PruefungsStatus.BESTANDEN, heute - datetime.timedelta(days=15), 1.7)
    p2 = Pruefungsleistung("Portfolio Python", Pruefungsart.ABGABE,
                            PruefungsStatus.OFFEN, heute + datetime.timedelta(days=14))
    p3 = Pruefungsleistung("Prüfung Statistik", Pruefungsart.KLAUSUR,
                            PruefungsStatus.OFFEN, heute + datetime.timedelta(days=40))
    p4 = Pruefungsleistung("Portfolio Netzwerke", Pruefungsart.ABGABE,
                            PruefungsStatus.OFFEN)
    sem1 = studium.findeSemester(1)
    sem1.modulHinzufuegen(Modul("IT-Grundlagen", 5, p1))
    sem1.modulHinzufuegen(Modul("OOP mit Python", 5, p2))
    sem1.modulHinzufuegen(Modul("Statistik", 5, p3))
    studium.findeSemester(2).modulHinzufuegen(Modul("Netzwerkforensik", 5, p4))
    return studium
