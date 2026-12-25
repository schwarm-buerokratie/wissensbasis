# 0004 Module nach Rechtsgebiet, Patenschaft nach Rechtsgrundlage

- **Stand:** Entwurf, 25.12.2026
- **Anlass:** Das Modul `lohnsteuer-anmeldung` deckt bisher nur eine Konstellation ab: den beherrschenden Gesellschafter-Geschäftsführer ohne Sozialversicherung. Andere Unternehmen haben Angestellte, Minijobs oder Aushilfen. Offen war, ob solche Fälle das Modul erweitern oder eigene Module werden, und wer dann wofür verantwortlich ist.

## Ausgangslage

MODULWEG.md kennt genau eine Patin je Modul und Contributor, die „an einer Fallkonstellation“ mitarbeiten. Patenwechsel sollten mit den ersten Modulen erprobt werden.

Ein erster Gedanke war, je Beschäftigungsart ein Modul zu bauen, etwa „Minijob“ neben „Lohnsteuer“. Das trägt nicht. Ein Minijob berührt mehrere Rechtsgebiete zugleich:

| Aspekt | Rechtsgrundlage | gezahlt oder gemeldet an |
|---|---|---|
| Pauschsteuer 2 % | EStG, § 40a Abs. 2 | Minijob-Zentrale |
| oder Lohnsteuer nach ELStAM | EStG | Finanzamt |
| Pauschalbeiträge KV und RV | SGB IV, SGB V, SGB VI | Minijob-Zentrale |
| Umlagen U1, U2, Insolvenzgeld | AAG, SGB III | Minijob-Zentrale |
| An- und Abmeldung | DEÜV | Minijob-Zentrale |
| Lohnnachweis | SGB VII | Berufsgenossenschaft |
| kurzfristige Aushilfe, Pauschsteuer 25 % | EStG, § 40a Abs. 1 | Finanzamt |

Ein Modul „Minijob“ müsste Steuerrecht enthalten, und wer die Lohnsteuer betreut, müsste trotzdem Minijobs kennen. Die Zuständigkeit wäre doppelt und unklar.

## Entscheidungen

### 1. Ein Modul deckt ein Rechtsgebiet ab

Ein Modul schneidet nach Rechtsgebiet und Behörde, etwa Lohnsteuer beim Finanzamt, Sozialabgaben bei der Einzugsstelle, Unfallversicherung bei der Berufsgenossenschaft. Wie jemand beschäftigt ist (Gesellschafter-Geschäftsführer, Angestellte, Minijob, kurzfristige Aushilfe, Azubi), ist eine Fallkonstellation innerhalb jedes Moduls, das sie berührt.

Beispiel für den Lohn, wenn er einmal mehr als einen Fall abdeckt:

```
lohnsteuer/          Fälle: GGF, Angestellte, Minijob (Pauschsteuer oder ELStAM), kurzfristige Aushilfe
sozialabgaben/       Fälle: Angestellte, Minijob, Minderheits-GF; Einzugsstellen Krankenkasse und Minijob-Zentrale
unfallversicherung/  Fälle: alle, jährlicher Lohnnachweis
```

### 2. Wem die Rechtsgrundlage gehört, dem gehört die Regel

Jede Regel hat genau einen Ort: das Modul, zu dessen Rechtsgebiet die Rechtsgrundlage gehört. Andere Module verweisen darauf. Die Pauschsteuer von 2 % steht im EStG und gehört deshalb zur Lohnsteuer, auch wenn sie mit dem Beitragsnachweis an die Minijob-Zentrale geht. Das Modul für die Sozialabgaben beschreibt den Zahlweg und verweist auf die Regel.

### 3. Schnittstellen bleiben, sie werden gemeinsam freigegeben

Ganz ohne Überschneidung geht es nicht. Die Vorsorgepauschale in der Lohnsteuer hängt von den Beiträgen zur Sozialversicherung ab. Ein gemeinsames Lohnjournal und ein gemeinsamer Katalog der Lohnarten werden von mehreren Modulen beschrieben. Deshalb gilt: **Eine Änderung, die mehrere Module oder ein gemeinsames Werkzeug berührt, braucht die Freigabe aller betroffenen Patinnen.** `CODEOWNERS` setzt das je Ordner durch. Gemeinsame Werkzeuge ohne eigenes Rechtsgebiet betreut das Kernteam.

### 4. Erweitern: Contributor oder Bereichspatenschaft

| Erweiterung | Weg | wer gibt frei |
|---|---|---|
| neuer Fall im selben Rechtsgebiet, etwa Tantieme, Dienstwagen, Lohnerhöhung | Contributor | die Patin des Moduls |
| neues Rechtsgebiet, etwa Sozialabgaben für Angestellte | Bereichspatenschaft für einen eigenen Ordner im Modul | die Bereichspatin für ihren Ordner, die Hauptpatin für alles Übrige |
| der Bereich wächst und lebt eigenständig | eigenes Modul, die Bereichspatin wird Patin | die neue Patin |

Die Verantwortung liegt bei der Person, die den Vorgang selbst durchläuft. Wer keine sozialversicherungspflichtigen Angestellten hat, kann die Meldungen an die Krankenkasse nicht in der Praxis prüfen, und eine Freigabe wäre dann nur ein Formcheck.

Eine Bereichspatenschaft trägt dieselben Pflichten wie eine Patenschaft (MODULWEG.md, „Was die Patenschaft verlangt“), beschränkt auf ihren Ordner. Das Kernteam weist sie zu wie eine Patenschaft.

### 5. Aufteilen erst beim zweiten echten Vorgang

Module werden nicht vorab nach künftigen Fällen aufgeteilt. Solange nur eine Person mit einem Vorgang beteiligt ist, bleibt es ein Modul, intern nach Rechtsgebiet gegliedert. Aufgeteilt wird, wenn eine zweite Person mit einem echten Vorgang in einem anderen Rechtsgebiet dazukommt. Dann zeigt sich, wo die Grenze im Alltag verläuft.

### 6. Patenschaft abgeben

Eine Patin kann ihre Patenschaft jederzeit abgeben:

1. Sie schlägt eine Nachfolge vor, oder das Modul wird frei.
2. Das Kernteam stimmt zu.
3. Eine kurze Übergabenotiz im Konzept des Moduls hält offene Punkte, nächste Fristen und den Stand der Testfälle fest.
4. `patin` in `modul.yaml` und `CODEOWNERS` werden im selben Pull Request umgestellt.

Wer abgibt, kann als Contributor dabeibleiben.

### 7. Jedes Modul erkennt seine Grenze

Ein Modul fragt am Anfang ab, ob der Fall in seinen Zuschnitt passt, und sagt klar, wenn nicht. Gibt es für den anderen Teil ein Modul, verweist es darauf, sonst sagt es, dass es noch keines gibt. Ein Agent rechnet nicht still über die Grenze hinaus.

## Folgen für das Modul `lohnsteuer-anmeldung`

- Es bleibt ein Modul mit Jakob Wowy als Patin. Die Ausschlussfrage zur Sozialversicherung bleibt die Grenze.
- Fälle wie Lohnerhöhung, Tantieme oder Dienstwagen kommen als Fallkonstellationen hinzu.
- Eine Umbenennung in `lohnsteuer` und eine Gliederung nach Rechtsgebiet folgen erst, wenn ein zweites Rechtsgebiet dazukommt.

## Offen

- **Pakete.** Für eine Lebenslage wie „Lohn in der Ein-Personen-GmbH“ oder „Lohn im Kleinbetrieb“ könnte ein dünnes Paket festlegen, welche Module in welcher Reihenfolge gebraucht werden, ohne eigene Regeln. Ob das nötig ist, zeigt sich, wenn es mehr als ein Modul für den Lohn gibt.
- **Vertragliches.** Ein Lohnmodul liest aus dem Arbeits- oder Geschäftsführervertrag nur, was das Entgelt bestimmt. Beim beherrschenden Gesellschafter-Geschäftsführer gehören die Anforderungen des Fremdvergleichs dazu (im Voraus vereinbart, klar, angemessen, tatsächlich durchgeführt). Ob das ein eigenes Rechtsgebiet wird, bleibt offen.
- **Gemeinsame Schnittstellen.** Eine gemeinsame Angaben-Datei je Monat, ein Katalog der Lohnarten und ein Lohnjournal für mehrere Module werden festgelegt, sobald ein zweites Modul sie braucht.
- `CODEOWNERS` gibt es noch nicht. Die Datei entsteht mit der ersten Bereichspatenschaft oder dem ersten Pull Request von außen.
