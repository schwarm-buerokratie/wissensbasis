# Konzept: Validierung mit Altfällen und Vorjahresprobe

- **Stand:** 25.12.2026
- **Anlass:** Viele Vorgänge, für die ein Modul entsteht, hat bisher ein Steuerbüro oder ein Programm erledigt. Deren Ergebnisse liegen bei den Leuten vor: Verdienstabrechnungen, Anmeldungen, Bescheide. Sie sind eine Prüfquelle, die weder ausgedachte Testfälle noch amtliche Testschnittstellen ersetzen können. Dazu kam die Frage, was bei so einer Prüfung Eingabe und Ausgabe ist, und dass auch Nutzende eines neuen Moduls vor dem ersten echten Lauf ihr Vorjahr nachrechnen wollen.
- **Bezug:** [Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md) (Akte und Modul), [Entscheidung 0005](../entscheidungen/0005-akte-sichern.md) (Anlauftest), Entscheidung 0006 „Herkunft und Nachprüfbarkeit“ (Entwurf auf dem Branch `feature/herkunft-nachpruefbarkeit`, Blöcke `schwarm:luecke`), [Werkzeuge und Ansichten](werkzeuge-und-ansichten.md), Skill [`modul-bauen`](../skills/modul-bauen/SKILL.md) Schritt 5.4 „Praxisabgleich“.
- **Status der Inhalte:** Entwurf zur Besprechung, nicht umgesetzt. Das Lohnmodul ist schon an einem Jahresverlauf 2026 nachgerechnet; dieses Konzept macht daraus ein festes Verfahren.

## Kurz gesagt

Ein Modul wird aus drei Richtungen geprüft: fachlich gegen Gesetz und Regeln, amtlich gegen Testschnittstellen der Behörde und historisch gegen echte Ergebnisse von früher. Die historische Prüfung läuft in der Fallakte und heißt für Nutzende **Vorjahresprobe**: Bevor sie dem Modul den ersten echten Vorgang anvertrauen, rechnen sie das letzte Jahr nach und vergleichen mit dem, was das Steuerbüro oder das Programm damals ergeben hat. Ins Modul fließen keine Beträge zurück, sondern was die Probe gelehrt hat: welche Fälle bestätigt sind, welche Lücken es gibt, welche Fragen fehlen.

## Drei Prüfquellen

| Quelle | Im Modul | Was sie prüft | Was sie nicht prüft |
|---|---|---|---|
| **Fachlich:** Gesetz, Verwaltungsanweisung, Regeln | `regeln.md`, `testfaelle/` | ob ein Fall richtig eingeordnet wird | ob die Regeln zu echten Fällen passen |
| **Amtlich:** Testschnittstelle der Behörde, etwa der BMF-Steuerrechner | `rechenfaelle/`, alle `ausgedacht: true` | ob der Rechner die amtliche Vorschrift richtig umsetzt | nur Fälle, an die beim Ausdenken jemand gedacht hat |
| **Historisch:** Ergebnisse von Steuerbüro, Lohnprogramm oder Bescheid | Abdeckung und Lücken, Ergebnis ohne Zahlen | ob das Modul in echten Fällen zum selben Ergebnis kommt | ob das frühere Ergebnis richtig war |

Die historische Quelle bringt echte Kombinationen von Merkmalen und ein Ergebnis, das ein Dritter unabhängig erzeugt hat. Dafür kann sie selbst falsch sein. Eine Abweichung heißt deshalb zuerst „klären“, nicht „Modul falsch“. Wo es eine amtliche Schnittstelle gibt, entscheidet sie.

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
| Fehler im Modul | Die amtliche Schnittstelle rechnet wie das alte Ergebnis | Issue, Abwandlung als neuer Rechenfall, Fehler beheben |
| Lücke: Fall, den das Modul nicht kennt | Merkmal, das in keiner Regel und keinem Rechenfall vorkommt | Block `schwarm:luecke` (Entscheidung 0006), Stolperstein; das Modul meldet den Fall künftig selbst |
| Erfassungsfehler oder fehlende Frage | Eingabe aus dem Durchspielen weicht von der Eingabe hinter dem alten Ergebnis ab | Frage oder `erklaerung` in `fragen.md` verbessern |
| Änderung im Jahr nicht erfasst | Abweichung beginnt mitten im Jahr und bleibt dann gleich | Schritt 2 nachholen; kann das Modul es nicht abbilden, ist es eine Lücke |
| Fehler im alten Ergebnis | Modul und amtliche Schnittstelle stimmen überein, das alte Ergebnis nicht | Hinweis an die Person, Klärung mit dem Steuerbüro. Das Modul berichtigt keine alten Anmeldungen. |
| Rundung, Darstellung | Differenz im Centbereich, gleiche Summe im Jahr | dokumentieren, wenn es die Regel des Moduls betrifft |

Damit eine Lücke auffällt, statt still falsch gerechnet zu werden, braucht jedes Modul seine bekannten Lücken als `schwarm:luecke` mit Bedingung `wann`. Die Probe prüft zuerst, ob ein Zeitraum unter eine bekannte Lücke fällt, und meldet ihn dann als „nicht abgedeckt“ statt als Abweichung.

### Grenzen der Vorjahresprobe

- Sie bestätigt das Modul für die Regeln des Vorjahres. Was sich zum neuen Jahr ändert (neuer Programmablaufplan, neue Grenzwerte), prüft sie nicht. Dafür bleiben die amtliche Schnittstelle und die fachliche Prüfung zuständig.
- Jedes Jahr braucht seine eigene Rechenvorschrift. Beim Lohn heißt das: Eine Probe für 2026 braucht den Programmablaufplan 2026. Liegt die Fassung für das Vorjahr im Modul nicht vor, kann nur durchgespielt, nicht nachgerechnet werden.
- Wer bisher keinen Dienstleister hatte und nichts eingereicht hat, hat keine Altfälle. Dann bleibt es bei Testfällen und Schnittstelle.

## Was zurück ins Modul fließt

Für eine Steuerberechnung lässt sich ein Altfall nicht wirklich anonymisieren. Werden Beträge gerundet oder verschoben, stimmen sie nicht mehr mit dem alten Ergebnis überein, und der Fall muss neu an der Schnittstelle gerechnet werden. Dann ist er ein gewöhnlicher ausgedachter Rechenfall. Bleiben die Beträge stehen, ist die Person in einer kleinen Gesellschaft leicht zu erkennen. Deshalb gilt:

| Bleibt in der Akte | Kommt ins Modul, mit Zustimmung der Person |
|---|---|
| alte Ergebnisse, ausgelesene Eingaben, Vergleich je Zeitraum | **Abdeckung:** welche Merkmale geprüft wurden und mit welchem Ergebnis, ohne Beträge |
| Abweichungen mit Beträgen und ihre Klärung | **Lücken** und **Stolpersteine**, verallgemeinert nach Entscheidung 0003 |
| Schriftverkehr mit dem früheren Dienstleister | **Abwandlungen** als neue ausgedachte Testfälle, **Fragen** mit besserer Erklärung |

Die Abdeckung wird als Block im Modul gesammelt, etwa in `abdeckung.md`:

```yaml
# Vorschlag, noch nicht Teil des Formats
id: probe-2026-01
jahr: 2026
art: vorjahresprobe          # vorjahresprobe | praxisabgleich
quelle_ergebnis: steuerbuero # steuerbuero | lohnprogramm | bescheid
merkmale: {steuerklasse: 1, krankenversicherung: privat, kirchensteuer: ja, zeitraeume: 12}
ergebnis: {gleich: 11, abweichung_erklaert: 1, offen: 0, nicht_abgedeckt: 0}
erkenntnisse: [stolperstein-pkv-mitteilung]
```

Die `id` ist fortlaufend und verrät nichts über die Person. Bundesland, genaue Beträge und Zeitpunkte bleiben weg, damit sich der Eintrag keiner Gesellschaft zuordnen lässt. Aus allen Einträgen ergibt sich eine **Abdeckungskarte**: welche Merkmalskombinationen von wie vielen echten Fällen bestätigt sind und wo es noch keine Bestätigung gibt. Für den Reifegrad und für die Frage „Passt das Modul zu mir?“ sagt das mehr als die Zahl der Testfälle.

Wer Beträge trotzdem teilen will, etwa als vollständigen Rechenfall, darf es mit ausdrücklicher Zustimmung. Der Fall trägt dann `ausgedacht: false` und `herkunft: beigesteuert` und wird vor der Aufnahme von einer zweiten Person auf Erkennbarkeit geprüft. Der Standard ist es nicht.

## Bezug zum bestehenden Stand

- **Skill `modul-bauen`, Schritt 5.4:** Der Praxisabgleich der Patin ist die erste Vorjahresprobe eines Moduls. Er wird künftig wie hier beschrieben gemacht und als Abdeckung eingetragen.
- **Lohnmodul:** Der Abschnitt „Abgleich mit dem Steuerbüro“ in der `SKILL.md` und der „Empfohlene Einstieg“ im README beschreiben schon eine Vorjahresprobe ohne Werkzeug. Sie verweisen jetzt auf dieses Konzept.
- **`pruefen.py`:** verlangt in `testfaelle/` und `rechenfaelle/` weiterhin `ausgedacht: true`. Beigesteuerte Fälle bräuchten eine Ausnahme mit Pflichtfeld `herkunft`. Das kommt erst, wenn es den ersten solchen Fall gibt.

## Umsetzungsvorschlag

1. **Lohnmodul als Vorbild.** Werkzeug `vorjahresprobe.py` (oder Unterbefehl von `lohnsteuer.py`): liest `vorjahresprobe/JJJJ/` mit den ausgelesenen alten Werten, rechnet mit dem Programmablaufplan des Jahres, schreibt `ergebnis.yaml` und die Ansicht. Erste Anwendung: das schon von Hand nachgerechnete Jahr 2026 des Modulpaten noch einmal mit dem Werkzeug, vor der ersten eigenen Anmeldung im Februar 2027. Stimmt das Werkzeug mit dem Handabgleich überein, ist es selbst geprüft.
2. **Lücken im Lohnmodul** als `schwarm:luecke` anlegen, sobald Entscheidung 0006 angenommen ist. Die `grenzen` aus `modul.yaml` sind der Ausgangspunkt.
3. **Vorlage und Skill:** Abschnitt „Vorjahresprobe“ in der Modul-`SKILL.md`-Vorlage, `abdeckung.md` in die Modulvorlage, sobald das Format feststeht.
4. **Format festschreiben** als Entscheidung, nach der ersten echten Probe.

## Offene Fragen

- Wie wird die Zustimmung zum Rückfluss festgehalten? Vorschlag: Feld in `vorjahresprobe/JJJJ/ergebnis.yaml`, der Agent schlägt den Abdeckungseintrag als Pull Request vor, die Person reicht ihn selbst ein.
- Reicht eine Abdeckungskarte mit wenigen Merkmalen, oder braucht es eine Mindestzahl an Fällen je Kombination, bevor sie als bestätigt gilt?
- Soll das Durchspielen bei der Vorjahresprobe mit einem frischen Agenten laufen, der die alten Ergebnisse nicht sieht, und erst danach verglichen werden? Das wäre unvoreingenommener, kostet aber einen zweiten Lauf.
- Wie geht ein Modul mit Vorgängen um, bei denen das alte Ergebnis ein Bescheid der Behörde ist? Dann ist die historische Quelle zugleich die amtliche, und eine Abweichung spricht stärker gegen das Modul.
