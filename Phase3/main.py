"""Startpunkt für das Studien-Dashboard.

Start: python main.py
Test ohne grafische Oberfläche: python main.py --check
"""

import os
import sys

from controller import DashboardController
from repository import JsonRepository


class DashboardApp:
    def __init__(self):
        ordner = os.path.dirname(os.path.abspath(__file__))
        pfad = os.path.join(ordner, "daten", "studium.json")
        self.controller = DashboardController(JsonRepository(pfad))

    def start(self):
        # Import hier, damit --check auch ohne grafische Oberfläche funktioniert.
        from oberflaeche import DashboardView
        view = DashboardView()
        self.controller.verbindeView(view)
        self.controller.aktualisiereDashboard()
        view.mainloop()


if __name__ == "__main__":
    app = DashboardApp()
    if "--check" in sys.argv:
        daten = app.controller.aktualisiereDashboard()
        print("Studiengang:", daten["name"])
        print("ECTS:", daten["erreichteECTS"], "/", daten["gesamtECTS"])
        print("Fortschritt:", round(daten["fortschritt"], 1), "%")
        print("Abgeschlossene Module:", daten["moduleFertig"])
        print("Notenschnitt:", daten["notenschnitt"])
    else:
        app.start()
