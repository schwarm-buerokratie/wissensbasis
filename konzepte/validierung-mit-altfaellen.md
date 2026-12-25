# Konzept: Validierung mit Altfällen und Vorjahresprobe

- **Stand:** 25.12.2026
- **Anlass:** Viele Vorgänge, für die ein Modul entsteht, hat bisher ein Steuerbüro oder ein Programm erledigt. Deren Ergebnisse liegen bei den Leuten vor: Verdienstabrechnungen, Anmeldungen, Bescheide. Sie sind eine Prüfquelle, die weder ausgedachte Testfälle noch amtliche Testschnittstellen ersetzen können. Dazu kam die Frage, was bei so einer Prüfung Eingabe und Ausgabe ist, und dass auch Nutzende eines neuen Moduls vor dem ersten echten Lauf ihr Vorjahr nachrechnen wollen.
- **Bezug:** [Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md) (Akte und Modul), [Entscheidung 0005](../entscheidungen/0005-akte-sichern.md) (Anlauftest), [Entscheidung 0006](../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md) (Herkunft und Nachprüfbarkeit, Blöcke `schwarm:luecke`), [Werkzeuge und Ansichten](werkzeuge-und-ansichten.md), Skill [`modul-bauen`](../skills/modul-bauen/SKILL.md) Schritt 5.4 „Praxisabgleich“.
- **Status der Inhalte:** Entwurf. Format der Abdeckung, Zustimmung und Mindestzahl entschieden in [Entscheidung 0007](../entscheidungen/0007-abdeckung-aus-echten-faellen.md). Für das Lohnmodul umgesetzt als `werkzeuge/vorjahresprobe.py` (Vorlage für ADDISON Lohn), am 25.12.2026 an einem echten Jahr 2026 erprobt. Erster Abdeckungseintrag in `module/lohnsteuer-anmeldung/abdeckung.md`, bekannte Lücken in `module/lohnsteuer-anmeldung/luecken.md`.

## Kurz gesagt

Ein Modul wird aus drei Richtungen geprüft: fachlich gegen Gesetz und Regeln, amtlich gegen Testschnittstellen der Behörde und historisch gegen echte Ergebnisse von früher. Die historische Prüfung läuft in der Fallakte und heißt für Nutzende **Vorjahresprobe**: Bevor sie dem Modul den ersten echten Vorgang anvertrauen, rechnen sie das letzte Jahr nach und vergleichen mit dem, was das Steuerbüro oder das Programm damals ergeben hat. Ins Modul fließen keine Beträge zurück, sondern was die Probe gelehrt hat: welche Fälle bestätigt sind, welche Lücken es gibt, welche Fragen fehlen.

## Drei Prüfquellen

| Quelle | Im Modul | Was sie prüft | Was sie nicht prüft |
|---|---|---|---|
| **Fachlich:** Gesetz, Verwaltungsanweisung, Regeln | `regeln.md`, `testfaelle/` | ob ein Fall richtig eingeordnet wird | ob die Regeln zu echten Fällen passen |
| **Amtlich:** Testschnittstelle der Behörde, etwa der BMF-Steuerrechner | `rechenfaelle/`, alle `ausgedacht: true` | ob der Rechner die amtliche Vorschrift richtig umsetzt | nur Fälle, an die beim Ausdenken jemand gedacht hat |
| **Historisch:** Ergebnisse von Steuerbüro, Lohnprogramm oder Bescheid | Abdeckung und Lücken, Ergebnis ohne Zahlen | ob das Modul in echten Fällen zum selben Ergebnis kommt | ob das frühere Ergebnis richtig war |

Die historische Quelle bringt echte Kombinationen von Merkmalen und ein Ergebnis, das ein Dritter unabhängig erzeugt hat. Dafür kann sie selbst falsch sein. Eine Abweichung heißt deshalb zuerst „klären“, nicht „Modul falsch“. Entscheiden kann ein Rechner, der die amtliche Vorschrift umsetzt und an ausgedachten Fällen gegen die amtliche Schnittstelle geprüft ist. Echte Daten gehen nicht an Testschnittstellen der Behörde (beim BMF-Steuerrechner ausdrücklich nur für Testfälle erlaubt). Bleibt ein Zweifel am Rechner, wird eine Abwandlung mit erfundenen Werten in der Nähe des echten Falls an die Schnittstelle geschickt.

## Zwei Arten zu prüfen

### Nachrechnen: Eingaben aus den Ergebnissen

- **Eingabe:** alte Ergebnisse, etwa Verdienstabrechnungen. Daraus werden die Merkmale ausgelesen, die der Rechner braucht (beim Lohn Brutto, Steuerklasse, Kirchensteuer, Bundesland, Krankenversicherung). Das Auslesen darf ein Sprachmodell machen, es gehört zur Ebene Erfassen. Die Person bestätigt die Werte.
- **Ausgabe:** Beträge des Moduls neben den alten, je Zeitraum und Kennzahl, mit Differenz. Beim Lohn: Lohnsteuer, Soli und Kirchensteuer gegen die Abrechnung, Kennzahlen der Ausfüllhilfe gegen die eingereichte Anmeldung, Jahressummen gegen die Lohnsteuerbescheinigung.
- **Findet:** Rechenfehler, falsch umgesetzte Vorschriften, Rundung, Monate mit Besonderheiten.
- **Findet nicht:** alles, was vor dem Rechnen schiefgeht. Weil die Eingaben aus dem Ergebnis stammen, gilt eine falsche Eingabe immer als richtig. Erfassungsfehler, falsch verstandene Fragen, fehlende Angaben und falsch eingeordnete Fälle bleiben unsichtbar.

### Durchspielen: vom Einrichten bis zum Ergebnis

- **Eingabe:** die Unterlagen, die es damals gab (beim Lohn Gesellschaftsvertrag, ELStAM, Mitteilung der Krankenversicherung), aber nicht die Ergebnisse. Der Agent richtet damit die Akte ein, legt Profile an und rechnet.
- **Ausgabe:** derselbe Vergleich, dazu: Wurde der Fall richtig eingeordnet? Kamen die richtigen Fragen? Fehlte eine Angabe?
- **Findet:** genau den Teil, den das Sprachmodell beim Erfassen übernimmt. Dort steckt die meiste Unsicherheit.
- **Kostet:** Zeit und echte Unterlagen, und es läuft nicht jedes Mal gleich. Wer die alten Ergebnisse schon kennt, spielt nicht mehr unvoreingenommen durch.

### Abwandlungen

Fehler, die in keiner Historie vorkommen, entstehen als Abwandlung: einen nachgerechneten Fall nehmen und genau ein Merkmal ändern, etwa die Steuerklasse ab Juli oder eine Korrektur im Folgemonat. Das Ergebnis ist ein neuer ausgedachter Rechen- oder Testfall, dessen Erwartung von der amtlichen Schnittstelle kommt. So wird aus einem echten Fall ein teilbarer, ohne seine Zahlen preiszugeben.

## Die Vorjahresprobe

Die Vorjahresprobe ist der feste Einstieg in ein Modul für alle, die den Vorgang bisher anders erledigt haben. Sie entspricht dem Anlauftest der Sicherung aus Entscheidung 0005: einmal am Anfang gründlich, danach nicht mehr als Dauerzustand.

### Ablauf

1. **Einrichten wie im echten Betrieb.** Die Person legt Akte und Profile aus ihren heutigen Unterlagen an. Das passiert beim Einstieg sowieso und ohne Blick auf alte Ergebnisse. Damit ist das Durchspielen fast kostenlos dabei.
2. **Änderungen im Vorjahr erfragen.** Die Profile zeigen den heutigen Stand. Der Agent fragt, was sich im Vorjahr geändert hat (beim Lohn Steuerklasse, Krankenversicherung, Gehalt, Kirchenzugehörigkeit), und trägt es mit Datum ein. Kann das Modul so eine Änderung nicht abbilden, ist das schon das erste Ergebnis der Probe.
3. **Alte Ergebnisse ablegen.** Abrechnungen, Anmeldungen, Bescheide des Vorjahres kommen in die Akte, unter `vorjahresprobe/JJJJ/`. Sie gehören nicht zu den eigenen Belegen des Moduls.
4. **Nachrechnen.** Ein Werkzeug rechnet jeden Zeitraum mit den Profilen und mit den Regeln und Rechenvorschriften des Vorjahres.
5. **Vergleich als Ansicht.** Das Werkzeug baut eine Tabelle mit Zeitraum, Kennzahl, alt, neu und Differenz in `ansichten/` und schreibt das Ergebnis nach `vorjahresprobe/JJJJ/ergebnis.yaml`. Der Agent bekommt nur den Status, etwa: „12 Monate geprüft, 11 gleich, Juli weicht bei der Kirchensteuer ab.“
6. **Abweichungen klären.** Je Abweichung eine Ursache aus der Tabelle unten, mit der Person zusammen. Was sich nicht klären lässt, bleibt als offen stehen und wird nicht weggerechnet.
7. **Entscheiden.** Stimmt alles oder ist jede Abweichung erklärt, kann der erste echte Vorgang mit dem Modul laufen. Bleibt etwas offen, empfiehlt der Agent, den nächsten Vorgang noch parallel zum bisherigen Weg zu machen.

### Ursachen einer Abweichung

| Ursache | Erkennbar an | Was folgt |
|---|---|---|
| Fehler im Modul | Eine Abwandlung mit erfundenen Werten rechnet an der amtlichen Schnittstelle wie das alte Ergebnis, der Rechner nicht | Issue, Abwandlung als neuer Rechenfall, Fehler beheben |
| Lücke: Fall, den das Modul nicht kennt | Merkmal, das in keiner Regel und keinem Rechenfall vorkommt | Block `schwarm:luecke` (Entscheidung 0006), Stolperstein; das Modul meldet den Fall künftig selbst |
| Erfassungsfehler oder fehlende Frage | Eingabe aus dem Durchspielen weicht von der Eingabe hinter dem alten Ergebnis ab | Frage oder `erklaerung` in `fragen.md` verbessern |
| Änderung im Jahr nicht erfasst | Abweichung beginnt mitten im Jahr und bleibt dann gleich | Schritt 2 nachholen; kann das Modul es nicht abbilden, ist es eine Lücke |
| Fehler im alten Ergebnis | Rechner und Abwandlung an der amtlichen Schnittstelle stimmen überein, das alte Ergebnis nicht | Hinweis an die Person, Klärung mit dem Steuerbüro. Das Modul berichtigt keine alten Anmeldungen. |
| Rundung, Darstellung | Differenz im Centbereich, gleiche Summe im Jahr | dokumentieren, wenn es die Regel des Moduls betrifft |

Damit eine Lücke auffällt, statt still falsch gerechnet zu werden, braucht jedes Modul seine bekannten Lücken als `schwarm:luecke` mit Bedingung `wann`. Die Probe prüft zuerst, ob ein Zeitraum unter eine bekannte Lücke fällt, und meldet ihn dann als „nicht abgedeckt“ statt als Abweichung.

### Wer was macht

| Schritt | Regelbasiert (Werkzeug) | Sprachmodell | Person |
|---|---|---|---|
| Unterlagen einsammeln | Dateien ablegen, Textschicht erkennen | | lädt hoch oder nennt den Ort |
| Alte Werte lesen | strukturierte Quelle, sonst Layout-Vorlage | nur für Dokumente ohne Vorlage: Felder ins feste Schema übertragen, mit Seitenangabe | |
| Plausibilität | Rechenproben zwischen den Dokumenten (Abzüge, Netto, Anmeldung gegen Abrechnung, Monate gegen Jahressumme) | | |
| Bestätigen | Ansicht mit gelesenen Werten | | prüft gegen die Originale, setzt `bestaetigt` |
| Einrichten (Durchspielen) | Regeln auswerten, Angaben gegen `fragen.md` prüfen | Unterlagen lesen, Fragen stellen, Angaben schreiben | beantwortet Fragen, nennt Änderungen im Jahr |
| Nachrechnen, Vergleichen | Rechner, Differenzen, `ergebnis.yaml`, Ansicht | | |
| Vorsortieren | Erfassung (Merkmale weichen ab), Rundung (Centbereich), Änderung im Jahr (gleichbleibender Sprung), sonst offen | | |
| Klären | | Hypothesen, Rückfragen, Erklärung | entscheidet die Ursache |
| Rückfluss | Abdeckungsvorschlag ohne Beträge | Stolperstein oder Lücke verallgemeinert formulieren | stimmt zu, reicht selbst ein |

**Lesen in dieser Reihenfolge:**

1. **Strukturierte Quelle.** Export im Format der Digitalen LohnSchnittstelle oder CSV vom Steuerbüro, Übertragungsprotokolle und Belegabruf in Mein ELSTER. Liest Code, ganz ohne Sprachmodell.
2. **Layout-Vorlage.** Abrechnungen eines Lohnprogramms sehen jeden Monat gleich aus. Bei PDFs mit Textschicht zieht `pdftotext` den Text, die Vorlage findet die Felder über Beschriftung und Spalte. Eine Vorlage enthält nur Beschriftungen, keine Werte, und darf deshalb ins Repository. Das Sprachmodell darf beim Schreiben einer neuen Vorlage helfen, danach läuft sie ohne Modell.
3. **Sprachmodell.** Für Scans, Fotos und unbekannte Layouts. Dann gehen Gehaltsdaten an das Modell; das ist auf der Ebene Erfassen erlaubt, die Person entscheidet. Ausweg: lokales Modell oder die Werte selbst ins Formular tippen.

Ein Lesefehler fällt beim Nachrechnen in der Regel auf: Ist das Brutto falsch gelesen, rechnet der Rechner eine andere Steuer, und das zeigt sich als Abweichung. Unbemerkt bliebe er nur, wenn Eingabe und Ergebnis passend falsch gelesen würden. Die Rechenproben fangen auch das weitgehend ab. Die Bestätigung bleibt trotzdem, damit die Person nicht Lesefehler als Abweichungen klären muss.

### Grenzen der Vorjahresprobe

- Sie bestätigt das Modul für die Regeln des Vorjahres. Was sich zum neuen Jahr ändert (neuer Programmablaufplan, neue Grenzwerte), prüft sie nicht. Dafür bleiben die Rechenfälle gegen die amtliche Schnittstelle und die fachliche Prüfung zuständig.
- Jedes Jahr braucht seine eigene Rechenvorschrift. Beim Lohn heißt das: Eine Probe für 2026 braucht den Programmablaufplan 2026. Liegt die Fassung für das Vorjahr im Modul nicht vor, kann nur durchgespielt, nicht nachgerechnet werden.
- Wer bisher keinen Dienstleister hatte und nichts eingereicht hat, hat keine Altfälle. Dann bleibt es bei Testfällen und Schnittstelle.

## Erfahrungen aus der ersten Probe

Am 25.12.2026 lief die Vorjahresprobe zum ersten Mal an einem echten Jahr, mit den Unterlagen eines Steuerbüros aus ADDISON Lohn.

- **Lesen ohne Sprachmodell geht.** Die PDFs eines Lohnprogramms haben eine Textschicht, `pdftotext -layout` erhält die Spalten. Eine Vorlage über Beschriftung und Spalte hat Abrechnung, Anmeldung und Lohnjournal vollständig gelesen. Das Sprachmodell hat beim Schreiben der Vorlage geholfen und danach keine Beträge mehr gesehen.
- **Die Vorlage braucht einen Probelauf.** Drei Stellen im Layout waren anders als erwartet: Werte zwei Zeilen unter ihrer Überschrift, ein Block, neben dem rechts fremde Beträge stehen, und eine Summenzeile im Lohnjournal, die gegenüber den Spalten verschoben ist. Die Rechenproben zwischen den Dokumenten haben die Fehler sofort gezeigt, bevor etwas verglichen wurde. Das spricht dafür, jede neue Vorlage an echten Unterlagen zu erproben und Fehler nicht durch Raten zu verdecken. Die Einzelheiten stehen im Werkzeug bei der Vorlage.
- **Drei Dokumentarten reichen.** Verdienstabrechnung mit Jahreswerten, Lohnsteuer-Anmeldung und kumuliertes Lohnjournal. Buchungsbelege, Zahlungslisten und Monatsjournale braucht die Probe nicht.
- **Ein gleichbleibendes Gehalt ist nur ein Rechenfall.** Zwölf gleiche Monate prüfen den Rechner an einer Stelle. Was die Probe dann zusätzlich zeigt: Felder richtig zugeordnet, Sachbezug richtig behandelt, Summen stimmig.
- **Nicht jede Eingabe steht auf den alten Unterlagen.** Der PKV-Basisbeitrag fehlte und musste aus dem Ergebnis zurückgerechnet werden. Das Werkzeug kennzeichnet solche Werte unter `aus_ergebnis`, damit niemand eine Übereinstimmung für einen Beleg hält, die durch die Rechnung vorgegeben ist.
- **Der Abgleich mit den Originalen darf entfallen,** wenn alle Rechenproben ok sind und die Person es so entscheidet. Das steht dann als `verzichtet` in der Akte und im Ergebnis, nicht als Bestätigung.
- **Gegenproben gehören dazu.** Ein grünes Ergebnis beweist wenig, solange nicht gezeigt ist, dass das Werkzeug Fehler findet. Falsche Steuerklasse, ein Euro mehr Basisbeitrag und eine erfundene Änderung im Jahr wurden erkannt und richtig vorsortiert.

## Was zurück ins Modul fließt

Für eine Steuerberechnung lässt sich ein Altfall nicht wirklich anonymisieren. Werden Beträge gerundet oder verschoben, stimmen sie nicht mehr mit dem alten Ergebnis überein, und der Fall muss neu an der Schnittstelle gerechnet werden. Dann ist er ein gewöhnlicher ausgedachter Rechenfall. Bleiben die Beträge stehen, ist die Person in einer kleinen Gesellschaft leicht zu erkennen. Deshalb gilt:

| Bleibt in der Akte | Kommt ins Modul, mit Zustimmung der Person |
|---|---|
| alte Ergebnisse, ausgelesene Eingaben, Vergleich je Zeitraum | **Abdeckung:** welche Merkmale geprüft wurden und mit welchem Ergebnis, ohne Beträge |
| Abweichungen mit Beträgen und ihre Klärung | **Lücken** und **Stolpersteine**, verallgemeinert nach Entscheidung 0003 |
| Schriftverkehr mit dem früheren Dienstleister | **Abwandlungen** als neue ausgedachte Testfälle, **Fragen** mit besserer Erklärung |

Die Abdeckung wird als Block `schwarm:abdeckung` in `abdeckung.md` des Moduls gesammelt. Das Format ist seit [Entscheidung 0007](../entscheidungen/0007-abdeckung-aus-echten-faellen.md) festgelegt: Pflichtfelder, erlaubte Merkmale je Modul (`abdeckung_merkmale` in `modul.yaml`), Zustimmung und die zwei Wege der Einreichung. Kurzform:

```yaml
id: probe-2026-01
jahr: 2026
art: vorjahresprobe          # vorjahresprobe | praxisabgleich
quelle_ergebnis: steuerbuero # steuerbuero | lohnprogramm | bescheid
merkmale: {steuerklasse: 1, krankenversicherung: privat, kirchensteuer: ja, zeitraeume: 12}
ergebnis: {gleich: 11, abweichung_erklaert: 1, offen: 0, nicht_abgedeckt: 0}
zugestimmt: true
erkenntnisse: [stolperstein-pkv-mitteilung]
```

Die `id` ist fortlaufend und verrät nichts über die Person. Bundesland, genaue Beträge und Zeitpunkte bleiben weg, damit sich der Eintrag keiner Gesellschaft zuordnen lässt. Aus allen Einträgen ergibt sich eine **Abdeckungskarte**: welche Merkmalskombinationen von wie vielen echten Fällen bestätigt sind und wo es noch keine Bestätigung gibt. Für den Reifegrad und für die Frage „Passt das Modul zu mir?“ sagt das mehr als die Zahl der Testfälle.

Wer Beträge trotzdem teilen will, etwa als vollständigen Rechenfall, darf es mit ausdrücklicher Zustimmung. Der Fall trägt dann `ausgedacht: false` und `herkunft: beigesteuert` und wird vor der Aufnahme von einer zweiten Person auf Erkennbarkeit geprüft. Der Standard ist es nicht.

## Bezug zum bestehenden Stand

- **Skill `modul-bauen`, Schritt 5.4:** Der Praxisabgleich der Patin ist die erste Vorjahresprobe eines Moduls. Er wird künftig wie hier beschrieben gemacht und als Abdeckung eingetragen.
- **Lohnmodul:** Der Abschnitt „Abgleich mit dem Steuerbüro“ in der `SKILL.md` und der „Empfohlene Einstieg“ im README beschreiben schon eine Vorjahresprobe ohne Werkzeug. Sie verweisen jetzt auf dieses Konzept.
- **`pruefen.py`:** verlangt in `testfaelle/` und `rechenfaelle/` weiterhin `ausgedacht: true`. Beigesteuerte Fälle bräuchten eine Ausnahme mit Pflichtfeld `herkunft`. Das kommt erst, wenn es den ersten solchen Fall gibt.

## Umsetzungsvorschlag

1. **Lohnmodul als Vorbild, erledigt.** `werkzeuge/vorjahresprobe.py lesen` liest PDFs mit der Vorlage `addison-lohn` (Verdienstabrechnung mit Jahreswerten, Lohnsteuer-Anmeldung, kumuliertes Lohnjournal) und schreibt `alt.yaml` mit Plausibilitätsprüfungen. `vergleichen` rechnet mit `angaben.yaml` nach, schreibt `ergebnis.yaml`, einen Abdeckungsvorschlag und die Ansicht. Beide geben dem Agenten nur einen Status ohne Beträge. Erste Anwendung am 25.12.2026: das Jahr 2026 des Modulpaten mit drei einzelnen Monaten und vier Jahressummen, alle Werte gleich. Ein Eingabewert (PKV-Basisbeitrag) war nur aus dem alten Ergebnis zurückgerechnet und ist als solcher gekennzeichnet. Bei der Erprobung fiel auf, dass die Summenzeile im Lohnjournal gegenüber den Spalten verschoben ist; die Vorlage summiert deshalb die Zeilen je Person und prüft gegen die Summenzeile.
2. **Lücken im Lohnmodul, erledigt.** Sieben Blöcke `schwarm:luecke` in `module/lohnsteuer-anmeldung/luecken.md`, abgeleitet aus den `grenzen` in `modul.yaml`. `pruefen.py` prüft `art` und die Bedingung `wann` gegen die Fragen des Moduls, Testfälle können unter `luecken` erwarten, welche Lücken zutreffen. `vorjahresprobe.py vergleichen` wertet `wann` je Monat aus (auch nach Änderungen im Jahr) und ordnet eine Abweichung in so einem Monat als `nicht_abgedeckt` ein. Stimmen die Beträge dort, nennt das Werkzeug die Lücke trotzdem, denn ein Zufallstreffer ist keine Abdeckung. Lücken mit `wann: immer` hängen an keiner Angabe und bleiben bei der Probe außen vor.
3. **Vorlage und Skill, erledigt.** Abschnitt „Vorjahresprobe“ in der Modul-`SKILL.md`-Vorlage, `abdeckung.md` und `abdeckung_merkmale` in der Modulvorlage.
4. **Format festschreiben, erledigt** als [Entscheidung 0007](../entscheidungen/0007-abdeckung-aus-echten-faellen.md). `pruefen.py` prüft Merkmale, Ergebnis und Zustimmung, `vorjahresprobe.py` schreibt den Vorschlag mit `zugestimmt: false`.

## Offene Fragen

- Soll das Durchspielen bei der Vorjahresprobe mit einem frischen Agenten laufen, der die alten Ergebnisse nicht sieht, und erst danach verglichen werden? Das wäre unvoreingenommener, kostet aber einen zweiten Lauf.
- Wie geht ein Modul mit Vorgängen um, bei denen das alte Ergebnis ein Bescheid der Behörde ist? Dann ist die historische Quelle zugleich die amtliche, und eine Abweichung spricht stärker gegen das Modul.
