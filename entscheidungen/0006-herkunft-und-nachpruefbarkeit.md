# 0006 Herkunft und Nachprüfbarkeit

- **Stand:** Entwurf, 25.12.2026, umgesetzt am 26.12.2026 (Werkzeuge und Modul `lohnsteuer-anmeldung`)
- **Anlass:** Das Projekt kann nicht zusagen, dass jede Regel richtig und aktuell ist. Verantwortlich für eine Einreichung bleibt die Person, die sie abgibt. Was das Projekt zusagen kann, ist Transparenz: Jede Aussage lässt sich bis zur Quelle zurückverfolgen, und es ist sichtbar, was belegt, was ausgelegt und was nur vermutet ist. Am Modul `lohnsteuer-anmeldung` zeigten sich dabei vier Lücken: Quellen verweisen auf ganze Paragrafen in der jeweils aktuellen Fassung, Auslegungen sind nicht als solche erkennbar, die Herkunft endet beim Modul statt beim erzeugten Beleg, und es steht nirgends, wer eine Regel gegen die Quelle gelesen hat.

## Ausgangslage

Das Manifest verlangt „Jede Aussage hat eine Herkunft“ und „Lieber unvollständig als falsch“. Heute trägt jede Regel eine Liste `quellen` mit IDs, jede Quelle hat `titel`, `url` und `fassung`. `werkzeuge/pruefen.py` meldet Regeln ohne gültige Quelle.

## Entscheidungen

### 1. Drei Ebenen: Regel, Begründung, Quelle

Wissen ist wie ein Baum aufgebaut. Oben steht die Schlussfolgerung, darunter, nur bei Bedarf, warum sie gilt.

| Ebene | Block | Inhalt | wann der Agent sie liest |
|---|---|---|---|
| Regel | `schwarm:regel` | Bedingung und Folge, Status, Verweis auf Belege oder Begründung | immer, sie steuert den Vorgang |
| Begründung | `schwarm:begruendung` | Argumentationsschritte, jeder mit Belegstelle oder Verweis auf eine weitere Begründung | wenn die Person nachfragt, wenn die Regel nicht `belegt` ist oder wenn der Agent zweifelt |
| Quelle | `schwarm:quelle` | eine bestimmte Fassung oder Veröffentlichung mit stabilem Verweis | beim Nachprüfen |

So bleibt die oberste Ebene schlank, und ein Agent kann trotzdem jede Aussage bis zum Wortlaut verfolgen. Begründungen dürfen auf andere Begründungen verweisen. Zyklen sind nicht erlaubt.

Beispiel:

```yaml
# regeln.md
id: anmeldung_zahltag_folgemonat
status: ausgelegt
begruendung: zufluss-und-anmeldezeitraum
wenn:
  alle:
    - zahltag_monat > abrechnungsmonat
wenn_ja: Die Lohnsteuer gehört in die Anmeldung des Monats, in dem gezahlt wurde.
```

```yaml
# begruendungen.md
id: zufluss-und-anmeldezeitraum
these: Maßgeblich für die Anmeldung ist der Zeitpunkt der Zahlung, nicht der Monat, für den gezahlt wird.
schritte:
  - aussage: Die Lohnsteuer wird bei jeder Lohnzahlung einbehalten.
    beleg: {quelle: estg-38, fundstelle: "Abs. 3 Satz 1", zitat: "Der Arbeitgeber hat die Lohnsteuer für Rechnung des Arbeitnehmers bei jeder Lohnzahlung vom Arbeitslohn einzubehalten."}
  - aussage: Angemeldet wird die im Anmeldungszeitraum einzubehaltende Lohnsteuer.
    beleg: {quelle: estg-41a, fundstelle: "Abs. 1 Satz 1 Nr. 1"}
  - aussage: Daraus folgt, dass eine Zahlung im Folgemonat in dessen Anmeldung gehört.
    schluss: true
offen: Nicht an einer Verwaltungsanweisung geprüft.
```

Das Zitat im Beispiel ist zur Veranschaulichung und muss vor der Übernahme ins Modul gegen die Quelle geprüft werden.

### 2. Jede Regel trägt einen Status

| Status | Bedeutung | Pflicht |
|---|---|---|
| `belegt` | steht so in der Quelle | mindestens eine Belegstelle mit Fundstelle und Zitat |
| `ausgelegt` | aus Quellen abgeleitet | eine Begründung |
| `vermutet` | plausibel, aber nicht belegt | eine Begründung mit `offen` |

Der Agent nennt den Status, wenn er eine Regel anwendet, die nicht `belegt` ist: „Das ist unsere Auslegung, begründet hier, aber nicht amtlich bestätigt.“ Eine Regel mit `vermutet` darf keinen Betrag in einem Beleg bestimmen, ohne dass der Agent die Person darauf hinweist.

Die Rangfolge der Quellenarten ist: Gesetz, Verordnung, Rechtsprechung der obersten Bundesgerichte, Verwaltungsanweisung (BMF-Schreiben, Richtlinien, Hinweise), Merkblatt oder Auskunft einer Behörde, Fachliteratur. Eine Begründung, die nur auf Fachliteratur beruht, ist höchstens `ausgelegt`.

### 3. Quellen verweisen auf eine feste Fassung

Eine Quelle verweist nie stillschweigend auf „die aktuelle Fassung“, sondern auf eine bestimmte Fassung oder Veröffentlichung. Pflichtfelder:

| Feld | Inhalt |
|---|---|
| `id`, `titel`, `art` | wie bisher, `art` aus der Rangfolge oben |
| `fassung` | Stand oder Geltungsbeginn der Fassung, etwa „gültig ab 01.01.2026“ |
| `veroeffentlichung` | amtliche Fundstelle, etwa BGBl., BStBl. oder Datum und Geschäftszeichen |
| `url` | stabiler Verweis auf genau diese Fassung, wo es einen gibt, sonst auf die Abrufquelle |
| `schnappschuss` | Pfad zum abgelegten Wortlaut unter `quellen/` und dessen SHA-256 |
| `url_aktuell` | optional, Verweis auf die jeweils aktuelle Fassung zum Abgleich |
| `abgerufen` | Datum, an dem die Fassung gelesen wurde |

Die empfohlene Zitierform je Quellenart steht im Abschnitt „Zitierform“ unten.

Belegstellen nennen die genaue Fundstelle (Absatz, Satz, Nummer, Randziffer) und, wo möglich, ein kurzes Zitat des Wortlauts. Gesetze, Verordnungen, amtliche Erlasse und Gerichtsentscheidungen sind nach § 5 UrhG gemeinfrei und dürfen wörtlich übernommen werden. Aus Fachliteratur nur kurze Zitate. Mit dem Zitat kann ein Agent oder ein Wächter prüfen, ob der Satz in der verlinkten Fassung so steht und ob er in einer neueren noch steht.

### 4. Eine benannte Lücke ist besser als Schweigen

Weiß das Modul, dass es etwas nicht abdeckt, oder vermutet es eine Lücke, sagt es das. Dafür gibt es den Block `schwarm:luecke`:

```yaml
id: tantieme
art: bekannt          # bekannt | vermutet
wann: sonderverguetungen == ja
was: Tantiemen und Einmalzahlungen werden als sonstige Bezüge anders besteuert. Das Modul rechnet sie nicht.
folge: Auf ein Lohnprogramm oder eine Beratung verweisen. Selbst recherchierte Ergebnisse als nicht geprüft kennzeichnen.
```

`wann` sorgt dafür, dass der Agent eine Lücke nur anspricht, wenn sie den Fall betrifft. So entsteht keine Flut an Warnhinweisen. Eine Lücke ist zugleich eine Einladung: Wer den Fall hat, kann sie schließen.

Das Manifest wird entsprechend ergänzt: „Lieber unvollständig als falsch, und lieber eine benannte Lücke als Schweigen.“

### 5. Menschliche Prüfung wird vermerkt

Regeln und Begründungen können einen Prüfvermerk tragen:

```yaml
geprueft:
  - von: <github-name>
    am: 2026-12-25
    gegen: estg-41a            # Quelle, gegen die gelesen wurde
    schnappschuss: eb874ab7cb71  # Anfang des sha256 des Wortlauts, der gelesen wurde
```

Wer die Regel geschrieben hat, prüft nicht selbst. Wird der Wortlaut einer Quelle neu abgelegt und ändert sich dabei, passt `schnappschuss` nicht mehr, und `pruefen.py` meldet den Prüfvermerk als veraltet. Der Agent sagt, ob eine Regel von einem Menschen gegen die Quelle gelesen wurde.

### 6. Die Herkunft reicht bis zum erzeugten Beleg

Werkzeuge, die Belege erzeugen (Ausfüllhilfe, Verdienstabrechnung, Lohnkonto), schreiben einen Herkunftsvermerk dazu: Stand des Moduls (Commit), die angewendeten Regeln mit Status und die Quellen mit Fassung. Die Person kann so jede Zahl bis zum Gesetz zurückverfolgen.

### 7. Recherche jenseits des Moduls wird gekennzeichnet

Geht ein Agent über das Modul hinaus und recherchiert selbst, sagt er das und kennzeichnet das Ergebnis als „nicht im Modul, nicht geprüft“, mit den Quellen, die er benutzt hat. Lohnt sich das Ergebnis für alle, wird es als Regel mit Status `vermutet` oder `ausgelegt` vorgeschlagen.

## Zitierform

Stand der Recherche vom 25.12.2026:

- Für geltendes Bundesrecht gibt es noch kein amtliches Archiv mit festen Fassungen. Das Rechtsinformationssystem des Bundes (rechtsinformationen.bund.de) kennt den European Legislation Identifier (ELI) mit Fassungen, ist aber in der Testphase, enthält nur geltendes Recht und führt das EStG noch nicht. Frühere Fassungen sind dort für Anfang 2028 angekündigt.
- gesetze-im-internet.de zeigt nur den jeweils eingepflegten Stand, ohne Archiv, und hinkt teils hinterher. Beim EStG waren am 25.12.2026 laut Standangabe Änderungen aus BGBl. 2026 I Nr. 408 noch nicht eingearbeitet, eine davon rückwirkend zum 01.01.2026.
- Fest verlinkbar ist das Bundesgesetzblatt, seit 2023 amtlich elektronisch, etwa `https://www.recht.bund.de/eli/bund/bgbl-1/2024/387`.
- Das Lohnsteuer-Handbuch des BMF hat eigene Pfade je Jahrgang (`lsth.bundesfinanzministerium.de/lsth/2026/...`).
- Private Dienste mit Fassungsarchiv wie buzer.de helfen beim Finden von Änderungen, sind aber kein Beleg.

Deshalb wird eine Fassung über zwei Dinge festgehalten: über das letzte eingearbeitete Änderungsgesetz mit seinem festen BGBl-Link und über einen **Schnappschuss**. Der Schnappschuss ist der Wortlaut der zitierten Vorschrift, so wie er abgerufen wurde, abgelegt unter `quellen/` im Modul mit Abrufdatum und SHA-256 im Quellenblock. Gesetze, Verordnungen, amtliche Erlasse und Urteile sind nach § 5 UrhG gemeinfrei und dürfen so abgelegt werden. Sobald das Rechtsinformationssystem feste Fassungen anbietet, wird `url` auf den ELI der Fassung umgestellt.

| Art | Zitierform | Beispiel |
|---|---|---|
| Gesetz | Vorschrift, Stand (letztes eingearbeitetes Änderungsgesetz mit BGBl-Fundstelle), Abrufquelle, Abrufdatum, Schnappschuss | § 41a EStG, zuletzt geändert durch Art. … G v. … (BGBl. 2026 I Nr. …), gesetze-im-internet.de, abgerufen 25.12.2026 |
| Verordnung | wie Gesetz | § 4 LStDV, … |
| Änderungsgesetz | Name, Datum, BGBl-Fundstelle, ELI-Link | JStG 2024 v. 02.12.2024, BGBl. 2024 I Nr. 387 |
| BMF-Schreiben | Datum, Geschäftszeichen, DOK-Nummer, BStBl-Fundstelle sobald vorhanden, PDF mit Hash | BMF v. 16.12.2026, GZ IV C 5 - S 2333/…, (BStBl I S. …) |
| Richtlinie, Hinweis | Nummer, Jahrgang, Jahrgangs-URL | R 41a.1 LStR, H 41a.1 LStH 2026 |
| Urteil | Gericht, Art, Datum, Aktenzeichen, ECLI, Randnummer | BGH, Urt. v. 09.09.2021, I ZR 113/20, ECLI:DE:BGH:2021:090921UIZR113.20.0, Rn. 32 |
| Formular, Merkblatt | Behörde, Titel, Vordrucknummer, Stand, URL, Abrufdatum, Hash | |

## Was das Projekt zusagt und was nicht

**Das Projekt sagt nicht zu,** dass Regeln richtig, vollständig oder aktuell sind. Es prüft keinen Einzelfall und ist keine Rechts- oder Steuerberatung. Die Lizenzen schließen die Gewährleistung aus, soweit das Recht es zulässt. Verantwortlich für eine Einreichung ist die Person, die sie abgibt.

**Das Projekt sagt zu,** dass jede Regel ihre Quelle in einer bestimmten Fassung nennt, dass Auslegungen und Vermutungen als solche gekennzeichnet sind, dass bekannte Lücken benannt werden, dass jede erzeugte Zahl bis zur Quelle zurückverfolgbar ist und dass der Reifegrad zeigt, wie erprobt ein Modul ist.

Der Abschnitt „Was wir zusagen und was nicht“ im README sagt das in kurzer Form.

### Abgrenzung zu RDG und StBerG

Nach dem Stand der Recherche (Quellen in der Begründung des PR):

- Eine Rechtsdienstleistung (§ 2 Abs. 1 RDG) und eine Hilfeleistung in Steuersachen (§ 2 StBerG) setzen eine Tätigkeit in einer konkreten fremden Angelegenheit mit rechtlicher Prüfung des Einzelfalls voraus. Das StBerG verbietet das Unbefugten auch unentgeltlich (§ 5, Ausnahmen in § 6).
- Der BGH hat einen Vertragsgenerator mit vorgegebenen Fragen und Standardbausteinen nicht als Rechtsdienstleistung gewertet (Smartlaw, I ZR 113/20). Allgemeine Regeln, Quellen und Rechner, die eine Person für die eigene Angelegenheit selbst nutzt, halten wir danach für zulässig. Das ist unsere Auslegung. Die Entscheidung erging zum RDG, und zu frei antwortenden Agenten gibt es noch keine höchstrichterliche Rechtsprechung.
- Der Geschäftsführer, der die Lohnsteuer seiner eigenen Gesellschaft anmeldet, erledigt eine Angelegenheit der Gesellschaft, für die er handelt.

Daraus folgt für das Projekt:

- Keine Bezeichnungen wie „KI-Steuerberater“ und keine Zusagen wie „rechtssicher“ oder „geprüft“.
- In Issues und Discussions werden keine Einzelfälle beantwortet.
- Das Projekt betreibt keinen gehosteten Agenten, der Fälle anderer bearbeitet. Wer einen Fork als solchen Dienst betreibt, verantwortet die Zulässigkeit selbst.
- Seit 09.12.2026 gilt das neue Produkthaftungsgesetz, das Software als Produkt erfasst. Freie Software ist ausgenommen, solange sie außerhalb einer Geschäftstätigkeit bereitgestellt wird. Reine Vermögensschäden wie eine falsch berechnete Steuer ersetzt es nicht, ebenso wenig beruflich genutzte Daten. Was das für spätere Ausbaustufen und einen gemeinnützigen Träger bedeutet, steht im Konzept [Träger und Haftung](../konzepte/traeger-und-haftung.md). Die Übertragbarkeit der Smartlaw-Entscheidung auf frei antwortende Agenten klären wir mit einer Fachperson.

## Übergang

- `pruefen.py` meldet fehlende Felder als Hinweise, die die Prüfung bestehen lassen, falsche Angaben als Fehler: unbekannter Status, `belegt` ohne Fundstelle oder nur aus Fachliteratur, fehlende Begründung, ein Zitat, das nicht im Schnappschuss steht, ein Schnappschuss, dessen Hash nicht passt, Kreise zwischen Begründungen. Das Modul `lohnsteuer-anmeldung` ist umgestellt (26.12.2026). Pflicht werden die Felder, sobald ein zweites Modul sie trägt.
- `werkzeuge/quelle_sichern.py` legt den Wortlaut ab. Gesetze und Verordnungen kommen aus der XML-Fassung von gesetze-im-internet.de, mit dem Stand des Gesetzes als `veroeffentlichung`. Behördenseiten, Formulare und Merkblätter bekommen nur `abruf_sha256`, weil ihr Wortlaut nicht sicher gemeinfrei ist. Fachliteratur wird nur zitiert.
- `werkzeuge/herkunft.py` schreibt den Herkunftsvermerk, `werkzeuge/lohnbelege.py` hängt ihn an alle Belege.
- Das Feld `quellen` an Regeln bleibt als Kurzform erlaubt und bedeutet: belegt durch diese Quellen ohne genaue Fundstelle. Solche Regeln gelten bis zur Umstellung als `ausgelegt`.
- Die Vorlage im Skill `modul-bauen` wird angepasst.

## Offen

- Ein Wächter, der die Quellen regelmäßig neu abruft und meldet, wenn sich der Wortlaut geändert hat. Gegen den abgelegten Wortlaut prüft `pruefen.py` die Zitate schon.
- Klärung mit einer Fachperson für Berufsrecht: Smartlaw und frei antwortende Agenten, Betrieb neben einer Gesellschaft (StBerG), Träger und Rechtsform (siehe Konzept Träger und Haftung), Antworten von Maintainern in der Community.
- Ob Prüfvermerke eine Mindestanzahl brauchen, damit ein Modul einen Reifegrad erreicht.
