# Rechner

Die Lohnsteuer rechnet kein Sprachmodell. Der Rechner [`werkzeuge/lohnsteuer.py`](../../werkzeuge/lohnsteuer.py) setzt den amtlichen Programmablaufplan (PAP) des Bundesfinanzministeriums um, denselben, nach dem jedes Lohnprogramm rechnen muss. Der Code dafür ist aus der maschinenlesbaren Fassung des BMF erzeugt, nicht von Hand geschrieben ([werkzeuge/pap/](../../werkzeuge/pap/README.md)).

Er läuft lokal. Gehaltsdaten verlassen den Rechner nicht.

## Aufruf

```bash
uv run werkzeuge/lohnsteuer.py meine-abrechnung.yaml
```

Die Datei mit den eigenen Angaben gehört **nicht** ins Repository, sondern in die Fallakte unter `angaben/` ([Entscheidung 0003](../../entscheidungen/0003-modul-und-fallakte.md)).

## Eingabe

```yaml
monate: [2027-01, 2027-02, 2027-03]   # oder monat: 2027-01
bruttolohn_monat: 4000.00
steuerklasse: 1
kinderfreibetraege: 0
kirchensteuer: keine                  # keine, ev, rk
bundesland: sachsen                   # nur für den Kirchensteuersatz
krankenversicherung: privat           # privat oder gesetzlich
pkv_basisbeitrag_monat: 500.00        # aus den ELStAM, Wert für die Vorsorgepauschale
steuerpflichtiger_kv_zuschuss_monat: 0
geburtsjahr: 1985
```

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `monat` oder `monate` | ja | Abrechnungsmonat im Format JJJJ-MM. Mehrere Monate für eine Quartals- oder Jahresanmeldung |
| `bruttolohn_monat` | ja | steuerpflichtiges Gehalt laut Vertrag in Euro, ohne steuerfreie Sachbezüge bis 50 € (§ 8 Abs. 2 Satz 11 EStG) |
| `steuerklasse` | ja | 1 bis 6 laut ELStAM |
| `krankenversicherung` | ja | `privat` oder `gesetzlich` |
| `pkv_basisbeitrag_monat` | bei privat | Basisbeitrag Kranken- und Pflegeversicherung im Monat laut ELStAM |
| `steuerpflichtiger_kv_zuschuss_monat` | nein | Zuschuss der Gesellschaft zur Krankenversicherung, wird dem Arbeitslohn zugerechnet |
| `steuerfreier_kv_zuschuss_monat` | nein | nur für Beschäftigte mit gesetzlichem Anspruch, beim beherrschenden Geschäftsführer immer 0 |
| `kinderfreibetraege` | nein | laut ELStAM, Standard 0 |
| `kirchensteuer` | nein | `keine`, `ev` oder `rk`, Standard `keine` |
| `bundesland` | bei Kirchensteuer | 8 % in Bayern und Baden-Württemberg, sonst 9 % |
| `geburtsjahr` | nein | für den Altersentlastungsbetrag |
| `rentenversicherungspflichtig` | nein | Standard `nein` |
| `arbeitslosenversichert` | nein | Standard `nein` |
| `freibetrag_monat`, `hinzurechnung_monat` | nein | Freibetrag oder Hinzurechnung laut ELStAM |
| `kv_zusatzbeitrag_prozent`, `pv_kinderlos_zuschlag`, `pv_kinderabschlaege` | bei gesetzlich | für die Vorsorgepauschale freiwillig gesetzlich Versicherter, noch ungeprüft |

## Belege für den Monat

```bash
uv run werkzeuge/lohnbelege.py ../akten/lohnsteuer-anmeldung/<kurzname>/angaben/2027-01.yaml ../akten/lohnsteuer-anmeldung/<kurzname>/belege/2027
```

Das Skript nimmt die Beträge aus dem Rechner und schreibt, was sonst ein Lohnprogramm erzeugt:

| Datei | Wofür |
|---|---|
| `JJJJ-MM_ausfuellhilfe.md` | jedes Feld der Lohnsteuer-Anmeldung mit Kennzahl und Wert, dazu Fälligkeit und Prüfpunkte vor dem Absenden |
| `JJJJ-MM_verdienstabrechnung.md` | Abrechnung in Textform für die beschäftigte Person (§ 108 GewO) |
| `lohnkonto-JJJJ.csv` | Lohnkonto mit einer Zeile je Monat (§ 41 EStG, § 4 LStDV), ein zweiter Lauf für denselben Monat überschreibt die Zeile |

Zusätzlich zu den Feldern unten liest es `zahltag`, `steuerfreier_sachbezug_monat` und die Blöcke `arbeitgeber` (name, anschrift, steuernummer) und `arbeitnehmer` (name, anschrift, steuer_id). Ein ausgedachtes Beispiel liegt in [beispiel-abrechnung.yaml](beispiel-abrechnung.yaml).

Übermittelt wird nichts. Mein ELSTER hat keine Testumgebung, und die maschinelle Übermittlung ginge nur über die geschlossene ERiC-Bibliothek. Deshalb überträgt die Person die Werte aus der Ausfüllhilfe selbst.

## Ausgabe

Lohnsteuer, Solidaritätszuschlag und Kirchensteuer je Monat, bei mehreren Monaten die Summe, und die Eingaben, mit denen der PAP gerechnet hat. Die Beträge gehören in diese Felder der Lohnsteuer-Anmeldung in Mein ELSTER:

| Kennzahl | Inhalt |
|---|---|
| 86 | Zahl der Arbeitnehmer, hier 1 |
| 42 | Summe der einzubehaltenden Lohnsteuer |
| 48 | Verbleiben, hier gleich Kennzahl 42 |
| 49 | Solidaritätszuschlag |
| 61 | evangelische Kirchensteuer |
| 62 | römisch-katholische Kirchensteuer |
| 83 | Gesamtbetrag, rechnet ELSTER selbst |

Die Kennzahlen stimmen mit einer echten Lohnsteuer-Anmeldung 2026 überein, die eine Kanzlei mit ihrer Lohnsoftware erstellt hat, und mit der Zweitquelle [Haufe](https://www.haufe.de/id/beitrag/lohnsteuer-anmeldung-und-beitragsnachweis-verfahren-21-auszufuellende-kennziffern-HI2581618.html). Für 2027 vor der ersten Abgabe trotzdem am Formular in Mein ELSTER prüfen.

## Praxisabgleich

Am 24.12.2026 hat der Rechner einen kompletten Jahresverlauf 2026 einer Kanzlei-Abrechnung für einen beherrschenden Gesellschafter-Geschäftsführer (privat versichert, Steuerklasse I) auf den Cent reproduziert, jeden Monat und die Jahressumme. Der PKV-Basisbeitrag war dabei aus dem Ergebnis zurückgerechnet, nicht aus den ELStAM abgelesen. Die Zahlen selbst stehen nicht im Repository.

## Was der Rechner annimmt

- **Beherrschender Gesellschafter-Geschäftsführer:** keine Renten- und Arbeitslosenversicherung (`KRV=1`, `ALV=1` im PAP), laut BMF-Schreiben vom 14.08.2025, Rn. 11.
- **Kein steuerfreier Zuschuss:** Ein Zuschuss zur Krankenversicherung ist steuerpflichtig und wird dem Arbeitslohn zugeschlagen.
- **Kirchensteuer:** Bemessungsgrundlage aus dem PAP mal Landessatz, auf Cent abgerundet. Kappung und Mindestbeträge einzelner Länder sind nicht berücksichtigt.
- **2027:** vorläufig nach PAP 2026 (BMF vom 04.12.2026). Der Rechner sagt das bei jedem Monat ab Januar 2027 dazu.

## Prüfen

```bash
uv run werkzeuge/pruefen.py module/lohnsteuer-anmeldung
```

Neben den Regeln rechnet das Prüfskript jeden Fall in [`rechenfaelle/`](rechenfaelle/) nach. Die Erwartungswerte für Lohnsteuer, Soli und Bemessungsgrundlage der Kirchensteuer stammen aus der externen Testschnittstelle des BMF-Steuerrechners. Neue Fälle legt man mit ausgedachten Werten an und gleicht sie so ab:

```bash
uv run werkzeuge/lohnsteuer.py --bmf module/lohnsteuer-anmeldung/rechenfaelle/<fall>.yaml
```

Die Schnittstelle ist laut BMF nur für Programmtests freigegeben. Deshalb ruft sie der Rechner im normalen Betrieb nie auf, und echte Gehaltsdaten gehen dort nicht hin.
