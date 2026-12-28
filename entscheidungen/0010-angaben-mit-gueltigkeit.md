# 0010 Angaben mit Gültigkeit: Stammdaten, Monat, abgeleitete Jahreswerte

- **Stand:** Angenommen am 28.12.2026 mit allen Empfehlungen zu den offenen Fragen, umgesetzt am selben Tag (Werkzeuge, Modul `lohnsteuer-anmeldung`, Aktenvorlage).
- **Anlass:** Beim Einbau der Tantieme in das Modul `lohnsteuer-anmeldung` zeigte sich, dass die Eingabe der Lohnwerkzeuge eine flache Datei je Monat ist. Stammdaten, Steuermerkmale, Gehalt und Ereignisse des Monats stehen darin nebeneinander. Wer etwas ändert, muss es in jeder folgenden Monatsdatei nachziehen, und seit wann ein Wert gilt, steht nirgends. Für die Tantieme fehlt außerdem, was im Jahr schon gezahlt wurde. Das muss heute von Hand eingetragen werden, obwohl es im Lohnkonto steht.
- **Berührt:** [0001](0001-modulformat-erster-entwurf.md) (Modulformat, Felder), [0003](0003-modul-und-fallakte.md) (Aufbau der Akte), [0006](0006-herkunft-und-nachpruefbarkeit.md) (Herkunft bis zum Beleg), [0009](0009-akte-und-betrieb.md) (jede Angabe an einem Ort).

## Ausgangslage

### Wer liest was

Alle Lohnwerkzeuge lesen dieselbe flache Datei (`<akte>/angaben/JJJJ-MM.yaml`, Format in `module/lohnsteuer-anmeldung/rechner.md`):

| Werkzeug | liest aus der Monatsdatei |
|---|---|
| `lohnsteuer.py` | `monat`/`monate`, `bruttolohn_monat`, `steuerklasse`, `kinderfreibetraege`, `kirchensteuer`, `bundesland`, `krankenversicherung`, `pkv_basisbeitrag_monat`, KV-Zuschüsse, `geburtsjahr`, Renten- und Arbeitslosenversicherung, `freibetrag_monat`, `hinzurechnung_monat`, Angaben zur gesetzlichen KV, `sonstiger_bezug` mit `jahresarbeitslohn` und `bisherige_sonstige_bezuege` |
| `lohnbelege.py` | alles für den Rechner, dazu `zahltag`, `anmeldezeitraum`, `arbeitgeber`, `arbeitnehmer` |
| `lohnkonto.py` | baut daraus eine Stammdatenzeile (`arbeitgeber`, `arbeitnehmer`, Steuermerkmale, `pkv_basisbeitrag_monat`, `elstam_abruf`, `sachbezug`) und die Lohnarten des Monats |
| `vorjahresprobe.py` | eigene Datei mit `monate` (zwölf Monate) und `aenderungen: {JJJJ-MM: {feld: wert}}`, rechnet jeden Monat über `lohnsteuer.py` |
| `regeln_fuer_fall.py` | die Antworten auf die Fragen des Moduls (`rechtsform`, `beteiligung_prozent`, `tantieme`, `lohnsteuer_vorjahr` …), aus einer beliebigen Datei |
| `lohn_dls.py` | nur die erzeugten `stammdaten-JJJJ.csv` und `lohnjournal-JJJJ.csv`, nicht die Angaben |
| `akte_sichern.py` | nur `akte.yaml` (Abschnitt `sicherung`), nicht die Angaben |

### Welche Angabe welcher Art ist

| Art | Felder | wie sich die Angabe ändert |
|---|---|---|
| Stammdaten der Beteiligten | `arbeitgeber.*`, `arbeitnehmer.*` | selten, zu einem Zeitpunkt (Umzug, Namensänderung, Finanzamtswechsel) |
| Steuermerkmale (ELStAM) | `steuerklasse`, `kinderfreibetraege`, `kirchensteuer`, `freibetrag_monat`, `hinzurechnung_monat`, `pkv_basisbeitrag_monat` | mit Gültig-ab-Datum aus dem ELStAM-Abruf, der Basisbeitrag meist zum Jahresbeginn |
| Vertrag und Versicherung | `bruttolohn_monat`, `steuerfreier_sachbezug_monat`, `sachbezug.*`, `krankenversicherung`, KV-Zuschüsse, `rentenversicherungspflichtig`, `arbeitslosenversichert`, `bundesland` | zu einem Zeitpunkt, etwa mit einer Gehaltsanpassung |
| Antworten zum Fall | `rechtsform`, `beteiligung_prozent`, `sperrminoritaet`, `weitere_beschaeftigte`, `tantieme`, `sonderverguetungen` | selten, zu einem Zeitpunkt |
| Jahreswerte | `anmeldezeitraum` (aus `lohnsteuer_vorjahr`), `jahresarbeitslohn`, `bisherige_sonstige_bezuege` | je Kalenderjahr; die beiden letzten lassen sich aus dem Lohnkonto ableiten |
| Ereignisse des Monats | `monat`, `zahltag`, `sonstiger_bezug`, `elstam_abruf`, einmalig abweichender Lohn | nur in diesem Monat |
| Modul, nicht Akte | welcher PAP gilt (`PAP_FOR_YEAR`), Grenzwerte, Lohnarten (`WAGE_TYPES_VALID_FROM`) | mit Gesetz und BMF-Schreiben |

Der größte Teil sind also Angaben, die ab einem Zeitpunkt gelten, bis sich wieder etwas ändert. Echte Jahreswerte gibt es kaum, und die meisten davon stehen schon im Lohnkonto.

### Doppelungen und Fehlerquellen

1. **Kopie je Monat.** Die Vorlage wird jeden Monat kopiert. Eine Änderung muss in jeder folgenden Datei nachgezogen werden. Vergisst man eine, rechnet der Monat still mit dem alten Wert.
2. **Zwei Vorlagen.** Das Modul bringt `akte-vorlage/angaben/vorlage.yaml` mit, die Akte trägt eine eigene Kopie. Die Kopie veraltet: In einer Akte stand noch das frühere Feld `anschrift`, das der Rechner inzwischen als unbekannt meldet.
3. **Anmeldezeitraum an zwei Orten.** `akte.yaml` führt `anmeldezeitraum: monatlich`, die Monatsdatei `anmeldezeitraum: monat`. Zwei Orte, zwei Schreibweisen, entgegen 0009 Abschnitt 2.
4. **Geburtsjahr doppelt.** `geburtsjahr` für den Rechner und `arbeitnehmer.geburtsdatum` für das Lohnkonto.
5. **Feldnamen weichen ab.** Die Frage heißt `kv_zuschuss_monat`, der Rechner liest `steuerpflichtiger_kv_zuschuss_monat`.
6. **Antworten zum Fall liegen nirgends.** Ob die Person beherrschend ist und das Modul passt, wird beim Fragen geklärt, aber nicht in der Akte festgehalten. `lohnbelege.py` setzt die Regeln `beherrschend` und `modul_passt` im Herkunftsvermerk fest ein, ohne sie zu prüfen.
7. **Gültig ab wird erraten.** `lohnbelege.py` vergleicht die Stammdaten mit der letzten Zeile in `stammdaten-JJJJ.csv` und schreibt bei einem Unterschied eine neue Zeile mit dem ersten gebuchten Monat als `ab_monat`. Ab wann der Wert wirklich gilt, weiß das Werkzeug nicht. Ein korrigierter Tippfehler erzeugt dort ebenfalls eine Änderung, und die Datei wird nur angehängt.
8. **Jahreswerte von Hand.** Für einen sonstigen Bezug nimmt der Rechner zwölfmal den Monatslohn an, wenn `jahresarbeitslohn` fehlt. Nach einer Gehaltsänderung im Jahr ist das falsch, und `bisherige_sonstige_bezuege` muss man aus dem Lohnkonto abschreiben.
9. **Ein Stand für mehrere Monate.** Mit `monate` (Quartals- oder Jahresanmeldung) rechnet `lohnsteuer.py` alle Monate mit denselben Angaben. Ändert sich innerhalb des Zeitraums etwas, stimmt ein Teil der Monate nicht.
10. **Zweiter Mechanismus in der Vorjahresprobe.** `vorjahresprobe.py` kennt mit `aenderungen` schon „gilt ab“, aber nur flach: Eine Änderung in `arbeitnehmer` ersetzt die ganze Gruppe.
11. **Feldliste ohne Ebene.** `KNOWN_FIELDS` in `lohnsteuer.py` sammelt die Felder aller Werkzeuge in einer Menge. Welches Feld wohin gehört, steht nur in Kommentaren.

## Entscheidungen

### 1. Zwei Eingabeebenen und eine abgeleitete

| Ebene | Datei in der Akte | Inhalt |
|---|---|---|
| Stammdaten mit Gültigkeit | `angaben/stammdaten.yaml` | alles, was ab einem Monat gilt, bis sich etwas ändert: Beteiligte, Steuermerkmale, Vertrag, Versicherung, Antworten zum Fall, Anmeldezeitraum |
| Monat | `angaben/JJJJ-MM.yaml` | nur, was diesen Abrechnungsmonat betrifft: Zahltag, sonstiger Bezug, ELStAM-Abruf, einmalige Abweichung |
| Jahr (abgeleitet) | keine Datei | Jahresarbeitslohn und bisherige sonstige Bezüge, berechnet aus Stammdaten und Lohnkonto |

Eine eigene Jahresdatei gibt es nicht. Der Anmeldezeitraum und die Lohnsteuer des Vorjahres sind Stände, die zum Januar beginnen. Alles andere, was zu einem Jahr gehört, ist entweder abgeleitet oder gehört ins Modul (PAP, Grenzwerte).

Eine Tantieme „für 2026“ ist kein Jahreswert, sondern ein Ereignis im Monat ihres Zuflusses. Das Wirtschaftsjahr steht nur in der Bezeichnung. Steuerlich zählt das Zuflussjahr, und für dieses braucht der PAP den Jahresarbeitslohn und die schon gezahlten sonstigen Bezüge. Genau die leitet die dritte Ebene ab.

### 2. Format der Stammdaten

`stammdaten.yaml` ist eine Liste von Ständen. Der erste Stand ist vollständig, jeder weitere nennt nur, was sich ändert, und woher die Änderung kommt.

```yaml
# angaben/stammdaten.yaml (ausgedachte Werte)
staende:
  - ab: 2027-01
    beleg: Geschäftsführervertrag vom 01.12.2026, ELStAM-Abruf vom 07.01.2027
    fall:
      rechtsform: ug
      beteiligung_prozent: 100
      weitere_beschaeftigte: nein
      tantieme: ja
    arbeitgeber:
      name: Beispiel UG (haftungsbeschränkt)
      strasse: Musterstraße 1
      plz: "01067"
      ort: Dresden
      steuernummer: 201/000/00000
      finanzamt: Dresden-Süd
    arbeitnehmer:
      personalnummer: "1"
      vorname: Alex
      nachname: Muster
      geburtsdatum: 1988-01-01
      strasse: Musterstraße 1
      plz: "01067"
      ort: Dresden
      steuer_id: "00000000000"
      lohnsteuer_vorjahr: 9000
    anmeldezeitraum: monat
    bruttolohn_monat: 5000.00
    steuerfreier_sachbezug_monat: 50.00
    sachbezug: {bezeichnung: Gutscheinkarte für den Einzelhandel, abgabeort: Dresden, entgelt: 0}
    steuerklasse: 1
    kinderfreibetraege: 0
    kirchensteuer: ev
    bundesland: sachsen
    krankenversicherung: privat
    pkv_basisbeitrag_monat: 520.00

  - ab: 2027-05
    beleg: ELStAM-Abruf vom 12.05.2027, Geburt eines Kindes
    kinderfreibetraege: 0.5

  - ab: 2027-07
    beleg: Gesellschafterbeschluss vom 20.06.2027
    bruttolohn_monat: 5500.00

  - ab: 2028-01
    beleg: Mitteilung des Finanzamts, Lohnsteuer 2027 unter der Monatsgrenze
    anmeldezeitraum: quartal
    pkv_basisbeitrag_monat: 540.00
```

Regeln für das Format:

- `ab` ist der erste Abrechnungsmonat, für den der Stand gilt (JJJJ-MM). Ein Tagesdatum aus einem Beleg, etwa aus dem ELStAM-Abruf, steht in `beleg`. Ab welchem Monat eine Änderung wirkt, entscheidet die Person mit dem Agenten nach den Regeln des Moduls.
- `beleg` ist Pflicht ab dem zweiten Stand. So bleibt nachvollziehbar, warum sich ein Wert geändert hat, wie es das Lohnkonto ohnehin verlangt (§ 41 EStG, § 4 LStDV).
- `geburtsjahr` entfällt, der Rechner nimmt es aus `arbeitnehmer.geburtsdatum`.
- Antworten auf Fragen des Moduls, die der Rechner nicht liest, stehen unter `fall`. Felder, die der Rechner liest, stehen auf oberster Ebene, auch wenn sie Antworten auf Fragen sind (`bruttolohn_monat`, `steuerklasse`).
- Ein Feld endet nicht von selbst. Wer etwas beenden will (Sachbezug fällt weg), setzt es im neuen Stand auf 0 oder `null`.

### 3. Format des Monats

```yaml
# angaben/2027-12.yaml (ausgedachte Werte)
monat: 2027-12
zahltag: 2027-12-29
elstam_abruf: 2027-12-03
sonstiger_bezug:
  bezeichnung: Tantieme 2026
  betrag: 3000.00
abweichend:                 # gilt nur in diesem Monat, etwa ein anteiliger Lohn
  bruttolohn_monat: 2500.00
notizen: Tantieme fällig einen Monat nach Feststellung des Abschlusses 2026.
```

Erlaubt sind nur `monat`, `zahltag`, `elstam_abruf`, `sonstiger_bezug`, `abweichend` und `notizen`. Neben Stammdaten hat jede Monatsdatei genau einen `monat`. Wer quartalsweise oder jährlich anmeldet, legt trotzdem eine Datei je Monat an.

Der ELStAM-Abruf ist ein Ereignis, er steht in der Monatsdatei des Abrufs und gilt weiter, bis eine spätere Monatsdatei einen neuen nennt. Im Lohnkonto bleibt er in den Stammdatenzeilen, weil die Digitale LohnSchnittstelle das Datum des letzten Abrufs bei den Arbeitnehmerstammdaten führt (`ELSTAM_Abruf_Dat`). Ein neuer Abruf ergibt dort also eine neue Stammdatenzeile ab seinem Monat. Steht ein Stammdatenfeld direkt in der Monatsdatei, meldet das Werkzeug: „gehört in stammdaten.yaml oder unter abweichend“. So wandert keine dauerhafte Änderung still in einen einzelnen Monat. Eine Monatsdatei ohne Ereignisse braucht nur `monat` und `zahltag`.

### 4. Zusammenführen

Ein Werkzeug `werkzeuge/lohnangaben.py` bildet für einen Monat den gültigen Stand und liefert genau die flache Struktur, die die Werkzeuge heute lesen. Der Rechner selbst bleibt unverändert.

1. Alle Stände mit `ab` bis einschließlich zum Monat, aufsteigend sortiert.
2. Sie werden der Reihe nach übereinandergelegt. Gruppen (`arbeitgeber`, `arbeitnehmer`, `sachbezug`, `fall`) werden feldweise zusammengeführt, nicht ganz ersetzt. Listen werden ersetzt.
3. Darüber kommt `abweichend` aus der Monatsdatei, dann die übrigen Felder des Monats.
4. Für einen sonstigen Bezug ergänzt das Werkzeug die Jahreswerte (Abschnitt 5), sofern die Monatsdatei sie nicht selbst nennt.
5. Zu jedem Feld merkt es sich die Herkunft: welcher Stand oder welche Monatsdatei, mit `beleg`.

Aufrufe:

```bash
uv run werkzeuge/lohnangaben.py <akte>/angaben 2027-12            # flacher Stand, Herkunft je Feld
uv run werkzeuge/lohnangaben.py <akte>/angaben 2027-12 --flach    # nur die flache Datei, wie heute
uv run werkzeuge/lohnbelege.py <akte>/angaben/2027-12.yaml <akte>/belege/2027
```

Liegt neben der Monatsdatei eine `stammdaten.yaml`, führt `lohnbelege.py` selbst zusammen. Es legt den zusammengeführten Stand mit Herkunft je Feld als `JJJJ-MM_angaben.yaml` neben die Belege. Damit reicht die Herkunft nach 0006 Abschnitt 6 bis zu den Eingaben: Man sieht später, mit welchen Angaben ein Monat gebucht wurde und woher jede stammte.

Prüfungen beim Zusammenführen:

- `ab` hat das Format JJJJ-MM, der erste Stand enthält alle Pflichtfelder des Rechners. Mehrere Stände dürfen dasselbe `ab` haben: Der spätere in der Liste korrigiert den früheren, und er braucht wie jeder weitere Stand einen `beleg`. So lässt sich eine Korrektur ab dem ersten Monat eintragen, ohne den schon gebuchten Stand umzuschreiben (Nachtrag 28.12.2026).
- Ein Stand ohne `beleg` (außer dem ersten) ist ein Fehler.
- Jeder schon gebuchte Vormonat des Jahres wird mit den heutigen Ständen neu gerechnet. Weichen Lohn, Lohnsteuer, Solidaritätszuschlag oder Kirchensteuer vom Lohnjournal ab, nennt das Werkzeug die Monate und verweist auf `lohnbelege.py --korrektur`. Eine rückwirkende ELStAM-Änderung wird so nicht übersehen, auch ein spät gemeldetes Kind, das nur Soli und Kirchensteuer ändert, und ein Stand, der nur künftige Monate betrifft, löst keinen Alarm aus.
- Stehen unter `fall` Antworten, prüft `lohnbelege.py` die Weichen `beherrschend` und `modul_passt`. Trifft eine nicht zu, bucht es nicht. Ist eine offen, gibt es eine Warnung, die wie jede Warnung das Buchen anhält, bis sie behoben oder mit `--trotz-warnung` bestätigt ist.
- `stammdaten-JJJJ.csv` bekommt als `ab_monat` das `ab` des Standes statt des ersten gebuchten Monats. Eine neue Zeile entsteht nur noch, wenn ein neuer Stand beginnt, nicht schon, wenn ein Tippfehler korrigiert wurde.

### 5. Abgeleitete Jahreswerte

Für einen sonstigen Bezug im Monat M des Jahres J (R 39b.6 Abs. 2 LStR):

- `bisherige_sonstige_bezuege` = Summe der Lohnart 1200 im Lohnjournal J vor M.
- `jahresarbeitslohn` = laufender Arbeitslohn der Monate vor M laut Lohnjournal J, dazu der laufende Arbeitslohn von M und der übrigen Monate bis Dezember nach den Ständen, die für diese Monate schon bekannt sind, dazu `bisherige_sonstige_bezuege`.

Fehlt im Lohnjournal ein Monat vor M, rechnet das Werkzeug ihn aus den Ständen und schreibt einen Hinweis dazu. Wer einen anderen Wert braucht, etwa bei Beginn der Beschäftigung im Lauf des Jahres, trägt `jahresarbeitslohn` wie heute selbst unter `sonstiger_bezug` ein. Der eingetragene Wert geht immer vor.

Damit entfällt die Annahme „zwölfmal Monatslohn“ und mit ihr Fehlerquelle 8.

### 6. Was in die Akte gehört und was ins Modul

| Ort | Was |
|---|---|
| Akte | `stammdaten.yaml` mit allen Ständen und Belegen, die Monatsdateien, der zusammengeführte Stand je gebuchtem Monat |
| Modul | das Format (`rechner.md`), die Vorlagen (`akte-vorlage/angaben/stammdaten.yaml` und `monat.yaml`), die Ebene je Feld, Regeln dazu, ab wann eine Änderung wirkt |
| Werkzeuge | das Zusammenführen und Ableiten, die Jahresbindung der Rechenvorschriften (`PAP_FOR_YEAR`, Lohnarten) |

Die Ebene eines Feldes legt das Modul fest. Dazu bekommt jeder Block `schwarm:frage` ein Feld `ebene` mit `stamm` oder `monat`. Fragen, die nur der Rechner kennt (`sonstiger_bezug`, `zahltag`), stehen in einer Tabelle in `rechner.md`. So kann ein späteres Modul dasselbe Zusammenführen nutzen, ohne die Feldliste im Werkzeug zu ändern. Die Vorlage liegt nur im Modul. Die Akte kopiert sie nicht, `akte.py neu` legt `stammdaten.yaml` aus ihr an.

Zu 0009: `anmeldezeitraum` steht künftig nur in `stammdaten.yaml`. `akte.yaml` behält, was das Verfahren beschreibt (Status, nächste Frist, Betrieb, Sicherung).

Zu 0003, offener Punkt „gemeinsames Profil“: `arbeitgeber` und `arbeitnehmer` sind Kandidaten für ein Profil, das mehrere Akten teilen. Das entscheiden wir mit dem zweiten Modul, das sie braucht. Bis dahin stehen sie in den Stammdaten der Lohnakte.

Zu 0001, offener Punkt „Gültigkeitszeiträume einzelner Regeln“: Diese Entscheidung regelt die Gültigkeit von Angaben, nicht von Regeln. Regeln mit Stichtag bleiben offen.

### 7. Abwärtskompatibel

- Eine flache Monatsdatei ohne `stammdaten.yaml` daneben funktioniert wie bisher, mit allen Werkzeugen. Rechenfälle, Testfälle und `beispiel-abrechnung.yaml` im Modul bleiben flach. Sie sind das Austauschformat und das, was `--flach` ausgibt.
- `vorjahresprobe.py` behält `monate` und `aenderungen`. Intern nutzt es dasselbe Zusammenführen, damit Gruppen feldweise zusammengeführt werden (Fehlerquelle 10).
- `monate` mit mehreren Monaten geht in flachen Dateien weiter. Mit Stammdaten gibt es eine Datei je Monat, und jeder Monat bekommt seinen eigenen Stand (Fehlerquelle 9).
- `geburtsjahr` wird weiter gelesen, wenn es da ist. Steht es neben `arbeitnehmer.geburtsdatum` und passt nicht dazu, gibt es eine Warnung.

### 8. Migration einer bestehenden Akte

Gilt für jede Akte im alten Format, als Erstes für die Akte, an der das Modul entstanden ist.

1. `stammdaten.yaml` aus der jüngsten Monatsdatei erzeugen: ein Stand mit `ab` gleich dem ersten Abrechnungsmonat dieser Akte, Kommentare zur Herkunft der Werte wandern nach `beleg`. Antworten zum Fall aus dem Verlauf unter `fall` eintragen.
2. Die Monatsdatei auf `monat`, `zahltag` und gegebenenfalls `elstam_abruf` kürzen.
3. Gegenprobe: `lohnangaben.py --flach` muss dieselben Werte liefern wie die alte Datei, `lohnsteuer.py` dasselbe Ergebnis. Erst dann die alte Datei ersetzen.
4. `anmeldezeitraum` aus `akte.yaml` entfernen, die eigene Kopie der Vorlage löschen.
5. Abgeschlossene Eingaben im alten Format (Abgleich mit dem Vorjahr, Vorjahresprobe) bleiben unverändert. Sie sind Geschichte und werden nicht umgeschrieben.
6. Ein Eintrag im Verlauf der Akte, ein Commit in der Akte.

Am besten migriert man, bevor der erste Monat ins Lohnjournal gebucht wird. Dann beginnen `stammdaten-JJJJ.csv` und die abgelegten Angaben gleich im neuen Format.

## Umsetzung

- `werkzeuge/lohnangaben.py`: Zusammenführen, Herkunft je Feld, Prüfungen, abgeleitete Jahreswerte, Prüfung gebuchter Monate. Tests in `werkzeuge/tests/test_lohnangaben.py`.
- `lohnbelege.py`: führt zusammen, legt `JJJJ-MM_angaben.yaml` ab, nimmt `ab_monat` aus dem Stand, prüft die Weichen aus `fall`.
- `lohnsteuer.py`: führt beim Aufruf mit einer Monatsdatei zusammen, nimmt das Geburtsjahr aus dem Geburtsdatum und warnt bei Widerspruch. `fall` ist ein bekanntes Feld.
- `regeln_fuer_fall.py` nimmt den Ordner `angaben/` und liest den jüngsten Stand. `vorjahresprobe.py` führt `aenderungen` Feld für Feld zusammen.
- `pruefen.py`: `ebene` an Fragen, ohne Angabe ein Hinweis, ein unbekannter Wert ein Fehler.
- Änderungsanzeige (Nachtrag 28.12.2026): `lohnangaben.py --aenderungen` nennt ohne Beträge, was sich gegenüber dem Vormonat ändert, und die fälligen Unterlagen ([0011](0011-unterlagen.md)). `lohnbelege.py` bucht einen geänderten Monat erst mit `--aenderungen-bestaetigt`. Grund: Routinemonate sind sicher, Fehler und Fehldeutungen entstehen an Änderungen.
- Modul: alle Fragen mit `ebene: stamm`, `kv_zuschuss_monat` heißt jetzt `steuerpflichtiger_kv_zuschuss_monat` wie im Rechner, `rechner.md` mit Abschnitt „Angaben in der Akte“, `SKILL.md` und Verfahrensdokumentation nachgezogen. Die Aktenvorlage bringt `angaben/stammdaten.yaml` mit leeren Feldern statt `vorlage.yaml` mit Musterwerten. Ein nicht ausgefüllter erster Stand wird abgelehnt.

## Entschieden am 28.12.2026

1. **Keine Jahresdatei.** Anmeldezeitraum und Vorjahres-Lohnsteuer sind Stände ab Januar, Jahresarbeitslohn und bisherige sonstige Bezüge werden abgeleitet.
2. **Eine `stammdaten.yaml`** mit der Liste der Stände, kein Ordner mit einer Datei je Stand.
3. **`ab` ist ein Monat**, das Tagesdatum steht im `beleg`.
4. **Antworten zum Fall unter `fall`**, damit die Weichen beim Buchen geprüft werden.
5. **ELStAM-Abruf in der Monatsdatei.** Im Lohnkonto bleibt er bei den Stammdaten, wie es der DLS-Standard verlangt (Abschnitt 3).
6. **Zusammengeführte Angaben werden abgelegt**, als `JJJJ-MM_angaben.yaml` neben den Belegen.
7. **Migration vor der ersten Buchung** im neuen Format, also vor dem ersten Zahltag 2027.

## Offen

- Ein gemeinsames Profil für Arbeitgeber und Arbeitnehmer über mehrere Akten (0003). Erst mit dem zweiten Modul, das es braucht.
- Arbeitslohn aus einem früheren Dienstverhältnis im selben Jahr leitet das Werkzeug nicht ab. Dann `jahresarbeitslohn` selbst eintragen.
