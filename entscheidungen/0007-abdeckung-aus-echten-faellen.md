# 0007 Abdeckung aus echten Fällen

- **Stand:** Entwurf, 26.12.2026
- **Anlass:** Die erste Vorjahresprobe am Lohnmodul (25.12.2026) hat einen Eintrag `schwarm:abdeckung` erzeugt. Das Format stand bis dahin nur als Vorschlag im Konzept. Bevor andere Personen Ergebnisse ihrer Probe zurückgeben, muss feststehen, was ein solcher Eintrag enthalten darf und was nicht.
- **Begründung:** [Konzept: Validierung mit Altfällen](../konzepte/validierung-mit-altfaellen.md), Abschnitt „Was zurück ins Modul fließt“.
- **Ergänzt:** [Entscheidung 0003](0003-modul-und-fallakte.md) (was in die Akte gehört und was ins Modul), [Entscheidung 0006](0006-herkunft-und-nachpruefbarkeit.md) (Lücken).

## Ausgangslage

Ein Modul wird mit ausgedachten Testfällen und amtlichen Rechenfällen geprüft. Ob es auch echte Fälle trifft, zeigt erst der Vergleich mit alten Ergebnissen von Steuerbüro, Lohnprogramm oder Behörde. Diese Ergebnisse lassen sich nicht anonymisieren, ohne dass sie ihren Wert verlieren: Werden Beträge verändert, stimmen sie nicht mehr mit dem alten Ergebnis überein. Übrig bleibt die Aussage, welche Art von Fall geprüft wurde und wie der Vergleich ausging.

## Entscheidungen

### 1. Ein Block je Probe, ohne Beträge

Jede Vorjahresprobe und jeder Praxisabgleich, dessen Ergebnis zurückfließt, wird ein Block `schwarm:abdeckung` in `module/<id>/abdeckung.md`:

```yaml
id: probe-2026-01            # fortlaufend je Jahr, verrät nichts über die Person
jahr: 2026                   # geprüftes Jahr
art: vorjahresprobe          # vorjahresprobe | praxisabgleich
quelle_ergebnis: lohnprogramm  # steuerbuero | lohnprogramm | bescheid | selbst
merkmale:                    # nur Merkmale und Werte aus abdeckung_merkmale in modul.yaml
  steuerklasse: 1
  krankenversicherung: privat
ergebnis: {gleich: 3, abweichung_erklaert: 0, offen: 0, nicht_abgedeckt: 0}
zugestimmt: true             # die Person hat dem Rückfluss zugestimmt
eingaben_aus_ergebnis: []    # optional, Felder aus fragen.md, die nur aus dem alten Ergebnis stammen
luecken: []                  # optional, ids aus luecken.md, die den Fall betrafen
gelesen: Layout-Vorlage ...  # optional, wie die alten Ergebnisse gelesen wurden
erkenntnisse: []             # optional, Kurznamen von Stolpersteinen oder Lücken, die aus der Probe entstanden
```

`ergebnis` zählt die einzeln geprüften Zeiträume. Die vier Schlüssel sind Pflicht und ganze Zahlen. Beträge, Datumsangaben außer dem Jahr, Bundesland, Namen von Steuerbüros, Versicherungen oder Programmen mit Versionsnummer gehören nicht in den Block. Sie bleiben in der Akte (`vorjahresprobe/JJJJ/`).

### 2. Das Modul legt fest, welche Merkmale erlaubt sind

`modul.yaml` führt eine Liste `abdeckung_merkmale` mit jedem zulässigen Merkmal und seinen Werten:

```yaml
abdeckung_merkmale:
  steuerklasse: [1, 2, 3, 4, 5, 6]
  kirchensteuer: [ja, nein]
```

Die Werte sind grob genug gewählt, dass sie keinen Betrag verraten: Kirchensteuer ja oder nein statt der Konfession, Kinderfreibeträge ja oder nein statt der Zahl. Neue Merkmale ergänzt die Patin in `modul.yaml`, nicht die einreichende Person im Block. `werkzeuge/pruefen.py` lehnt Blöcke mit unbekannten Merkmalen oder Werten ab, ebenso Blöcke mit `zugestimmt` ungleich `true` und Felder in `eingaben_aus_ergebnis` oder `luecken`, die das Modul nicht kennt.

### 3. Zustimmung steht zweimal fest

Die Person stimmt in ihrer Akte zu (`rueckfluss_zugestimmt: true` in `vorjahresprobe/JJJJ/ergebnis.yaml`), und der Block trägt `zugestimmt: true`. `werkzeuge/vorjahresprobe.py` schreibt den Vorschlag immer mit `zugestimmt: false`. Ein Agent setzt das Feld erst, wenn die Person es ausdrücklich sagt, und reicht nie ohne sie ein.

### 4. Wer einreicht, wird sichtbar

Ein Pull Request trägt den Namen der Person, die ihn stellt. Zusammen mit den Merkmalen sagt der Eintrag dann etwas über ihre eigene Steuer, etwa Steuerklasse und Kirchenzugehörigkeit. Deshalb gibt es zwei Wege:

| Weg | Was sichtbar wird |
|---|---|
| Die Person reicht selbst ein | Ihr GitHub-Name steht neben den Merkmalen |
| Die Person schickt den Vorschlag an die Patin oder ein Mitglied des Kernteams, die ihn einreichen | Nur die einreichende Person ist sichtbar, nicht die Herkunft |

*Seit 30.12.2026 ruht der zweite Weg, siehe [Nachtrag in 0013](0013-echte-faelle-beisteuern.md#nachtrag-vorerst-nur-mit-github-konto-30122026).*

Der Agent nennt beide Wege, bevor die Person zustimmt. Wer über Dritte einreicht, schickt nur die Datei `abdeckung-vorschlag.yaml`, keine Teile der Akte.

### 5. Ein Fall reicht, die Zahl wird gezeigt

Eine Merkmalskombination gilt ab einem echten Fall als bestätigt. Eine Mindestzahl würde kleine Module dauerhaft ohne Bestätigung lassen. Stattdessen zeigt jede Auswertung, wie viele Fälle hinter einer Kombination stehen, und der Agent sagt es der Person („einmal an einem echten Fall bestätigt“). Ein Block mit `offen` größer null bestätigt nichts, bis die Abweichung geklärt und der Block nachgeführt ist.

### 6. Abdeckung ist kein durchlaufener Vorgang

Eine Probe vergleicht Rechenergebnisse, sie reicht nichts ein und bekommt keinen Bescheid. Sie zählt deshalb nicht als „Vorgang vollständig durchlaufen“ für Reifegrad 3. Für Reifegrad 2 kann sie der echte Vorgang sein, mit dem das Modul vorbereitet wurde, wenn die Patin das in der Statuszeile des Moduls so angibt.

## Nicht entschieden

- Beigesteuerte Rechenfälle mit echten Beträgen (`ausgedacht: false`, `herkunft: beigesteuert`). Das Konzept beschreibt sie, geregelt wird es mit dem ersten solchen Fall.
- Eine Abdeckungskarte, die alle Blöcke eines Moduls zusammenfasst. Sie kommt, sobald ein Modul mehr als eine Handvoll Einträge hat.
