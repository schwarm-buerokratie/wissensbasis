# Angaben dieser Person

Die Eingaben der Lohnabrechnung liegen auf zwei Ebenen ([Entscheidung 0010](https://github.com/schwarm-buerokratie/wissensbasis/blob/main/entscheidungen/0010-angaben-mit-gueltigkeit.md), Felder in `module/lohnsteuer-anmeldung/rechner.md`):

- `stammdaten.yaml`: alles zur Person, was ab einem Monat gilt, bis sich etwas ändert. Eine Änderung ist ein neuer Stand mit `ab` und `beleg`, alte Stände bleiben stehen.
- `JJJJ-MM.yaml`: nur, was diesen Monat betrifft. Meist reichen zwei Zeilen:

```yaml
monat: 2027-02
zahltag: 2027-02-26
# elstam_abruf: 2027-02-03     # nur im Monat eines neuen Abrufs
# jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 3000.00}   # im Monat der Feststellung, auch mit 0
# sonstiger_bezug: tantieme      # im Fälligkeitsmonat, Betrag aus dem Abschluss
# abweichend: {bruttolohn_monat: 2500.00}   # gilt nur in diesem Monat
```

Den zusammengeführten Stand eines Monats zeigen, mit Herkunft je Feld:

```bash
uv run werkzeuge/lohnangaben.py <akte>/personen/<nr>/angaben JJJJ-MM
```

Belege für einen Monat erzeugen, aus dem Repository heraus:

```bash
uv run werkzeuge/lohnbelege.py <akte>/personen/<nr>/angaben/JJJJ-MM.yaml <akte>/personen/<nr>/belege/JJJJ
```

Die Ausfüllhilfe der Lohnsteuer-Anmeldung mit allen Personen entsteht dabei unter `<akte>/belege/JJJJ/`; neu erzeugen mit `uv run werkzeuge/lohnanmeldung.py <akte> JJJJ-MM`.
