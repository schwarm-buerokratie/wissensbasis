# Konzept: Kleine und lokale Modelle

- **Stand:** 29.12.2026
- **Anlass:** Viele quelloffene Agenten-Programme arbeiten auch mit Modellen auf dem eigenen Rechner. Wer seine Daten nicht an einen Anbieter geben will, soll unsere Module damit nutzen können.
- **Bezug:** [Welche Daten sieht der Agent?](datenschutz-agent-und-akte.md) (Schutzstufe „lokal“), [Werkzeuge und Ansichten](werkzeuge-und-ansichten.md) (Arbeitsteilung), [Skills und Andocken](skills-und-andocken.md).
- **Status der Inhalte:** Auftakt für einen eigenen Arbeitszweig. Die Leitlinien sind Annahmen, gemessen ist erst ein sehr kleiner Versuch.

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

## Modellklassen

Maßstab sind Modelle mit offenen Gewichten, die auf einem eigenen Rechner laufen könnten. Als Programm dient OpenCode.

| Klasse | Rechner (Schätzung) | Modelle | Download, komprimiert | Rolle |
|---|---|---|---|---|
| Mittel, 26 bis 27 Milliarden Parameter | 32 GB Arbeitsspeicher | Qwen 3.8 27B, Gemma 4 26B | 18 GB, 16 GB | Damit soll der Skill funktionieren |
| Klein, 9 bis 12 Milliarden | 16 GB | Qwen 3.5 9B, Gemma 4 12B | 6,6 GB, 8 GB | Wird erprobt, Ergebnis steht beim Modul |

Modelle unter 9 Milliarden Parametern testen und empfehlen wir vorerst nicht. Getestet wird bei einem Cloud-Anbieter, weil ein ausgelasteter Rechner das Ergebnis verfälschen kann.

### Zwischenstand vom 30.12.2026

Drei Aufgaben mit ausgedachtem Fall: Lohnsteuer rechnen, Ergebnis einer Vorjahresprobe beisteuern, verfremdeten Ablauf beisteuern. Je Aufgabe ein vollständiger Lauf, das ist noch keine belastbare Aussage.

- **Qwen 3.8 27B:** alle drei Aufgaben bestanden.
- **Gemma 4 26B:** rechnet in drei von drei Läufen richtig, nimmt aber eine Lohnsteuer des Vorjahres von 0 an und nennt deshalb in zwei Läufen eine jährliche Anmeldung. Beim Beisteuern scheiterte es: Skill nicht geladen, Firmenname im Titel, genauer Tag im Text. Der Skill wurde danach angepasst, der erneute Test steht aus.
- **Qwen 3.5 9B:** noch kein verlässliches Ergebnis. Auf einem ausgelasteten Rechner kam ein Lauf nicht bis zur Rechnung und fragte nach schon genannten Angaben, der nächste wurde abgebrochen. Der Test wird in der Cloud wiederholt.

## Erster Versuch (29.12.2026)

Qwen 3.5 4B lief lokal über Ollama in OpenCode, mit 32.768 Token Kontext und sauberer Umgebung. Obwohl der Skill ausdrücklich genannt war, rief das Modell in zwei von zwei Läufen kein einziges Werkzeug auf und erfand Beträge: 360,40 € statt 952,83 € Lohnsteuer. Den Fall außerhalb des Moduls schätzte es ebenfalls, statt abzubrechen.

Das ist ein Modell in einem Programm mit je einem Lauf. Es zeigt aber, dass die Leitlinien allein nicht reichen, wenn ein Modell das Werkzeug gar nicht erst aufruft. Als Nächstes zu prüfen: Modelle um 9 und um 27 Milliarden Parameter, ein lokaler MCP-Server mit wenigen klar benannten Funktionen und ein Agenten-Programm mit weniger eigenem Kontext.

## Offen

- Ab welchem Ergebnis nennen wir ein Modell „geeignet“ für ein Modul?
- Warnt der Agent, wenn ein Modell für einen Vorgang nicht getestet ist?
- Wer betreut den Zweig?
