# 0008 Relevante Regeln finden

- **Stand:** Angenommen am 27.12.2026, umgesetzt am selben Tag (`pruefen.py`, `regeln_fuer_fall.py`, Lesefassung, Modul `lohnsteuer-anmeldung`)
- **Anlass:** Beim Prüfen des Lohnmoduls (26.12.2026) fiel auf, dass manche Regeln sehr fallbezogen wirken, etwa `beherrschend`. Je mehr Menschen an einem Modul mitarbeiten, desto mehr solcher Regeln entstehen. Ein Agent kann nicht beliebig viel lesen. Er muss die Regeln finden, die für seinen Fall gelten, und darf die entscheidenden dabei nie übersehen.
- **Ergänzt:** [Entscheidung 0001](0001-modulformat-erster-entwurf.md) (Format von Regeln und Bedingungen), [Entscheidung 0006](0006-herkunft-und-nachpruefbarkeit.md) (Lücken mit `wann`), [Entscheidung 0007](0007-abdeckung-aus-echten-faellen.md) (Abdeckung).

## Ausgangslage

Das Lohnmodul hat zehn Regeln. Der Modul-Skill nennt sie in fester Reihenfolge, und ein Agent liest sie ohne Mühe alle. Bei fünfzig oder hundert Regeln geht das nicht mehr. Dann entscheidet der Agent selbst, was er liest, und das ist weder verlässlich noch nachprüfbar.

Zwei Eigenschaften einer Regel werden dabei leicht vermischt:

- **Tragweite:** Was passiert, wenn die Regel falsch angewendet wird? `beherrschend` wirkt speziell, entscheidet aber, ob das ganze Modul passt. Liegt sie falsch, fehlt die Sozialversicherung vollständig. `zuschuss_steuerpflichtig` betrifft dagegen nur einen Betrag.
- **Häufigkeit:** Wie viele Fälle betrifft die Regel? Das weiß beim Schreiben niemand genau.

Jede Regel hat ein `wenn` über die Angaben aus `fragen.md`, jede Lücke ein `wann`. Damit steht für einen Fall schon heute fest, welche Regeln zutreffen. Diese Information nutzt bisher kein Werkzeug.

## Entscheidungen

### 1. Relevanz folgt aus den Bedingungen, nicht aus einer Priorität

Es gibt kein Feld für Priorität oder Wichtigkeit. Eine Zahl von 1 bis 5 schätzt jeder Mensch anders ein, und sie veraltet, ohne dass es jemand merkt.

Ob eine Regel für einen Fall gilt, ergibt sich aus ihrer Bedingung und den Angaben des Falls. Für die Auswahl hat jede Regel einen von drei Zuständen:

| Zustand | Bedeutung |
|---|---|
| trifft zu | Die Bedingung ist mit den bekannten Angaben erfüllt |
| trifft nicht zu | Die Bedingung kann mit den bekannten Angaben nicht mehr erfüllt werden |
| offen | Das Ergebnis hängt an einer Angabe, die noch fehlt |

`eine:` trifft zu, sobald eine Bedingung zutrifft, und trifft nicht zu, wenn alle nicht zutreffen. `alle:` trifft nicht zu, sobald eine nicht zutrifft, und trifft zu, wenn alle zutreffen. Sonst ist der Zustand offen. Fehlt ein Feld, ist die einzelne Bedingung offen, statt wie in `regeln.md` als nicht erfüllt zu gelten. Fällt eine Frage wegen `nur_wenn` weg, gilt ihr Feld als beantwortet und leer. Dann greift wieder die bisherige Regel: Die Bedingung ist nicht erfüllt.

Die endgültige Auswertung in `pruefen.py` und in den Testfällen bleibt zweiwertig. Die dreiwertige Auswertung dient nur der Auswahl, solange der Fall noch nicht vollständig erfragt ist.

### 2. Weichen werden gekennzeichnet

Eine Regel, deren Ergebnis über den Zweig entscheidet, trägt `rolle: weiche`. Das sind Regeln, bei denen das Modul mit `wenn_nein` endet oder in einen anderen Zweig wechselt. Im Lohnmodul sind es `beherrschend` und `modul_passt`. Alle anderen Regeln brauchen kein Feld.

Für Weichen gilt:

- Der Agent wertet sie immer zuerst aus, vor jeder anderen Regel des Moduls.
- Eine Weiche braucht `wenn_nein`, damit der Agent sagen kann, warum der Fall nicht passt.
- Eine Weiche darf nicht `vermutet` sein.
- Die Testfälle decken je Weiche das Ergebnis ja und das Ergebnis nein ab.
- Für Reifegrad 2 hat ein Mensch jede Weiche gegen die Quellen geprüft (`geprueft`).

`pruefen.py` setzt die ersten vier Punkte durch, den fünften prüft es beim Reifegrad.

### 3. Der Agent liest von oben nach unten

1. **Katalog:** Welches Modul passt? Das sagen `description` im Modul-Skill, `zielgruppe` und `grenzen` in `modul.yaml`.
2. **Weichen:** Die wenigen Regeln mit `rolle: weiche`. Endet eine mit nein, hört der Agent auf.
3. **Regeln im Zweig:** Nur die Regeln, die für den Fall zutreffen oder offen sind, ausgewählt durch ein Werkzeug (Abschnitt 4).
4. **Lücken:** Nur die Lücken, deren `wann` zutrifft oder offen ist.

Die übrigen Regeln liest der Agent nicht. Er sagt der Person, wie viele Regeln das Modul hat und wie viele davon auf ihren Fall zutreffen.

### 4. Ein Werkzeug wählt für den Fall aus

`werkzeuge/regeln_fuer_fall.py` nimmt ein Modul und die bisher bekannten Angaben eines Falls, etwa den Ordner `angaben/` der Akte (jüngster Stand der Stammdaten, [Entscheidung 0010](0010-angaben-mit-gueltigkeit.md)) oder eine Teildatei während der Befragung. Es gibt zurück:

- die zutreffenden Regeln mit id, Titel, Status und dem Text aus `wenn_ja`,
- die offenen Regeln mit den Feldern, die noch fehlen,
- die nächste Frage: das fehlende Feld, das die meisten offenen Regeln entscheidet, Weichen zuerst, unter Beachtung von `nur_wenn` und der Reihenfolge in `fragen.md`,
- die zutreffenden und offenen Lücken.

Die Ausgabe enthält keine Beträge aus den Angaben, nur ids, Texte aus dem Modul und Feldnamen. Damit passt sie zum Grundsatz, dass Werkzeuge dem Agenten Status geben und die Werte in Ansichten für den Menschen stehen. Die Bedingungen wertet es mit denselben Funktionen aus wie `pruefen.py`, damit beide nie auseinanderlaufen.

Solange ein Modul klein ist, darf der Modul-Skill die Regeln weiter beim Namen nennen. Ab etwa zwanzig Regeln nennt er stattdessen das Werkzeug.

### 5. Häufigkeit wird gemessen, nicht geschätzt

Wie oft eine Regel zutrifft, steht nicht in der Regel. Es ergibt sich aus den Blöcken `schwarm:abdeckung` (Entscheidung 0007) und den Testfällen: Für jede Merkmalskombination lässt sich auswerten, welche Regeln zugetroffen haben. Eine Regel, die in keinem echten Fall zugetroffen hat, ist nicht unwichtig, sondern ungeprüft. Die Lesefassung kann das später anzeigen, damit eine Prüferin weiß, wo sie genauer hinsehen sollte.

### 6. Teilen statt wachsen

Wird ein Modul groß, ist das zuerst ein Zeichen, es zu teilen. Ein Hinweis darauf ist eine Weiche, hinter der zwei Gruppen von Regeln stehen, die nie gemeinsam zutreffen. Dann werden daraus zwei Module, zum Beispiel „nur der Gesellschafter-Geschäftsführer“ (Fall A) und „Gesellschafter-Geschäftsführer mit Minijob“ (Fall B). Die Weiche wandert in den Katalog: Sie entscheidet dann, welches Modul passt.

Ob geteilt wird, entscheidet die Patin. Eine feste Grenze gibt es nicht. Ab etwa dreißig Regeln prüft sie es bei jeder Freigabe und vermerkt das Ergebnis im Prüfprotokoll.

## Nicht entschieden

- Wie zwei Module dieselben Quellen und Begründungen nutzen, ohne sie zu verdoppeln. Das wird mit der ersten Teilung geregelt.
- Ein Katalog über alle Module, der mehr ist als die Liste der Modul-Skills. Er kommt, sobald es mehr als eine Handvoll Module gibt.
- Die Anzeige der gemessenen Häufigkeit in der Lesefassung. Sie kommt, sobald ein Modul mehr als einen Eintrag in `abdeckung.md` hat.

## Umsetzung

Nach Freigabe dieser Entscheidung:

1. `rolle: weiche` an `beherrschend` und `modul_passt` im Lohnmodul, Prüfungen für Weichen in `pruefen.py`, Vorlage im Skill `modul-bauen`.
2. `werkzeuge/regeln_fuer_fall.py` mit Tests: ein vollständiger Fall, ein halb erfragter Fall mit offener Sperrminorität, ein Fall, der an einer Weiche endet.
3. Lesefassung: Weichen oben und als solche gekennzeichnet.
4. Modul-Skill des Lohnmoduls: Schritt 1 nennt die Weichen über das Feld statt über ihre Namen.
