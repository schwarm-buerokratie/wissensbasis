# 0002 Rechner liegen im Kern und rechnen nach amtlichen Vorgaben

- **Stand:** Entwurf, 24.12.2026
- **Anlass:** Modul `lohnsteuer-anmeldung`, das erste Modul mit einer echten Rechnung

## Ausgangslage

[Entscheidung 0001](0001-modulformat-erster-entwurf.md) hält Regeln deklarativ und verschiebt Rechnungen, die über Vergleiche hinausgehen, in den Kern. Die Lohnsteuer ist so eine Rechnung. Für sie gibt es eine amtliche Vorgabe: Das Bundesfinanzministerium veröffentlicht jedes Jahr den Programmablaufplan (PAP), auch als maschinenlesbaren Pseudocode.

## Entscheidungen

1. **Ein Rechner ist ein Skript unter `werkzeuge/`**, kein Code im Modulordner. Module bleiben Markdown und YAML. Ein Modul verweist in `modul.yaml` mit `rechner: werkzeuge/<name>.py` auf seinen Rechner.
2. **Gibt es eine amtliche maschinenlesbare Vorgabe, wird der Code daraus erzeugt, nicht nachprogrammiert.** Für die Lohnsteuer: XML des BMF unter `werkzeuge/pap/`, Python-Code daraus mit LstGen. Die Quelle liegt im Repository, damit jede Version nachvollziehbar bleibt.
3. **Rechenfälle prüfen den Rechner.** Je Modul liegen unter `rechenfaelle/*.yaml` ausgedachte Fälle mit Eingabe (`abrechnung`) und erwarteten Beträgen (`erwartet`). Der Rechner stellt `check_cases(modulordner)` bereit, `werkzeuge/pruefen.py` ruft das auf, wenn `modul.yaml` einen Rechner nennt. Die Erwartungswerte kommen aus einer unabhängigen amtlichen Quelle, bei der Lohnsteuer aus der Testschnittstelle des BMF-Steuerrechners.
4. **Rechner laufen lokal.** Echte Angaben der Person verlassen den Rechner nicht. Externe Dienste dürfen nur mit ausgedachten Testfällen angesprochen werden.
5. **Der Agent rechnet nie selbst.** Er schreibt die Angaben in eine Eingabedatei, ruft den Rechner auf und gibt dessen Ergebnis weiter.

## Offen

- Für Elterngeld und Wohngeld gibt es keinen amtlichen Pseudocode. Dort bleibt die Anbindung an GETTSIM die naheliegende Wahl.
- Die Eingabefelder des Rechners heißen noch nicht in allen Fällen wie die Fragen des Moduls (`kv_zuschuss_monat` gegenüber `steuerpflichtiger_kv_zuschuss_monat`). Ob Rechner die Antworten des Moduls direkt lesen, klärt das nächste Modul mit Rechner.
