import datetime
from modelle import (Abschlussart, Modul, Pruefungsart, Pruefungsleistung, PruefungsStatus, Semester, Studiengang)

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

    p1 = Pruefungsleistung("Betriebssysteme, Rechnernetze und verteilte Systeme", Pruefungsart.KLAUSUR,
                            PruefungsStatus.BESTANDEN, heute - datetime.timedelta(days=15), 1.7)
    p2 = Pruefungsleistung("Einführung in das wissenschaftliche Arbeiten für IT und Technik", Pruefungsart.ABGABE,
                            PruefungsStatus.OFFEN, heute + datetime.timedelta(days=14))
    p3 = Pruefungsleistung("Einführung in Datenschutz und IT-Sicherheit", Pruefungsart.KLAUSUR,
                            PruefungsStatus.OFFEN, heute + datetime.timedelta(days=40))
    p4 = Pruefungsleistung("Portfolio Python", Pruefungsart.ABGABE,
                            PruefungsStatus.OFFEN)
    sem1 = studium.findeSemester(1)
    sem1.modulHinzufuegen(Modul("Betriebssysteme, Rechnernetze und verteilte Systeme", 5, p1))
    sem1.modulHinzufuegen(Modul("Einführung in das wissenschaftliche Arbeiten für IT und Technik", 5, p2))
    sem1.modulHinzufuegen(Modul("Einführung in Datenschutz und IT-Sicherheit", 5, p3))
    studium.findeSemester(2).modulHinzufuegen(Modul("Netzwerkforensik", 5, p4))
    return studium
