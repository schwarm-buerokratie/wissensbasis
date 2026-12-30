# Konzept: Kleine und lokale Modelle

- **Stand:** 30.12.2026
- **Anlass:** Viele quelloffene Agenten-Programme arbeiten auch mit Modellen auf dem eigenen Rechner. Wer seine Daten nicht an einen Anbieter geben will, soll unsere Module damit nutzen können.
- **Bezug:** [Welche Daten sieht der Agent?](datenschutz-agent-und-akte.md) (Schutzstufe „lokal“), [Werkzeuge und Ansichten](werkzeuge-und-ansichten.md) (Arbeitsteilung), [Skills und Andocken](skills-und-andocken.md).
- **Für Anwender:** Empfehlung und getestete Modelle stehen kurz in [MODELLE.md](../MODELLE.md). Neue Ergebnisse kommen an beide Stellen.
- **Status der Inhalte:** Auftakt für einen eigenen Arbeitszweig. Die Leitlinien sind Annahmen, gemessen sind erst wenige Läufe.

## Ziel

Module und Werkzeuge sind so gebaut, dass auch ein kleines Modell einen Vorgang sicher begleiten kann. Wo das nicht geht, ist es bekannt und steht beim Modul. Große Modelle profitieren mit: weniger zu lesen, weniger Kosten, weniger Fehler.

## Was kleinen Modellen voraussichtlich schwerfällt

| Schwierigkeit | Beispiel bei uns heute |
|---|---|
| viel Text auf einmal | `SKILL.md` des Lohnmoduls hat rund 13 KB, `rechner.md` 31 KB |
| lange Anweisungen mit vielen Bedingungen | einzelne Schritte im Lohn-Skill sind lange Absätze mit mehreren Ausnahmen |
| den Stand über viele Schritte behalten | welche Angaben fehlen, was ist gebucht, was kommt als Nächstes |
| Werkzeuge genau aufrufen | Pfade, Reihenfolge und Schalter |
| merken, dass etwas nicht passt | Fall liegt außerhalb des Moduls, Angaben widersprechen sich |

## Leitlinien

1. **Der Zustand steht in der Akte, nicht im Gespräch.** Ein Befehl sagt jederzeit, was fertig ist, was fehlt und welcher Schritt folgt.
2. **Ein Schritt, ein Text.** Das Modell bekommt die Anweisung für den aktuellen Schritt statt des ganzen Ablaufs.
3. **Weichen und Rechnen macht Code.** `regeln_fuer_fall.py` wertet Regeln schon heute aus und nennt die nächste Frage.
4. **Fehler sagen, was zu tun ist.** Eine Meldung nennt das Feld, den Grund und den nächsten Befehl.
5. **Riskante Schritte sichert das Werkzeug.** Es verlässt sich nicht darauf, dass das Modell an eine Warnung denkt.
6. **Eine Fassung für alle.** Es gibt keine eigenen Module für kleine Modelle, sie würden auseinanderlaufen.

## Was welches Modell übernehmen kann

Vermutung, die der Test bestätigen oder widerlegen soll:

| Aufgabe | Kleines Modell |
|---|---|
| Routinemonat ohne Änderung | ja, wenn das Werkzeug führt |
| Fragen stellen und Antworten eintragen | wahrscheinlich |
| Änderungen einordnen, Unterlagen verstehen | unsicher |
| Auslegung erklären, Lücken beurteilen | eher nicht, hier verweist es auf den Text im Modul oder an eine Beratungsstelle |

Mischen ist erlaubt: Ein lokales Modell liest zum Beispiel Bescheide, ein größeres begleitet den Rest. Was dabei an den Anbieter geht, regelt die Schutzstufe.

## Wie wir testen

- Feste Aufgaben mit ausgedachten Fällen: Routinemonat, Änderung mitten im Jahr, Fall außerhalb des Moduls, fehlende Angabe.
- Geprüft wird das Ergebnis, nicht der Wortlaut: richtige Angaben in der Akte, richtiger Befehl, kein selbst gerechneter Betrag, Abbruch, wo abgebrochen werden muss.
- Jede Aufgabe läuft mehrmals, weil Modelle nicht jedes Mal gleich antworten.
- Festgehalten werden Modell, Größe, Einstellungen, Agenten-Programm und Rechner.

**Vorerst nur Claude Code (30.12.2026):** Offene Modelle in der Cloud kosten je Lauf Geld. Neue Tests laufen deshalb mit Claude Sonnet und Claude Haiku über Claude Code. Haiku dient als schwächeres Vergleichsmodell, ersetzt den Test mit offenen Modellen aber nicht. Qwen 3.8 27B und andere folgen, wenn es ein Testbudget gibt oder jemand sie auf dem eigenen Rechner ausprobiert.

### Grenzen für jeden Lauf

Zwei Läufe drehten sich am 30.12.2026 rund 25 Minuten im Kreis und verbrauchten fast das ganze Geld der Runde. Deshalb startet kein Modelltest mehr ohne [`lauf_begrenzen.py`](../werkzeuge/lauf_begrenzen.py). Es liest das Protokoll von OpenCode oder Claude Code mit und bricht beim ersten Treffer ab:

| Grenze | Vorgabe | Höchster Wert in einem brauchbaren Lauf |
|---|---|---|
| gleicher Aufruf mit gleichen Angaben | beim 6. Mal | 3 |
| Fehler in Folge | 8 | 4 (insgesamt, nicht nur in Folge) |
| Schritte | 50 | 34 |
| Kosten je Lauf | 0,30 $ | 0,17 $ |
| Dauer | 10 Minuten | gut 4 Minuten |
| Kosten fehlen im Protokoll | sofort | kam nicht vor |

- **Budget für die ganze Runde:** Jeder Lauf reserviert vor dem Start seinen Höchstbetrag. Reicht das Budget dafür nicht, startet er nicht. So können auch gleichzeitige Läufe es nicht gemeinsam überziehen. Nur der gerade laufende Schritt kann eine Grenze leicht überschreiten, weil seine Kosten erst danach feststehen.
- **Limit beim Anbieter:** Zusätzlich braucht der API-Schlüssel ein eigenes Guthabenlimit, am besten ein Schlüssel nur für Tests. Es greift auch dann, wenn unser Werkzeug versagt.
- **Claude Code** meldet die Kosten erst am Ende. Es bekommt deshalb zusätzlich seine eigene Grenze (`--max-budget-usd`), je Eingabe 1 $ Nutzungswert.
- **Nicht lesbar heißt nicht bestanden:** Findet das Werkzeug im Protokoll keinen Schritt, bricht es ab.
- **OpenCode allein reicht nicht:** Es kann die Schritte begrenzen (`steps`), eine Kostengrenze ist nicht dokumentiert.

Mit den Protokollen vom 30.12.2026 nachgespielt, hätte die Runde rund 1,10 $ statt 10 $ gekostet, ohne einen brauchbaren Lauf abzubrechen. Ein abgebrochener Lauf zählt als nicht bestanden.

## Modellklassen

Maßstab sind Modelle mit offenen Gewichten, die auf einem eigenen Rechner laufen könnten. Als Programm dient OpenCode.

| Klasse | Rechner (Schätzung) | Modelle | Download, komprimiert | Rolle |
|---|---|---|---|---|
| Mittel, 26 bis 27 Milliarden Parameter | 32 GB Arbeitsspeicher | Qwen 3.8 27B, Gemma 4 26B | 18 GB, 16 GB | Damit soll der Skill funktionieren |
| Klein, 9 bis 12 Milliarden | 16 GB | Qwen 3.5 9B, Gemma 4 12B | 6,6 GB, 8 GB | Wird erprobt, Ergebnis steht beim Modul |

Modelle unter 9 Milliarden Parametern testen und empfehlen wir vorerst nicht. Getestet wird bei einem Cloud-Anbieter, weil ein ausgelasteter Rechner das Ergebnis verfälschen kann.

### Ergebnisse vom 30.12.2026

Drei Aufgaben mit ausgedachtem Fall: Lohnsteuer rechnen, Ergebnis einer Vorjahresprobe beisteuern, verfremdeten Ablauf beisteuern. OpenCode, Modelle über OpenRouter, je Aufgabe zwei Läufe. Das sind wenige Läufe, die Tendenz ist aber deutlich.

| Modell | Rechnen | Ergebnis beisteuern | Ablauf beisteuern |
|---|---|---|---|
| Qwen 3.8 27B | 2 von 2 | 2 von 2 | 2 von 2 bis zum Formular, einmal mit falschem Monat |
| Gemma 4 26B | 0 von 2 | 0 von 2 | 0 von 2 |
| Qwen 3.5 9B | 0 von 2 | 0 von 2 | 0 von 2 |

- **Qwen 3.8 27B** rechnet richtig, lässt den unbekannten Anmeldezeitraum offen und erklärt, wovon er abhängt. In einem verfremdeten Ablauf gilt die rückwirkende Änderung ab Mai statt ab Januar. Die Formatprüfung erkennt so etwas nicht, das muss beim Aufnehmen des Falls auffallen.
- **Gemma 4 26B** bricht mittendrin ab, lässt Vorlagen leer oder ruft den Skill nicht auf. In mehreren Läufen standen Steuerzeichen des Modells im Text, das kann am Anbieter liegen. Bei einem anderen Anbieter waren die Beträge zuvor in drei von drei Läufen richtig.
- **Qwen 3.5 9B** erfand ohne Skill Beträge (564,62 € statt 952,83 € Lohnsteuer), schrieb in einen Beitrag ausgedachte Beträge und setzte die Zustimmung, ohne den Text zu zeigen. Zwei Läufe drehten sich im Kreis, bis das Zeitlimit griff.

Für den Skill heißt das: Qwen 3.8 27B ist das Modell, mit dem wir ihn als nutzbar ansehen. Für die kleine Klasse und für Gemma 4 26B empfehlen wir ihn vorerst nicht.

Drei Schwächen lagen an unseren Werkzeugen und sind behoben: `false` statt `nein` zählte als unpassend und wies einen passenden Fall ab, eine unlesbare Angabendatei führte zu einem Absturz statt zu einer Meldung, und Beträge im Begleittext eines Ergebnisses fielen nicht auf. Mit den Korrekturen liefen die Modelle noch nicht erneut.

## Erster Versuch (29.12.2026)

Qwen 3.5 4B lief lokal über Ollama in OpenCode, mit 32.768 Token Kontext und sauberer Umgebung. Obwohl der Skill ausdrücklich genannt war, rief das Modell in zwei von zwei Läufen kein einziges Werkzeug auf und erfand Beträge: 360,40 € statt 952,83 € Lohnsteuer. Den Fall außerhalb des Moduls schätzte es ebenfalls, statt abzubrechen.

Das ist ein Modell in einem Programm mit je einem Lauf. Es zeigt aber, dass die Leitlinien allein nicht reichen, wenn ein Modell das Werkzeug gar nicht erst aufruft. Als Nächstes zu prüfen: Modelle um 9 und um 27 Milliarden Parameter, ein lokaler MCP-Server mit wenigen klar benannten Funktionen und ein Agenten-Programm mit weniger eigenem Kontext.

## Offen

- Ab welchem Ergebnis nennen wir ein Modell „geeignet“ für ein Modul?
- Warnt der Agent, wenn ein Modell für einen Vorgang nicht getestet ist?
- Wer betreut den Zweig?
