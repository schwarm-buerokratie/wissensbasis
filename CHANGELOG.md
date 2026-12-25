# Changelog

Wesentliche Änderungen an Vision, Konzept und Werten werden hier festgehalten.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).

## [Unveröffentlicht]

### Hinzugefügt

- Konzept „Validierung mit Altfällen“: drei Prüfquellen (fachlich, amtlich, historisch), Nachrechnen und Durchspielen, Abwandlungen, Vorjahresprobe vor dem ersten echten Lauf, Rückfluss als Abdeckung ohne Beträge. Skill `modul-bauen`, Modulvorlage und Lohnmodul verweisen darauf.
- Fallakten sichern und siegeln (Entscheidung 0005): immer ein kostenloser Standardweg und ein Komfortweg, `belege/` getrennt von löschbaren `notizen/`, Siegel mit Zeitstempel und `VersionId`, Anlauftest statt Dauer-Testbetrieb, Abschnitt `sicherung:` in `akte.yaml`. Vorlagen und Verfahrensdokumentation angepasst.
- Konzept „Fallakten DSGVO- und GoBD-konform speichern“ mit Praxistest bei AWS.
- Module nach Rechtsgebiet, Zuständigkeit nach Rechtsgrundlage, Bereichspatenschaft und Übergabe einer Patenschaft (Entscheidung 0004, MODULWEG.md).
- Konzept „Welche Daten sieht der Agent?“: Schutzstufen zur Wahl, Pseudonymisierung mit ihren Grenzen, Prüfung am Lohnmodul. Grundsatz: sensibilisieren, nicht erzwingen.
- Lohnkonto als Journal, das nur angehängt wird, mit Prüfsummenkette, Stammdaten mit Änderungszähler und Korrekturen als Differenz (`werkzeuge/lohnbelege.py`, `werkzeuge/lohnkonto.py`).
- Export im Format der Digitalen LohnSchnittstelle 2027.1 (`werkzeuge/lohn_dls.py`), dazu Vorlage für die Verfahrensdokumentation.
- Aufbewahrungspflichten, Pflichtinhalte des Lohnkontos, DLS und GoBD im Modul `lohnsteuer-anmeldung`.
- Skill `modul-bauen` mit Vorlagen für Konzept und Modul, erster Entwurf aus dem Modul `lohnsteuer-anmeldung`.
- Modul `lohnsteuer-anmeldung` (Reifegrad 1) mit Rechner nach dem amtlichen Programmablaufplan.
- Fallakte getrennt vom Modul, Aktenort frei wählbar (Entscheidung 0003).
- Manifest: Grundsatz „Ohne Bezahlsoftware“. Module setzen zuerst auf kostenlose amtliche Wege und offene Werkzeuge, Ausnahmen werden begründet.

## [0.1.0] 2026-11-30

### Hinzugefügt

- README mit Stand und Überblick
- Manifest mit Motivation, Werten und Grundsätzen der Zusammenarbeit
- Vision mit Stufen bis in zehn Jahren und Gedanken zur Trägerschaft
- Konzept: Module, Schichten, Reifegrade, Schnittstellen, Pflege, Abgrenzung, Lizenzen
- Roadmap mit den ersten drei Vorgängen Elterngeld, Wohngeld und Künstlersozialabgabe
- Leitfaden zum Mitmachen mit Regeln für die Arbeit mit KI
- Lizenzen: AGPL-3.0 für Code, CC BY 4.0 für Inhalte
