"""Benutzeroberfläche des Dashboards mit CustomTkinter.

Die View zeigt nur übergebene Daten an und sendet Aktionen per Callback.
Fachliche Berechnungen und Dateizugriffe sind nicht Aufgabe dieser Klasse.
"""

import tkinter.messagebox as messagebox
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

HINTERGRUND = "#101827"
KARTE = "#1B2638"
AKZENT = "#42D3A4"
HELL = "#EFF4FA"
GRAU = "#9FAFC4"


class DashboardView(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=HINTERGRUND)
        self.title("Studien-Dashboard | Cybersecurity")
        self.geometry("1180x760")
        self.minsize(1000, 650)
        self.callbacks = {}
        self.daten = {}
        self._erstelleLayout()

    def setzeCallbacks(self, modulSpeichern, modulLoeschen, speichern, laden, demo):
        self.callbacks = {
            "modulSpeichern": modulSpeichern,
            "modulLoeschen": modulLoeschen,
            "speichern": speichern,
            "laden": laden,
            "demo": demo
        }

    def _erstelleLayout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        seite = ctk.CTkFrame(self, width=205, fg_color="#172235", corner_radius=0)
        seite.grid(row=0, column=0, sticky="ns")
        seite.grid_propagate(False)
        ctk.CTkLabel(seite, text="STUDIUM", font=("Arial", 24, "bold"),
                     text_color=AKZENT).pack(padx=22, pady=(30, 2), anchor="w")
        ctk.CTkLabel(seite, text="Mein Dashboard", font=("Arial", 13),
                     text_color=GRAU).pack(padx=23, pady=(0, 35), anchor="w")

        self._seitenButton(seite, "+ Modul hinzufügen", self.oeffneModulDialog, AKZENT, "#102319")
        self._seitenButton(seite, "Daten speichern", lambda: self._aktion("speichern"))
        self._seitenButton(seite, "Daten neu laden", lambda: self._aktion("laden"))
        self._seitenButton(seite, "Demo zurücksetzen", self._demoBestaetigen)
        ctk.CTkLabel(seite, text="Lokal gespeichert als JSON\nKeine Campus-Anbindung",
                     text_color=GRAU, justify="left", font=("Arial", 11)).pack(
                         side="bottom", anchor="w", padx=20, pady=25)

        inhalt = ctk.CTkScrollableFrame(self, fg_color="transparent")
        inhalt.grid(row=0, column=1, sticky="nsew", padx=25, pady=20)
        for spalte in range(3):
            inhalt.grid_columnconfigure(spalte, weight=1)

        self.titel = ctk.CTkLabel(inhalt, text="Studien-Dashboard", font=("Arial", 30, "bold"),
                                  text_color=HELL, anchor="w")
        self.titel.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(2, 0))
        self.untertitel = ctk.CTkLabel(inhalt, text="", font=("Arial", 13),
                                       text_color=GRAU, anchor="w")
        self.untertitel.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 18))

        fortschrittKarte = ctk.CTkFrame(inhalt, fg_color=KARTE, corner_radius=16)
        fortschrittKarte.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(0, 12))
        fortschrittKarte.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(fortschrittKarte, text="GESAMTFORTSCHRITT", text_color=GRAU,
                     font=("Arial", 12, "bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 5))
        self.fortschrittText = ctk.CTkLabel(fortschrittKarte, text="0 %", text_color=HELL,
                                            font=("Arial", 24, "bold"))
        self.fortschrittText.grid(row=0, column=1, padx=20, pady=(12, 3))
        self.balken = ctk.CTkProgressBar(fortschrittKarte, height=14, corner_radius=7,
                                         progress_color=AKZENT, fg_color="#31435B")
        self.balken.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(4, 18))
        self.balken.set(0)

        self.karten = {}
        titelNamen = ["ECTS ERREICHT", "MODULE FERTIG", "NOTENDURCHSCHNITT"]
        for spalte, name in enumerate(titelNamen):
            karte = ctk.CTkFrame(inhalt, fg_color=KARTE, corner_radius=16)
            karte.grid(row=3, column=spalte, sticky="nsew", padx=(0 if spalte == 0 else 5,
                                                                    0 if spalte == 2 else 5), pady=(0, 15))
            ctk.CTkLabel(karte, text=name, font=("Arial", 11, "bold"),
                         text_color=GRAU).pack(anchor="w", padx=18, pady=(16, 7))
            zahl = ctk.CTkLabel(karte, text="-", font=("Arial", 27, "bold"),
                                text_color=HELL)
            zahl.pack(anchor="w", padx=18)
            info = ctk.CTkLabel(karte, text="", font=("Arial", 11), text_color=GRAU)
            info.pack(anchor="w", padx=18, pady=(3, 18))
            self.karten[name] = (zahl, info)

        terminKarte = ctk.CTkFrame(inhalt, fg_color=KARTE, corner_radius=16)
        terminKarte.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 15))
        ctk.CTkLabel(terminKarte, text="NÄCHSTE OFFENE PRÜFUNG", font=("Arial", 11, "bold"),
                     text_color=GRAU).pack(anchor="w", padx=20, pady=(14, 2))
        self.naechsteText = ctk.CTkLabel(terminKarte, text="-", font=("Arial", 18, "bold"),
                                         text_color=HELL)
        self.naechsteText.pack(anchor="w", padx=20)
        self.naechsteInfo = ctk.CTkLabel(terminKarte, text="", font=("Arial", 12),
                                         text_color=AKZENT)
        self.naechsteInfo.pack(anchor="w", padx=20, pady=(2, 15))

        kopf = ctk.CTkFrame(inhalt, fg_color="transparent")
        kopf.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(7, 8))
        ctk.CTkLabel(kopf, text="Module und Prüfungstermine", font=("Arial", 19, "bold"),
                     text_color=HELL).pack(side="left")
        ctk.CTkButton(kopf, text="+ Neues Modul", command=self.oeffneModulDialog,
                      fg_color=AKZENT, text_color="#102319", hover_color="#74E2BE",
                      height=32, width=135).pack(side="right")

        self.liste = ctk.CTkFrame(inhalt, fg_color=KARTE, corner_radius=14)
        self.liste.grid(row=6, column=0, columnspan=3, sticky="nsew")
        self.liste.grid_columnconfigure(0, weight=1)
        self.zeilen = ctk.CTkScrollableFrame(self.liste, fg_color="transparent", height=235)
        self.zeilen.grid(row=1, column=0, sticky="nsew", padx=10, pady=(2, 10))
        self.zeilen.grid_columnconfigure(0, weight=3)
        self.zeilen.grid_columnconfigure(1, weight=1)
        self.zeilen.grid_columnconfigure(2, weight=1)
        self.zeilen.grid_columnconfigure(3, weight=2)
        self.zeilen.grid_columnconfigure(4, weight=2)
        self.zeilen.grid_columnconfigure(5, weight=1)
        self.zeilen.grid_columnconfigure(6, weight=2)
        spalten = ["Modul", "Sem.", "Art", "Termin", "Status", "Note", "Aktionen"]
        for nummer, text in enumerate(spalten):
            ctk.CTkLabel(self.zeilen, text=text, text_color=GRAU,
                         font=("Arial", 11, "bold")).grid(row=0, column=nummer, sticky="w", padx=6, pady=(7, 10))

    def _seitenButton(self, parent, text, funktion, farbe="#26364B", textfarbe=HELL):
        ctk.CTkButton(parent, text=text, command=funktion, fg_color=farbe,
                      text_color=textfarbe, hover_color="#38516A", height=39,
                      anchor="w").pack(fill="x", padx=15, pady=5)

    def _aktion(self, name):
        if name in self.callbacks:
            self.callbacks[name]()

    def zeigeDashboard(self, daten):
        """Zeigt ausschließlich die vom Controller übergebenen Werte an."""
        self.daten = daten
        semester = daten["semesterAktuell"]
        semesterText = f"Semester {semester} von {daten['regelSemester']}" if semester else "Kein aktuelles Semester"
        self.titel.configure(text=f"{daten['name']}  ·  {daten['abschluss']}")
        self.untertitel.configure(text=f"{semesterText}   |   {daten['demoHinweis']}")
        self.fortschrittText.configure(text=f"{daten['fortschritt']:.1f} %")
        self.balken.set(daten["fortschritt"] / 100)

        self.karten["ECTS ERREICHT"][0].configure(text=f"{daten['erreichteECTS']} / {daten['gesamtECTS']}")
        self.karten["ECTS ERREICHT"][1].configure(text="ECTS aus bestandenen Modulen")
        self.karten["MODULE FERTIG"][0].configure(text=f"{daten['moduleFertig']} / {daten['moduleGesamt']}")
        self.karten["MODULE FERTIG"][1].configure(text="Erfasste Module")
        schnitt = daten["notenschnitt"]
        self.karten["NOTENDURCHSCHNITT"][0].configure(
            text=f"{schnitt:.2f}".replace(".", ",") if schnitt is not None else "–")
        if schnitt is None:
            notenInfo = f"Ziel: {daten['zielNotenschnitt']:.1f} | noch keine Note"
        elif schnitt <= daten["zielNotenschnitt"]:
            notenInfo = f"Ziel: {daten['zielNotenschnitt']:.1f} | erreicht"
        else:
            notenInfo = f"Ziel: {daten['zielNotenschnitt']:.1f} | noch offen"
        self.karten["NOTENDURCHSCHNITT"][1].configure(text=notenInfo.replace(".", ","))
        naechste = daten["naechstePruefung"]
        if naechste is None:
            self.naechsteText.configure(text="Keine kommende Prüfung mit Termin")
            self.naechsteInfo.configure(text="Offene Prüfungen ohne Termin werden nicht berücksichtigt.")
        else:
            self.naechsteText.configure(text=naechste["bezeichnung"])
            tage = naechste["tage"]
            info = f"{naechste['datum']}   ·   heute" if tage == 0 else f"{naechste['datum']}   ·   in {tage} Tagen"
            self.naechsteInfo.configure(text=info)

        # Bestehende Zeilen entfernen und aus den neuen Daten neu aufbauen.
        for widget in self.zeilen.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()
        for zeilennummer, modul in enumerate(daten["module"], 1):
            note = str(modul["note"]).replace(".", ",") if modul["note"] is not None else "–"
            werte = [modul["titel"], str(modul["semester"]), modul["art"],
                     modul["termin"] or "–", modul["status"], note]
            for spalte, wert in enumerate(werte):
                ctk.CTkLabel(self.zeilen, text=wert, font=("Arial", 11),
                             text_color=AKZENT if spalte == 4 and wert == "Bestanden" else HELL,
                             anchor="w").grid(row=zeilennummer, column=spalte,
                                              sticky="ew", padx=6, pady=7)
            aktionen = ctk.CTkFrame(self.zeilen, fg_color="transparent")
            aktionen.grid(row=zeilennummer, column=6, sticky="w", padx=4)
            ctk.CTkButton(aktionen, text="Ändern", width=61, height=27,
                          fg_color="#334763", command=lambda m=modul: self.oeffneModulDialog(m)).pack(side="left", padx=2)
            ctk.CTkButton(aktionen, text="×", width=28, height=27,
                          fg_color="#67343C", hover_color="#83424D",
                          command=lambda m=modul: self._modulLoeschen(m)).pack(side="left", padx=2)

    def _modulLoeschen(self, modul):
        if messagebox.askyesno("Modul löschen", f"Soll '{modul['titel']}' gelöscht werden?", parent=self):
            self._aktionMitWert("modulLoeschen", modul)

    def _aktionMitWert(self, name, wert):
        if name in self.callbacks:
            self.callbacks[name](wert)

    def _demoBestaetigen(self):
        if messagebox.askyesno("Beispieldaten zurücksetzen",
                               "Alle aktuellen Module werden durch die Beispieldaten ersetzt. Fortfahren?", parent=self):
            self._aktion("demo")

    def oeffneModulDialog(self, modul=None):
        """Formular zum Anlegen oder Ändern eines Moduls."""
        fenster = ctk.CTkToplevel(self)
        fenster.title("Modul bearbeiten" if modul else "Modul hinzufügen")
        fenster.geometry("480x590")
        fenster.resizable(False, False)
        fenster.configure(fg_color=HINTERGRUND)
        fenster.transient(self)
        fenster.grab_set()
        fenster.focus()

        container = ctk.CTkScrollableFrame(fenster, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=25, pady=15)
        container.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(container, text="Moduldaten", font=("Arial", 23, "bold"),
                     text_color=HELL).grid(row=0, column=0, sticky="w", pady=(5, 12))

        def eingabefeld(zeile, label, wert=""):
            ctk.CTkLabel(container, text=label, text_color=GRAU,
                         font=("Arial", 12)).grid(row=zeile, column=0, sticky="w", pady=(7, 2))
            feld = ctk.CTkEntry(container, height=33)
            feld.grid(row=zeile + 1, column=0, sticky="ew")
            if wert != "":
                feld.insert(0, str(wert))
            return feld

        titel = eingabefeld(1, "Modulname", modul["titel"] if modul else "")
        ects = eingabefeld(3, "ECTS", modul["ects"] if modul else "5")
        bezeichnung = eingabefeld(5, "Prüfungsbezeichnung",
                                  modul["bezeichnung"] if modul else "")

        ctk.CTkLabel(container, text="Semester", text_color=GRAU).grid(row=7, column=0, sticky="w", pady=(8, 2))
        semesterWerte = [str(n) for n in self.daten.get("semesterWerte", [1])]
        semester = ctk.CTkOptionMenu(container, values=semesterWerte)
        semester.grid(row=8, column=0, sticky="ew")
        semester.set(str(modul["semester"]) if modul else semesterWerte[0])

        ctk.CTkLabel(container, text="Prüfungsart", text_color=GRAU).grid(row=9, column=0, sticky="w", pady=(8, 2))
        art = ctk.CTkOptionMenu(container, values=["Klausur", "Abgabe"])
        art.grid(row=10, column=0, sticky="ew")
        art.set(modul["art"] if modul else "Klausur")

        ctk.CTkLabel(container, text="Status", text_color=GRAU).grid(row=11, column=0, sticky="w", pady=(8, 2))
        status = ctk.CTkOptionMenu(container, values=["Offen", "Bestanden", "Nicht bestanden"])
        status.grid(row=12, column=0, sticky="ew")
        status.set(modul["status"] if modul else "Offen")

        termin = eingabefeld(13, "Prüfungstermin (TT.MM.JJJJ, optional)",
                             modul["termin"] if modul else "")
        note = eingabefeld(15, "Note (optional, z. B. 1,7)",
                           str(modul["note"]).replace(".", ",") if modul and modul["note"] is not None else "")

        def uebernehmen():
            eingabe = {
                "titel": titel.get(), "ects": ects.get(), "bezeichnung": bezeichnung.get(),
                "semester": semester.get(), "art": art.get(), "status": status.get(),
                "termin": termin.get(), "note": note.get()
            }
            if self.callbacks["modulSpeichern"](eingabe, modul):
                fenster.destroy()

        ctk.CTkButton(container, text="Speichern", command=uebernehmen,
                      fg_color=AKZENT, text_color="#102319", height=40).grid(
                          row=17, column=0, sticky="ew", pady=(19, 15))

    def zeigeMeldung(self, titel, text, fehler=False):
        if fehler:
            messagebox.showerror(titel, text, parent=self)
        else:
            messagebox.showinfo(titel, text, parent=self)
