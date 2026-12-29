# 0014 Lohnakte je Arbeitgeber

- **Stand:** Angenommen und umgesetzt am 29.12.2026, alle acht Schritte; die Akte der Patin ist umgezogen
- **Anlass:** Das [Konzept Sozialversicherung](../konzepte/lohnabrechnung-sozialversicherung.md) ist angenommen (Entscheidungen 2 und 3 dort). Bevor ein Minijob oder weitere Beschäftigte abgerechnet werden können, muss die Akte mehr als eine Person tragen. Heute ist die Lohnakte eine Akte des Moduls `lohnsteuer-anmeldung` für genau eine Person.
- **Berührt:** [0003](0003-modul-und-fallakte.md) (Aufbau der Akte, offener Punkt „gemeinsame Profilvorlage mit dem zweiten Modul“), [0004](0004-rechtsgebiet-und-patenschaft.md) (gemeinsame Werkzeuge), [0005](0005-akte-sichern.md) (Siegel), [0009](0009-akte-und-betrieb.md) (jede Angabe an einem Ort), [0010](0010-angaben-mit-gueltigkeit.md) (Stände und Monate).

## Ausgangslage

Die Werkzeuge nehmen an mehreren Stellen eine einzige Person an:

| Stelle | Annahme |
|---|---|
| `akte.py neu <modul-id> <kurzname>` | eine Akte je Modul, angelegt unter `<aktenort>/<modul-id>/<kurzname>/` |
| `angaben/stammdaten.yaml` | ein Satz Stände mit genau einem `arbeitnehmer`, daneben `arbeitgeber`, `anmeldezeitraum` und `fall` |
| `lohnangaben.py` | findet die Belege als `angaben/../belege/JJJJ` |
| `lohnbelege.py` | schreibt Journal, Lohnkonto, Verdienstabrechnung **und** die Ausfüllhilfe der Lohnsteuer-Anmeldung in denselben Ordner `belege/JJJJ` |
| Ausfüllhilfe | Kennzahl 86 „Zahl der Arbeitnehmer“ steht fest auf 1, die Summen sind die der einen Person |
| `lohn_dls.py` | liest einen Ordner `belege/JJJJ` mit einem Journal |
| `akte_sichern.py` | siegelt `belege/` und `verfahrensdokumentation.md` |
| `szenarien.py` | baut je Szenario eine Akte mit `angaben/` und `belege/` |

Im `fall` der Stände mischen sich Angaben zur Gesellschaft (`rechtsform`, `weitere_beschaeftigte`, `lohnsteuer_vorjahr`) mit Angaben zur Person (`beteiligung_prozent`, `sperrminoritaet`, `tantieme`). `anmeldezeitraum` gilt für den Arbeitgeber, steht aber bei der Person. Mit einer zweiten Person stünden diese Werte doppelt und könnten sich widersprechen, entgegen 0009 Abschnitt 2.

## Entscheidungen

### 1. Eine Lohnakte je Arbeitgeber

Alle Module, die zur Lohnabrechnung einer Gesellschaft gehören (`lohnsteuer-anmeldung`, künftig `sozialabgaben` und `unfallversicherung`), arbeiten in **einer** Akte des Arbeitgebers. Eine Akte je Modul gibt es für die Lohnabrechnung nicht mehr.

```bash
uv run werkzeuge/akte.py neu lohn <kurzname>     # legt <aktenort>/lohn/<kurzname>/ an
```

`lohn` ist kein Modul, sondern der Name der gemeinsamen Vorlage (Abschnitt 5). `akte.yaml` nennt statt `modul:` die Liste `module:` mit den Modulen, die die Akte nutzt, je mit dem Stand beim ersten Gebrauch.

### 2. Aufbau: Arbeitgeber oben, je Person ein Ordner mit eigener Unterakte

```
<aktenort>/lohn/<kurzname>/
  akte.yaml                     Module, Status, nächste Frist, betrieb, sicherung
  verlauf.md
  verfahrensdokumentation.md
  angaben/
    arbeitgeber.yaml            Stände des Arbeitgebers
  belege/
    JJJJ/                       was alle Personen zusammen betrifft: Ausfüllhilfen der Lohnsteuer-Anmeldung,
                                später Beitragsnachweise und Lohnnachweis
    unterlagen/                 Unterlagen der Gesellschaft (Verträge, Bescheide, Mitgliedschaften)
  personen/
    <personalnummer>/
      angaben/
        stammdaten.yaml         Stände der Person
        JJJJ-MM.yaml            Monat der Person
      belege/
        JJJJ/                   Journal, Lohnkonto, Stammdaten-CSV, Verdienstabrechnung, Korrekturen
        unterlagen/             Unterlagen der Person (Vertrag, ELStAM, Mitgliedsbestätigung)
  dls/JJJJ/                     Export der Digitalen LohnSchnittstelle über alle Personen
  notizen/
```

Der Ordner einer Person ist aufgebaut wie die heutige Akte: `angaben/` und `belege/` nebeneinander. Damit laufen die Werkzeuge für eine Person (`lohnangaben.py`, `lohnbelege.py`, `lohnkonto.py`) mit ihrer Pfadlogik weiter, auch die Suche nach Nachbarjahren `belege/JJJJ`. Neu ist nur, dass sie die Stände des Arbeitgebers dazulesen und die Ausfüllhilfe nicht mehr selbst schreiben (Abschnitte 3 und 4).

Der Ordnername ist die **Personalnummer**, nie ein Name. So stehen in Pfaden, Ausgaben der Werkzeuge und Meldungen des Agenten keine Namen. Die Personalnummer wird einmal vergeben und nicht wiederverwendet, auch nach einem Austritt nicht.

### 3. Angaben: Arbeitgeber und Person getrennt

| Ebene | Datei | Felder |
|---|---|---|
| Arbeitgeber | `angaben/arbeitgeber.yaml` | `arbeitgeber.*` (Name, Anschrift, Steuernummer, Finanzamt), `anmeldezeitraum`, `fall.rechtsform`, `fall.lohnsteuer_vorjahr`, `fall.elster_zertifikat`, `fall.elstam_angemeldet`; später Betriebsnummer, Unternehmensnummer der BG, U1-Teilnahme je Jahr, Befreiung nach § 8 Abs. 3 BVV |
| Person | `personen/<nr>/angaben/stammdaten.yaml` | `arbeitnehmer.*`, Steuermerkmale, Vertrag, Versicherung, `fall.beteiligung_prozent`, `fall.sperrminoritaet`, `fall.tantieme`, `fall.sonderverguetungen`; später Art der Beschäftigung, Personengruppe, Einzugsstelle |
| Monat | `personen/<nr>/angaben/JJJJ-MM.yaml` | wie bisher (0010 Abschnitt 3) |

Beide Stände-Dateien haben das Format aus 0010 Abschnitt 2: Liste `staende` mit `ab` und `beleg`. Das Zusammenführen für einen Monat nimmt zuerst die Stände des Arbeitgebers, dann die der Person. Ein Feld darf nur auf einer Ebene stehen. Steht es auf beiden, bricht das Werkzeug mit einer Meldung ab, statt eine Ebene still gewinnen zu lassen. Die Herkunft je Feld im Protokoll nennt die Datei.

`fall.weitere_beschaeftigte` wird nicht mehr erfragt, sondern abgeleitet: Es ist `ja`, sobald in einem Monat mehr als eine Person einen gültigen Stand hat.

### 4. Die Anmeldung gehört dem Arbeitgeber

`lohnbelege.py` bucht wie bisher je Person und Monat ins Journal der Person. Die Ausfüllhilfe der Lohnsteuer-Anmeldung schreibt ein neuer Schritt auf Ebene des Arbeitgebers:

```bash
uv run werkzeuge/lohnanmeldung.py <akte> JJJJ-MM      # oder JJJJ-Q1, JJJJ
```

Er liest die Journale aller Personen, nimmt jede Buchung mit Anmeldezeitraum im angefragten Zeitraum (einschließlich Korrekturen aus anderen Monaten und Jahren, wie heute), summiert je Kennzahl und Steuerjahr und setzt Kennzahl 86 auf die Zahl der Personen mit Lohnsteuer nach ELStAM in diesem Zeitraum. Er schreibt nach `belege/JJJJ/<zeitraum>_ausfuellhilfe.md` mit Herkunft je Person (Personalnummer, Summe, Prüfsumme der Journalzeilen). Er hält an, wenn für eine Person mit gültigem Stand im Zeitraum ein Monat nicht gebucht ist.

Ob pauschal versteuerte Minijobs in Kennzahl 86 zählen, ist offen. Bis es geklärt ist, zählt der Schritt nur Personen, deren Lohnsteuer in der Anmeldung steht, und sagt das in der Ausfüllhilfe.

Später schreiben Schritte derselben Art Beitragsnachweis und Lohnnachweis aus denselben Journalen.

### 5. Gemeinsame Vorlage, betreut vom Kernteam

Die Vorlage der Lohnakte liegt unter `vorlagen/lohnakte/`, nicht in einem Modul. Sie enthält `akte.yaml`, `verlauf.md`, `verfahrensdokumentation.md`, `angaben/arbeitgeber.yaml` und eine Personenvorlage `personen/_vorlage/`. Die Module beschreiben in ihrer `SKILL.md`, welche Felder sie brauchen, und legen keine eigene Akte mehr an. Nach 0004 Abschnitt 3 betreut das Kernteam gemeinsame Vorlagen und Werkzeuge, Änderungen brauchen die Freigabe der betroffenen Patinnen.

Eine neue Person legt ein Werkzeug an, damit die Personalnummer eindeutig bleibt:

```bash
uv run werkzeuge/akte.py person <akte>               # nächste freie Personalnummer, Ordner aus der Vorlage
```

### 6. Siegel und Sicherung

`akte_sichern.py` siegelt künftig `belege/` und jedes `personen/*/belege/`, dazu wie bisher `verfahrensdokumentation.md`. Das Bündel umfasst wie bisher das ganze Git-Repository der Akte.

### 7. Nur ein Aufbau, alte Akten werden umgezogen

Die Werkzeuge kennen danach nur noch den neuen Aufbau. Eine Akte im alten Aufbau erkennen sie (`angaben/stammdaten.yaml` direkt unter der Akte) und verweisen auf den Umzug, statt zu rechnen. Zwei Aufbauten dauerhaft zu pflegen, verdoppelt jede künftige Änderung und jeden Test.

Tests, Szenarien (`szenarien.py`) und die Vorjahresprobe werden auf den neuen Aufbau umgestellt. Szenarien, die heute eine Person beschreiben, bekommen sie als Personalnummer 1. Der Katalog bleibt gültig.

### 8. Umzug einer bestehenden Akte

```bash
uv run werkzeuge/akte.py umziehen <alte-akte> [<ziel>]   # Standard: <aktenort>/lohn/<kurzname>/
```

1. **Kopieren statt verschieben.** Die alte Akte bleibt unverändert liegen, bis die Person den Umzug bestätigt hat. Ist die alte Akte ein Git-Repository, wird es in den neuen Ort übernommen und der Umzug als ein Commit gebucht, sodass die Geschichte erhalten bleibt.
2. **Aufteilen.** `angaben/stammdaten.yaml` wird je Stand in Arbeitgeber- und Personenfelder geteilt. Stände, die danach auf einer Ebene leer sind, entfallen dort. Monatsdateien wandern nach `personen/1/angaben/`, `belege/JJJJ/` nach `personen/1/belege/JJJJ/`, außer den Ausfüllhilfen, die nach `belege/JJJJ/` gehen. `belege/unterlagen/` wird nach Art geteilt; was das Werkzeug nicht zuordnen kann, bleibt bei der Gesellschaft und steht im Bericht.
3. **Beweisen, dass sich nichts ändert.** Für jeden gebuchten Monat vergleicht das Werkzeug die zusammengeführten Angaben alt und neu Feld für Feld und rechnet den Monat in einem Probelauf neu. Journale, Lohnkonten und Stammdaten-CSV müssen byteweise gleich sein, die Ausfüllhilfen in den Beträgen. Weicht etwas ab, bricht es ab und schreibt nichts.
4. **Siegeln.** Nach dem Umzug ein neues Siegel über den neuen Aufbau. Die alten Siegel bleiben im `siegel.log` und gelten für die Bündel, die vorher gesichert wurden. Der Umzug steht mit Commit und Prüfsummen im Verlauf und in der Verfahrensdokumentation.

## Umsetzung

| Schritt | Inhalt |
|---|---|
| 1 | Vorlage `vorlagen/lohnakte/`, `akte.py neu lohn` und `akte.py person`, `akte.yaml` mit `module:`; `akte.py liste` zeigt Lohnakten mit der Zahl der Personen |
| 2 | `lohnangaben.py`: Stände des Arbeitgebers lesen, Feld auf beiden Ebenen als Fehler, abgeleitetes `weitere_beschaeftigte`, alter Aufbau mit Verweis auf den Umzug |
| 3 | `lohnanmeldung.py` aus dem Teil von `lohnbelege.py`, der heute die Ausfüllhilfe schreibt; `lohnbelege.py` schreibt sie nicht mehr |
| 4 | `lohn_dls.py` über alle Personen, `akte_sichern.py` mit den neuen Ordnern |
| 5 | `akte.py umziehen` mit Beweis nach Abschnitt 8 und Tests: Akte mit Korrekturen über den Jahreswechsel, mit Tantieme, mit Ständen, die auf beide Ebenen fallen |
| 6 | Tests, `szenarien.py` und Vorjahresprobe auf den neuen Aufbau; Szenario-Katalog läuft weiter mit allen bestehenden Szenarien grün |
| 7 | `SKILL.md`, `rechner.md`, `fragen.md` (`weitere_beschaeftigte` abgeleitet), AGENTS.md (Akte anlegen) nachziehen; Lücke `weitere-beschaeftigte` bleibt, bis das Modul `sozialabgaben` steht |
| 8 | Umzug der eigenen Akte der Patin, nach ihrer Bestätigung |

Ein Szenario mit zwei Personen (Geschäftsführer und eine zweite Person mit Lohnsteuer nach ELStAM) prüft Kennzahl 86 und die Summen. Abrechnen kann das Modul die zweite Person erst, wenn Baustein 2 des Konzepts sie fachlich abdeckt. Bis dahin gilt für sie die Lücke `weitere-beschaeftigte`, und das Szenario erwartet die Warnung.

## Entschieden am 29.12.2026

Die Patin ist allen fünf Empfehlungen gefolgt.

1. **Aufbau mit Unterakte je Person** (Abschnitt 2) statt Jahresordnern mit Personen darin (`belege/JJJJ/<nr>/`). **Empfehlung:** Unterakte je Person. Die Werkzeuge für eine Person behalten ihre Pfadlogik, und die Personalakte lässt sich bei einem Austritt als Ganzes abschließen.
2. **Nur noch ein Aufbau** (Abschnitt 7) statt alte und neue Akten dauerhaft nebeneinander. **Empfehlung:** nur der neue, mit Umzugswerkzeug.
3. **Vorlage unter `vorlagen/lohnakte/`** beim Kernteam (Abschnitt 5) statt im Modul `lohnsteuer-anmeldung`. **Empfehlung:** gemeinsame Vorlage. Sonst hinge die Akte von `sozialabgaben` am Lohnsteuermodul.
4. **Personalnummer als Ordnername** (Abschnitt 2) statt eines Kurznamens. **Empfehlung:** Personalnummer, damit keine Namen in Pfaden und Ausgaben stehen.
5. **Ausfüllhilfe nur noch auf Ebene des Arbeitgebers** (Abschnitt 4), auch wenn nur eine Person abgerechnet wird. **Empfehlung:** ja. Ein Weg für alle Fälle, und Fall A ändert sich für die Person nur im Aufruf.

## Abweichungen bei der Umsetzung

Beim Bau haben sich fünf Punkte anders ergeben als oben beschrieben. Sie gelten so:

1. **Anteil je Person.** `lohnbelege.py` schreibt in den Ordner der Person zusätzlich `<zeitraum>_anteil.md`: die Kennzahlen dieser Person, ohne Kennzahl 86 und ohne Übertragungsschritte. Danach ruft es `lohnanmeldung.py` für den Zeitraum auf, sodass die Ausfüllhilfe des Arbeitgebers nach jeder Buchung aktuell ist.
2. **Unvollständig statt Abbruch.** Fehlt für eine Person mit gültigem Stand ein Monat, schreibt `lohnanmeldung.py` die Ausfüllhilfe trotzdem, überschrieben mit „Unvollständig“ und der fehlenden Personalnummer, und endet mit Exit 1. So sieht die Person den Zwischenstand, überträgt aber erst die vollständige Fassung. Kennzahl 86 zählt die Personen mit einer Buchung im Zeitraum.
3. **Unterlagen beim Umzug.** `belege/unterlagen/` geht beim Umzug vollständig an die Gesellschaft. Das Werkzeug kann Unterlagen nicht sicher nach Art trennen und sagt im Bericht, wie viele es sind und dass Unterlagen der Person von Hand nach `personen/1/belege/unterlagen/` gehören.
4. **Beweis beim Umzug ohne Neuberechnung.** Belege werden byteweise kopiert und per Prüfsumme verglichen, die zusammengeführten Angaben alt und neu Feld für Feld für jeden gebuchten Monat und jede Monatsdatei, auch einen noch nicht gebuchten Entwurf. Ein Probelauf, der jeden Monat neu rechnet, entfällt: Er würde nur prüfen, ob gleiche Eingaben gleiche Ergebnisse geben. Weicht etwas ab, löscht das Werkzeug den neuen Ordner wieder. Bestätigt die Person mit `--bestaetigt`, entfernt es die alte Akte; liegen alt und neu im selben Git-Repository, als ein Commit, damit `git log --follow` die Wege zeigt.
5. **Alter Aufbau, genau erkannt.** Abgelehnt wird eine Akte mit `akte.yaml` und `angaben/stammdaten.yaml`, aber ohne `personen/` und `arbeitgeber.yaml`. Ein bloßer Ordner `angaben/` ohne `akte.yaml`, wie ihn Testfälle und Rechenfälle nutzen, läuft weiter als einzelne Person ohne Arbeitgeberebene.

Bekannte Grenze: Sobald eine zweite Person Lohn bekommt, ist `fall.weitere_beschaeftigte` `ja`, und die Weiche `modul_passt` lehnt das Buchen ab. Das ist gewollt, bis Baustein 2 des Konzepts die zweite Person fachlich abdeckt.

## Nicht entschieden

- Ob pauschal versteuerte Minijobs in Kennzahl 86 zählen (Recherche, siehe Konzept Abschnitt 13).
- Datenschutz: Mit Beschäftigten enthält die Akte Daten Dritter, für die die Gesellschaft Verantwortliche ist. Was das für den Agenten heißt (welche Daten er sieht, Hinweis an die Beschäftigten), klärt eine Ergänzung zum [Konzept Datenschutz](../konzepte/datenschutz-agent-und-akte.md), bevor die erste zweite Person abgerechnet wird.
- Austritt und Abschluss einer Personalakte: wann sie gesperrt wird und wie lange sie aufbewahrt wird. Kommt mit dem Modul `sozialabgaben`.
