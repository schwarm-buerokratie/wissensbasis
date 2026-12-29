# Rechner

Die Lohnsteuer rechnet kein Sprachmodell. Der Rechner [`werkzeuge/lohnsteuer.py`](../../werkzeuge/lohnsteuer.py) setzt den amtlichen Programmablaufplan (PAP) des Bundesfinanzministeriums um, denselben, nach dem jedes Lohnprogramm rechnen muss. Der Code dafür ist aus der maschinenlesbaren Fassung des BMF erzeugt, nicht von Hand geschrieben ([werkzeuge/pap/](../../werkzeuge/pap/README.md)).

Er läuft lokal. Gehaltsdaten verlassen den Rechner nicht.

## Programmumfang und Grenzen

> **Lies das vor der ersten Nutzung.** Wir geben diese Hinweise nach § 87c Abs. 2 AO. Ob die Vorschrift für einen Rechner ohne Übermittlung gilt, ist offen. Wir halten uns trotzdem daran ([Konzept](../../konzepte/open-source-werkzeuge-und-haftung.md)).
>
> **Was der Rechner kann:** Lohnsteuer, Solidaritätszuschlag und Kirchensteuer für eine Person mit laufendem Monatsgehalt und, wenn eine anfällt, einer Tantieme als sonstigem Bezug nach dem amtlichen Programmablaufplan, Steuerklassen 1 bis 6, privat oder gesetzlich krankenversichert, ohne Renten- und Arbeitslosenversicherung. Gebaut und geprüft ist er für den beherrschenden Gesellschafter-Geschäftsführer, der als einzige Person Lohn aus seiner Gesellschaft bezieht. Er erzeugt Lohnkonto, Ausfüllhilfe und Verdienstabrechnung und übermittelt nichts.
>
> **Was er nicht oder nicht richtig verarbeitet:**
> - Sonstige Bezüge außer der Tantieme, also Urlaubs- und Weihnachtsgeld, andere Einmalzahlungen und Abfindungen. Rechnen könnte er sie wie die Tantieme, die Regeln dazu stehen aber nicht im Modul. Ermäßigt besteuerte Bezüge (Fünftelregelung, Entschädigungen) rechnet er nicht.
> - Die Höhe der Tantieme. Sie kommt aus dem festgestellten Jahresabschluss.
> - Dienstwagen und andere Sachbezüge außer steuerfreien bis 50 € im Monat, betriebliche Altersversorgung, Pensionszusagen, Faktorverfahren.
> - Weitere Beschäftigte, Minijobs und alle Meldungen an die Sozialversicherung.
> - Renten- und arbeitslosenversicherungspflichtige Beschäftigte. Die Felder gibt es, geprüft sind sie nicht.
> - Freiwillig gesetzlich Versicherte: Die Vorsorgepauschale ist noch an keinem Rechenfall geprüft.
> - Kirchensteuer: Kappung und Mindestbeträge einzelner Länder fehlen.
> - Monate ab Januar 2027 rechnet er vorläufig nach dem PAP 2026. Sobald der PAP 2027 vorliegt, sind sie neu zu rechnen und zu korrigieren.
> - Für 2022 und 2023 kennt er je zwei Fassungen des PAP: 2022 die ursprüngliche und die ab Juni nach dem Steuerentlastungsgesetz 2022, 2023 die ursprüngliche und die nach dem Jahressteuergesetz 2022 korrigierte. Gerechnet wird mit der jeweils späteren, die frühere nutzt das Ablaufwerkzeug für Szenarien. Beide Jahre dienen Nachrechnungen alter Abrechnungen. 2023 geht nur bis Juni, 2024 und 2025 fehlen.
>
> **Fälle außerhalb des Moduls melden eine Warnung**, ebenso wie unbekannte Felder: ein steuerfreier Sachbezug über 50 €, ein sonstiger Bezug, der keine Tantieme ist, und Lohn für Dezember, der später als drei Wochen nach Jahresende gezahlt wird. Das Belegskript bucht dann nur mit `--trotz-warnung`.
>
> **Unbekannte Felder melden eine Warnung.** Steht in der Eingabedatei ein Feld, das er nicht kennt, rechnet er trotzdem, schreibt aber über und unter das Ergebnis „Ergebnis unter Vorbehalt“ mit allen Warnungen und endet mit Exit-Code 2 statt 0. Bei einem Tippfehler schlägt er den gemeinten Namen vor. Bei Dienstwagen, Abfindungen, Altersversorgung und Faktorverfahren sagt er, dass er den Fall nicht abdeckt. Bei Feldern wie `tantieme` oder `bonus` verweist er auf `sonstiger_bezug`. Das Belegskript bucht mit Warnungen erst nach ausdrücklicher Bestätigung (`--trotz-warnung`). Eigene Anmerkungen gehören unter `notizen:`, das liest er nicht.
>
> Die Grenzen des ganzen Moduls stehen in [`modul.yaml`](modul.yaml) unter `grenzen:`.

**Freigaben** sind mit einem Prüfprotokoll belegt. Vor jeder Freigabe läuft

```bash
uv run werkzeuge/pruefen.py --protokoll --anlass "Freigabe <was sich ändert>" module/lohnsteuer-anmeldung
```

auf dem committeten Stand. Das Skript schreibt nach [`pruefprotokolle/`](pruefprotokolle/) Zeitpunkt, Commit, Ergebnis je Fall und eine Programmauflistung mit SHA-256 jeder beteiligten Datei. Das Protokoll wird committet und bleibt im Repository, mindestens fünf Jahre ab Ende des Jahres der Freigabe (§ 87c Abs. 3 AO).

## Aufruf

```bash
uv run werkzeuge/lohnsteuer.py meine-abrechnung.yaml
```

Die Datei mit den eigenen Angaben gehört **nicht** ins Repository, sondern in die Fallakte unter `angaben/` ([Entscheidung 0003](../../entscheidungen/0003-modul-und-fallakte.md)). Dort liegen die Angaben auf zwei Ebenen, Stammdaten mit Gültigkeit und Monat (Abschnitt „Angaben in der Akte“). Liegt neben der Monatsdatei eine `stammdaten.yaml`, führt der Rechner beide zusammen. Die flache Datei, die dieser Abschnitt beschreibt, bleibt das Austauschformat: So sehen Rechenfälle und Beispiele aus, und so gibt `lohnangaben.py --flach` einen Monat aus.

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
| `sonstiger_bezug` | nein | Tantieme in diesem Monat, siehe unten |

### Sonstiger Bezug

Fließt in einem Monat eine Tantieme zu (Regeln `tantieme_zufluss` und `tantieme_sonstiger_bezug`), kommt sie in die Eingabedatei dieses Monats. Die Datei enthält dann genau einen `monat`, nicht `monate`.

```yaml
monat: 2027-12
bruttolohn_monat: 4000.00
# … übrige Angaben wie oben
sonstiger_bezug:
  bezeichnung: Tantieme 2026
  betrag: 3000.00
  # jahresarbeitslohn: 48000.00         # nur wenn das Gehalt im Jahr wechselt
  # bisherige_sonstige_bezuege: 0       # schon gezahlte sonstige Bezüge dieses Jahres
```

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `bezeichnung` | ja | erscheint auf Verdienstabrechnung und im Lohnjournal, etwa „Tantieme 2026“ |
| `betrag` | ja | Bruttobetrag in Euro laut festgestelltem Jahresabschluss |
| `jahresarbeitslohn` | nein | voraussichtlicher Jahresarbeitslohn des Zuflussjahres ohne diesen Bezug (§ 39b Abs. 3 Satz 1 EStG). Ohne Angabe und mit Stammdaten: abgeleitet aus Lohnjournal und Ständen (siehe unten). Ohne Stammdaten: zwölfmal Monatslohn plus `bisherige_sonstige_bezuege` |
| `bisherige_sonstige_bezuege` | nein | im selben Kalenderjahr schon gezahlte sonstige Bezüge. Ohne Angabe und mit Stammdaten: Summe der Lohnart 1200 im Lohnjournal, sonst 0 |

Der PAP rechnet die Jahreslohnsteuer mit und ohne den Bezug, die Differenz ist die Lohnsteuer auf die Tantieme. Der Soli darauf fällt an, sobald die Jahreslohnsteuer mit Tantieme die Freigrenze übersteigt, dann ohne Milderungszone. Der Rechner zeigt die Steuer auf den Bezug in einer eigenen Zeile, die Anmeldung enthält die Summe. Im Lohnkonto steht die Tantieme als Lohnart 1200 (im DLS-Export Steuerschlüssel 3, sonstiger Bezug).

## Angaben in der Akte: Stammdaten und Monat

In der Akte liegen die Angaben nicht als eine Datei je Monat, sondern auf zwei Ebenen ([Entscheidung 0010](../../entscheidungen/0010-angaben-mit-gueltigkeit.md)). Seit [Entscheidung 0014](../../entscheidungen/0014-lohnakte-je-arbeitgeber.md) gehört die Akte dem Arbeitgeber: Die Felder `arbeitgeber`, `anmeldezeitraum`, `fall.rechtsform`, `fall.lohnsteuer_vorjahr`, `fall.elster_zertifikat` und `fall.elstam_angemeldet` stehen als Stände in `angaben/arbeitgeber.yaml`, alles andere je Person unter `personen/<personalnummer>/angaben/`. Die Werkzeuge führen beide Ebenen zusammen, die Herkunft jedes Feldes nennt die Datei. `fall.weitere_beschaeftigte` leiten sie aus der Zahl der Personen mit Lohn im Monat ab. Vorlage: `vorlagen/lohnakte/`. Das Beispiel unten zeigt der Kürze halber alle Felder in einem Stand.

| Datei | Inhalt |
|---|---|
| `angaben/stammdaten.yaml` | Liste `staende`. Jeder Stand gilt ab seinem Monat (`ab: JJJJ-MM`), bis ein späterer Stand ein Feld ändert. Der erste ist vollständig, jeder weitere nennt nur die Änderung und unter `beleg`, woher sie kommt. Antworten auf die Fragen, die der Rechner nicht liest, stehen unter `fall:` |
| `angaben/JJJJ-MM.yaml` | nur `monat`, `zahltag`, `elstam_abruf`, `sonstiger_bezug`, `jahresabschluss` und `tantieme_verzicht` (siehe Tantieme unten), `abweichend` (gilt nur in diesem Monat) und `notizen` |

```yaml
# stammdaten.yaml (ausgedachte Werte, gekürzt)
staende:
  - ab: 2027-01
    beleg: Geschäftsführervertrag vom 01.12.2026, ELStAM-Abruf vom 07.01.2027
    fall: {rechtsform: ug, beteiligung_prozent: 100, weitere_beschaeftigte: nein, sonderverguetungen: nein, tantieme: ja, lohnsteuer_vorjahr: 9000}
    arbeitgeber: {name: Beispiel UG (haftungsbeschränkt), steuernummer: 201/000/00000}
    arbeitnehmer: {vorname: Alex, nachname: Muster, geburtsdatum: 1988-01-01, steuer_id: "00000000000"}
    anmeldezeitraum: monat
    bruttolohn_monat: 5000.00
    steuerklasse: 1
    krankenversicherung: privat
    pkv_basisbeitrag_monat: 520.00
  - ab: 2027-07
    beleg: Gesellschafterbeschluss vom 20.06.2027
    bruttolohn_monat: 5500.00
```

```bash
uv run werkzeuge/lohnangaben.py <akte>/personen/1/angaben 2027-07            # zusammengeführter Stand, Herkunft je Feld
uv run werkzeuge/lohnangaben.py <akte>/personen/1/angaben 2027-07 --flach    # nur die flache Datei
```

So wird zusammengeführt: alle Stände bis zum Monat der Reihe nach, Gruppen (`arbeitgeber`, `arbeitnehmer`, `sachbezug`, `fall`) Feld für Feld, darüber `abweichend` und die übrigen Felder der Monatsdatei. Ein ELStAM-Abruf gilt weiter, bis eine spätere Monatsdatei einen neuen nennt. Das Geburtsjahr nimmt der Rechner aus `arbeitnehmer.geburtsdatum`, `geburtsjahr` braucht es nicht.

Das Werkzeug lehnt ab, was nach einem Fehler aussieht: ein Stammdatenfeld direkt in der Monatsdatei (gehört nach `stammdaten.yaml` oder unter `abweichend`), ein späterer Stand ohne `beleg`, eine Monatsdatei mit `monate`. Zwei Stände mit demselben `ab` sind erlaubt: Der spätere in der Liste ist eine Korrektur und gilt. Gebuchte Stände werden so nie umgeschrieben. Rechnet ein schon gebuchter Monat mit den heutigen Angaben anders als im Lohnjournal (Lohn, Lohnsteuer, Soli oder Kirchensteuer), weil ein Stand rückwirkend eingefügt wurde, nennt es die Monate als Änderung, und gebucht wird erst nach Bestätigung. Dann ist eine Korrektur nötig. Monate, die vor der Umstellung aus einer flachen Datei gebucht wurden, rechnet es dabei als flache Datei nach.

Für einen sonstigen Bezug leitet es die Jahreswerte ab, wenn die Monatsdatei sie nicht nennt (R 39b.6 Abs. 2 LStR): `bisherige_sonstige_bezuege` ist die Summe der Lohnart 1200 im Lohnjournal des Jahres vor dem Monat. `jahresarbeitslohn` ist der laufende Arbeitslohn der Vormonate laut Lohnjournal, dazu Monatslohn und steuerpflichtiger Zuschuss vom Zuflussmonat bis Dezember nach den bekannten Ständen, dazu die bisherigen sonstigen Bezüge. Monate vor `arbeitnehmer.eintritt` oder nach `austritt` zählen nicht, und einen solchen Monat rechnet das Werkzeug gar nicht ab. Ist ein Vormonat nicht gebucht, nimmt es ihn aus den Ständen an und sagt das. Gilt für einen Vormonat weder eine Buchung noch ein Stand (erster Stand mitten im Jahr), bricht es ab: dann `eintritt` oder `jahresarbeitslohn` eintragen. Ist der Monat mit dem sonstigen Bezug schon gebucht, gelten die Jahreswerte aus seinem Protokoll weiter. Für den Steuerabzug zählt, was bei der Zahlung voraussichtlich war, ein späterer Stand ändert daran nichts.

### Änderungsanzeige

Ein Monat, in dem sich nichts ändert, läuft mechanisch durch. Aufmerksamkeit braucht nur, was anders ist als im Vormonat. Das zeigt

```bash
uv run werkzeuge/lohnangaben.py <akte>/personen/1/angaben 2027-07 --aenderungen
```

ohne Beträge, nur mit Feldnamen, damit auch der Agent es lesen darf:

| Änderung | Beispiel |
|---|---|
| erster Monat mit diesen Stammdaten | „Erster Abrechnungsmonat mit diesen Stammdaten (2027-01).“ |
| neuer Stand | „Neuer Stand ab 2027-07: bruttolohn_monat.“ |
| Abweichung im Monat oder ihr Ende | „Nur in diesem Monat abweichend: bruttolohn_monat.“, im Folgemonat „Abweichung aus 2027-06 gilt nicht mehr“ |
| neuer ELStAM-Abruf | `elstam_abruf` in der Monatsdatei |
| sonstiger Bezug | `sonstiger_bezug` in der Monatsdatei |
| Jahresabschluss festgestellt | `jahresabschluss` in der Monatsdatei, mit dem Fälligkeitsmonat einer Tantieme |
| Tantieme fällig und nicht abgerechnet | im Fälligkeitsmonat ohne `sonstiger_bezug`, danach jeden Monat als „nicht abgerechnet“, bis sie gebucht ist |
| Dezember ohne Feststellung des Vorjahres | bei `fall.tantieme: ja`, weil eine kleine Gesellschaft bis Ende November feststellen muss |
| neues Kalenderjahr | im Januar und im ersten Monat: welcher PAP gilt, ob vorläufig |

Ändert ein neuer Stand gebuchte Monate, nennt die Anzeige die betroffenen Monate und die geänderten Felder, verglichen mit dem Protokoll der Buchung. In Monaten mit einer Änderung nennt sie außerdem die Lücken aus `luecken.md`, deren Bedingung jetzt zutrifft und ein geändertes Feld betrifft, im ersten Monat alle zutreffenden. Ein rückwirkend geändertes Gehalt bekommt den Hinweis auf die Lücke `rueckwirkende-verguetung`.

Ein neuer Stand wird auch dann angezeigt, wenn er an den Beträgen nichts ändert, etwa ein Kinderfreibetrag ohne Kirchensteuer und unter der Soli-Freigrenze. Er gehört ins Lohnkonto und in den DLS-Export. Als nachzurechnen gilt ein gebuchter Monat aber nur, wenn sich Lohn, Lohnsteuer, Soli oder Kirchensteuer ändern (Entscheidung der Patin vom 28.12.2026).

Darunter steht, was diesen Monat zu prüfen ist: die fälligen Unterlagen aus `unterlagen.md` (Takt monatlich, jährlich nur mit `faellig_monat`, nur für den Personenkreis und wenn `nur_wenn` zutrifft). Routinemonate zeigen „keine“ Änderung. Unterlagen, die zu einem Anlass oder einmal im Jahr kommen, bringt die Person, sobald sie da sind. An sie wird nicht monatlich erinnert.

#### Tantieme aus dem festgestellten Abschluss

Die Tantieme folgt einer Kette: Vertrag, Feststellung des Abschlusses, Fälligkeit, Zufluss im Fälligkeitsmonat (Regeln `tantieme_zufluss`, `tantieme_jahresablauf`). Unter `fall` stehen `tantieme: ja` und `tantieme_faelligkeit_monate` aus dem Vertrag. Bringt die Person den festgestellten Abschluss, kommt er in die Monatsdatei des Feststellungsmonats:

```yaml
monat: 2027-05
zahltag: 2027-05-28
jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 3000.00}   # tantieme: 0, wenn keine anfällt
```

Das Werkzeug rechnet daraus den Fälligkeitsmonat (Feststellung plus `tantieme_faelligkeit_monate`). Im Fälligkeitsmonat genügt `sonstiger_bezug: tantieme`, Bezeichnung und Betrag kommen aus dem Abschluss. Das gilt nur für eine Tantieme, die noch nicht gebucht ist. Jeder andere sonstige Bezug braucht `bezeichnung` und `betrag`. Fehlt der sonstige Bezug dort, ist das eine Änderung, ebenso in jedem späteren Monat, bis die Tantieme gebucht ist. Fehlt im Dezember die Feststellung des Vorjahres ganz, hält die Anzeige ebenfalls an.

Steht die Tantieme laut Vertrag zu, aber nicht als Rückstellung oder Verbindlichkeit im festgestellten Abschluss, bekommt `jahresabschluss` den Betrag laut Vertrag und `ausgewiesen: nein`. Dann fließt sie nicht bei Fälligkeit zu, sondern erst mit der Zahlung oder einem Verzicht (Regel `tantieme_zufluss`). Das Werkzeug verlangt im Fälligkeitsmonat nichts. Im Monat der Zahlung übernimmt `sonstiger_bezug: tantieme` den Betrag, und die Anzeige meldet eine Änderung mit dem Hinweis, vorher eine Beratung zur Körperschaftsteuer zu fragen.

Kann die Gesellschaft eine fällige Tantieme nicht zahlen, bleibt das Werkzeug beim Regelfall und nennt im Fälligkeitsmonat die Lücke `tantieme-zahlungsunfaehig`. Dann wird nicht gebucht, sondern an eine Beratung verwiesen (Entscheidung der Patin vom 29.12.2026).

Verzichtet die Person nach der Feststellung auf die Tantieme, ist das ein Zufluss im Monat des Verzichts (Regel `tantieme_zufluss`, Entscheidung der Patin vom 29.12.2026). In die Monatsdatei dieses Monats kommt `tantieme_verzicht: {jahr: 2026, am: 2027-07-10}`. Liegt der Verzicht vor dem vertraglichen Fälligkeitsmonat, verlangt die Anzeige den sonstigen Bezug schon dort, wie bei einer fälligen Tantieme, und `sonstiger_bezug: tantieme` übernimmt den Betrag. Ein Verzicht vor der Feststellung wird nur gemeldet und nicht abgerechnet: vor Ende des Geschäftsjahres vermutlich ohne Zufluss, danach mit Zufluss, aber ohne festen Betrag (Lücke `tantieme-verzicht`).

`lohnbelege.py` gibt dieselbe Anzeige aus. Hat ein noch nicht gebuchter Monat Änderungen, bucht es erst mit `--aenderungen-bestaetigt`, nachdem jeder Punkt mit der Person geklärt ist. Entwürfe ohne Zahltag entstehen auch ohne Bestätigung. Flache Monatsdateien ohne Stammdaten kennen keine Anzeige und buchen wie bisher.

`lohnbelege.py` und `regeln_fuer_fall.py` lesen die Stammdaten ebenso. `lohnbelege.py` prüft mit den Antworten unter `fall` die Weichen `beherrschend` und `modul_passt` und bricht ab, wenn eine nicht zutrifft.

## Belege und Lohnkonto für den Monat

```bash
uv run werkzeuge/lohnbelege.py <akte>/personen/1/angaben/2027-01.yaml <akte>/personen/1/belege/2027
```

Das Skript nimmt die Beträge aus dem Rechner, bucht den Monat ins Lohnkonto und schreibt, was sonst ein Lohnprogramm erzeugt:

| Datei | Wofür |
|---|---|
| `lohnjournal-JJJJ.csv` | das Lohnkonto (§ 41 EStG, § 4 LStDV): eine Zeile je Lohnart und Abrechnung mit Zahltag, Anmeldezeitraum, Abrechnungszähler, Erfassungszeit und Programmversion. Es wird nur angehängt |
| `stammdaten-JJJJ.csv` | Stammdaten von Arbeitgeber und beschäftigter Person, eine Zeile je Änderung mit Änderungszähler. Ebenfalls nur angehängt |
| `lohnkonto-JJJJ.md` | Lesefassung des Lohnkontos mit Stammdatenkopf, Sachbezug, allen Buchungen und den Jahressummen für die Lohnsteuerbescheinigung. Wird bei jedem Lauf neu erzeugt |
| `<zeitraum>_ausfuellhilfe.md` | jedes Feld der Lohnsteuer-Anmeldung mit Kennzahl und Wert, dazu Fälligkeit und Prüfpunkte vor dem Absenden |
| `JJJJ-MM_verdienstabrechnung.md` | Abrechnung in Textform für die beschäftigte Person |
| `JJJJ-MM_korrektur-N.md` | Korrekturabrechnung, nur bei `--korrektur` |
| `JJJJ-MM_angaben.yaml` | die Angaben, mit denen gerechnet wurde, mit Herkunft je Feld. Bei einer Korrektur `JJJJ-MM_korrektur-N_angaben.yaml`. Ein Protokoll, geändert wird in `angaben/` |

Jede dieser Dateien außer den CSV-Dateien endet mit einem Abschnitt **Herkunft**: Stand der Wissensbasis und des Moduls, die angewendeten Regeln mit Status und Fundstellen und die Quellen in ihrer Fassung mit Abrufdatum und Hash des Wortlauts ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md), Abschnitt 6). So lässt sich jede Zahl bis zur Vorschrift zurückverfolgen.

Meldet der Rechner unbekannte Felder, legt das Skript nichts an und nennt die Felder. Spielen sie für die Lohnsteuer keine Rolle, bestätigt man mit `--trotz-warnung`. Dann tragen Abrechnung, Ausfüllhilfe und die Bemerkung im Lohnjournal den Vermerk „mit Warnungen erstellt“ samt Liste der Felder.

Neben den Feldern für den Rechner liest es:

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `zahltag` | zum Buchen | Tag der Gehaltszahlung, JJJJ-MM-TT. Fehlt er oder steht `offen` da, entstehen nur Entwürfe. Liegt er in einem späteren Monat, siehe unten |
| `arbeitnehmer.vorname`, `nachname`, `geburtsdatum`, `strasse`, `plz`, `ort`, `steuer_id` | zum Buchen | Kopf des Lohnkontos (§ 4 Abs. 1 Nr. 1 LStDV) |
| `arbeitnehmer.personalnummer`, `eintritt`, `berufsbezeichnung` | nein | Standard `1`, leer, `Geschäftsführer` |
| `arbeitgeber.name`, `steuernummer` | zum Buchen | |
| `arbeitgeber.strasse`, `plz`, `ort`, `finanzamt`, `bufa_nr` | nein | für Abrechnung und DLS |
| `sachbezug.bezeichnung`, `abgabeort`, `entgelt` | bei Sachbezug | einzelne Angabe zum Sachbezug (§ 4 Abs. 2 Nr. 3 LStDV) |
| `elstam_abruf` | nein | Datum des letzten ELStAM-Abrufs |
| `anmeldezeitraum` | nein | `monat` (Standard), `quartal` oder `jahr` |
| `steuerfreier_sachbezug_monat` | nein | steuerfreier Sachbezug bis 50 € im Monat, verlangt `sachbezug.bezeichnung` |
| `notizen` | nein | freier Text, wird nicht ausgewertet |

Ein ausgedachtes Beispiel liegt in [beispiel-abrechnung.yaml](beispiel-abrechnung.yaml).

**Beginn mitten im Jahr.** Ist der erste Abrechnungsmonat nicht der Januar, nennt die Änderungsanzeige die Lücke `uebernahme-im-jahr`. Hat in diesem Jahr schon ein Steuerbüro oder Lohnprogramm den Lohn bei derselben Gesellschaft abgerechnet, übernimmt das Modul erst zum 1. Januar. Eine neue Gesellschaft mit dem ersten Lohn mitten im Jahr kann gleich beginnen.

**Zahltag im Folgemonat.** Wird der Lohn eines Monats erst im nächsten Monat gezahlt, etwa der Märzlohn am 2. April, meldet das Werkzeug die Steuer im Zeitraum der Zahlung an (§ 38 Abs. 3, § 41a Abs. 1 EStG). Das Steuerjahr bleibt der Lohnmonat (§ 38a Abs. 1 Satz 2 EStG). Dezemberlohn, der im Januar gezahlt wird, steht also im Lohnjournal und in der Lohnsteuerbescheinigung des alten Jahres und in der Anmeldung Januar, dort getrennt nach Jahren. Die Anmeldung des Lohnmonats ist trotzdem abzugeben, dann ohne diese Steuer. So hat es die Patin am 29.12.2026 entschieden. Das gilt nur für eine Monatsdatei mit genau einem Monat; Lohn für Dezember, der später als drei Wochen nach Jahresende gezahlt wird, bleibt gesperrt.

### Abgeschlossene Monate und Korrekturen

Ein zweiter Lauf für einen gebuchten Monat ändert nichts, wenn dieselben Beträge herauskommen. Weicht die neue Rechnung ab (zum Beispiel weil der PAP 2027 erscheint), bricht das Skript ab, statt zu überschreiben. Mit `--korrektur` hängt es die Differenz als neue Abrechnung an, mit Abrechnungszähler 2, 3 und so weiter:

```bash
uv run werkzeuge/lohnbelege.py <akte>/personen/1/angaben/2027-01.yaml <akte>/personen/1/belege/2027 --korrektur --zahltag 2027-02-26
```

Die Differenz kommt in die Anmeldung der nächsten Lohnzahlung, also des Monats nach dem zuletzt gebuchten Monat (Regel `korrektur_naechste_lohnzahlung`, R 41c.1 Abs. 4 LStR). Die Anmeldungen der korrigierten Monate bleiben stehen. `--anmeldung JJJJ-MM` legt den Zeitraum ausdrücklich fest. `--berichtigen` bucht die Korrektur in den korrigierten Monat selbst, als berichtigte Anmeldung (Kennzahl 10). Das ist nur für einen Fehler beim Übertragen nach ELSTER gedacht.

Fällt die Anmeldung der Korrektur in ein späteres Kalenderjahr als der korrigierte Monat, korrigiert das Werkzeug das ganze Vorjahr auf einmal (§ 41c Abs. 3 EStG, R 41c.1 Abs. 6 und 7 LStR). Es rechnet die Jahreslohnsteuer auf den Jahresarbeitslohn aller gebuchten Monate mit dem Jahrestarif und stellt sie der einbehaltenen Steuer gegenüber, ebenso Soli und Kirchensteuer. Das gilt nur für die Steuerarten, deren Monatswerte sich durch die Änderung verschoben haben. Ein Kind ändert etwa nur Soli und Kirchensteuer, die Lohnsteuer weicht dann vom Jahrestarif bloß durch dessen Rundung auf volle Euro ab und war richtig einbehalten (Entscheidung der Patin vom 28.12.2026).

- **Mehr Steuer:** Die Differenz wird bei der nächsten Lohnzahlung einbehalten. Im Lohnjournal des alten Jahres steht sie als Korrektur des Dezembers mit der Bemerkung „Jahreskorrektur nach dem Jahresarbeitslohn“, angemeldet im Zeitraum der Zahlung. Die Ausfüllhilfe weist die Steuer dann getrennt nach Jahren aus, der Beleg heißt `JJJJ_jahreskorrektur-N.md`.
- **Weniger Steuer:** Erstattet wird nichts. Das geht nach Jahresende nur im Lohnsteuer-Jahresausgleich (§ 42b EStG, Lücke `lohnsteuer-jahresausgleich`), sonst über die Einkommensteuerveranlagung der Person.
- **Bescheinigung übermittelt:** Liegt neben dem Lohnjournal des Jahres `lohnsteuerbescheinigung-JJJJ.yaml` mit `uebermittelt: JJJJ-MM-TT`, lehnt das Werkzeug ab und nennt bei zu wenig einbehaltener Steuer die Anzeige an das Finanzamt (§ 41c Abs. 4 EStG).
- **Merkmalswechsel im Jahr:** Steuerklasse und Kinderfreibeträge nimmt es aus dem letzten Monat des Jahres, wie im Lohnsteuer-Jahresausgleich (§ 42b Abs. 2 Satz 3 EStG, Regel `jahreslohnsteuer_letzter_monat`, ausgelegt). Wechseln Kirche, Versicherungsart, Zusatzbeitrag oder Pflegemerkmale, hält es an (Lücke `korrektur-nach-jahresende`).
- **Grenzen:** Hat sich der Arbeitslohn des Jahres geändert, ebenso. War er damals schon gezahlt und nur falsch eingetragen, bucht es mit `--lohn-im-jahr-gezahlt` die Lohndifferenz mit.

Jede Jahreskorrektur hinterlässt `JJJJ_jahreskorrektur-N_angaben.yaml` mit den Angaben aller Monate. Solange sie gelten, meldet die Änderungsanzeige die Monate des Jahres nicht mehr als nachzurechnen, auch wenn nichts gebucht wurde. Eine Korrektur für Dezember, die im Januar angemeldet wird, steht im Lohnjournal des alten Jahres, die Ausfüllhilfe liegt im Belegordner des neuen Jahres.

### Prüfsummen

Jede Zeile in Journal und Stammdaten trägt eine Prüfsumme über ihren Inhalt und die Prüfsumme der Zeile davor. Wird eine Zeile nachträglich geändert oder gelöscht, meldet das

```bash
uv run werkzeuge/lohnbelege.py --pruefen <akte>/personen/1/belege/2027
```

Das ersetzt keine Sicherung. Die Akte gehört nach jedem Lauf in ein Versionsarchiv (Git) und zusätzlich an einen zweiten Ort im Inland oder in der EU: `uv run werkzeuge/akte.py sichern <akte>` siegelt, bündelt, verschlüsselt und kopiert an die Ziele aus `akte.yaml` (Entscheidung 0005, Verfahrensdokumentation in der Akte).

### Export für die Lohnsteuer-Außenprüfung

```bash
uv run werkzeuge/lohn_dls.py <akte> 2027
```

schreibt den Datenbestand des Jahres im Format der Digitalen LohnSchnittstelle (§ 4 Abs. 2a LStDV) nach `<akte>/dls/2027/`: `index.xml`, DTD und sieben CSV-Dateien nach der Datensatzbeschreibung 2027.1 des BZSt ([werkzeuge/dls/](../../werkzeuge/dls/README.md)). In den Arbeitnehmerstammdaten steht je Abrechnungsmonat ein Satz, auch ohne Änderung, und je rückwirkende Korrektur ein weiterer mit dem Anmeldezeitraum der Korrektur und dem neuen Änderungszähler (FAQ Nr. 16, Beispiele zu Korrekturen der AN-Stammdaten 1.2 und 2). Eine Korrektur über den Jahreswechsel steht in beiden Jahresbeständen, dafür liest das Werkzeug die Nachbarordner `belege/JJJJ` jeder Person. Mehrere Personen stehen in einem Bestand. Den Export braucht erst ein Prüfer. Ihn einmal im Jahr zu erzeugen und mit abzulegen schadet nicht. Eine Testmöglichkeit der Finanzverwaltung gibt es nicht.

Übermittelt wird nichts. Mein ELSTER hat keine Testumgebung, und die maschinelle Übermittlung ginge nur über die geschlossene ERiC-Bibliothek. Deshalb überträgt die Person die Werte aus der Ausfüllhilfe selbst.

## Ausgabe

Lohnsteuer, Solidaritätszuschlag und Kirchensteuer je Monat, bei mehreren Monaten die Summe, und die Eingaben, mit denen der PAP gerechnet hat. Die Beträge gehören in diese Felder der Lohnsteuer-Anmeldung in Mein ELSTER:

| Kennzahl | Inhalt |
|---|---|
| 86 | Zahl der Arbeitnehmer mit Lohn im Anmeldezeitraum, gezählt über die Personen der Lohnakte |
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

Lohnjournal, Korrekturen, Prüfsummen und DLS-Export testet

```bash
uv run --with pytest --with pyyaml pytest werkzeuge/tests
```
