# Angaben

Die Eingaben der Lohnabrechnung liegen auf zwei Ebenen ([Entscheidung 0010](https://github.com/schwarm-buerokratie/wissensbasis/blob/main/entscheidungen/0010-angaben-mit-gueltigkeit.md), Felder in `module/lohnsteuer-anmeldung/rechner.md`):

- `stammdaten.yaml`: alles, was ab einem Monat gilt, bis sich etwas ändert. Eine Änderung ist ein neuer Stand mit `ab` und `beleg`, alte Stände bleiben stehen.
- `JJJJ-MM.yaml`: nur, was diesen Monat betrifft. Meist reichen zwei Zeilen:

```yaml
monat: 2027-02
zahltag: 2027-02-26
# elstam_abruf: 2027-02-03     # nur im Monat eines neuen Abrufs
# sonstiger_bezug: {bezeichnung: Tantieme 2026, betrag: 3000.00}
# abweichend: {bruttolohn_monat: 2500.00}   # gilt nur in diesem Monat
```

Den zusammengeführten Stand eines Monats zeigen, mit Herkunft je Feld:

```bash
uv run werkzeuge/lohnangaben.py <akte>/angaben JJJJ-MM
```

Belege für einen Monat erzeugen, aus dem Repository heraus:

```bash
uv run werkzeuge/lohnbelege.py <akte>/angaben/JJJJ-MM.yaml <akte>/belege/JJJJ
```
