# Konzept: Skills und Andocken

- **Stand:** 29.12.2026
- **Anlass:** Wer einen eigenen Agenten hat, soll ihn einfach an das Projekt anbinden können. Zu Beginn ging das nur, indem man dieses Repository klonte.
- **Bezug:** [KONZEPT.md](../KONZEPT.md#schnittstellen) (Schnittstellen), [Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md) (Akte), [Entscheidung 0013](../entscheidungen/0013-echte-faelle-beisteuern.md) (echte Fälle), [Welche Daten sieht der Agent?](datenschutz-agent-und-akte.md) (Schutzstufen).
- **Status der Inhalte:** „Installation und Aktualität“ ist als Skill `schwarm` umgesetzt und seit dem 29.12.2026 als Testversion veröffentlicht ([INSTALLATION.md](../INSTALLATION.md)), „Erster Start“ erst zum Teil. Der Hinweistext zur Verantwortung ist ein Entwurf und nicht anwaltlich geprüft. Weitere Abschnitte folgen. Vom „Technischen Aufbau“ gibt es Stufe 1, den Skill-Ordner mit Skript. Aussagen zu Agenten-Programmen stammen aus deren Dokumentation (29.12.2026), soweit nicht unter „Ergebnisse des Prototyps“ anders vermerkt.

## Installation und Aktualität

### Kurz gesagt

Anwender installieren einen kleinen Skill in ihrem Agenten-Programm. Er lädt Module bei Bedarf in einer freigegebenen Version von GitHub und sieht regelmäßig nach, ob es Neues gibt. Contributors klonen das Repository.

### Anwender und Contributor

| | Anwender | Contributor |
|---|---|---|
| Will | den eigenen Vorgang erledigen, Rückmeldung geben, Fälle beisteuern | Module bauen oder ändern |
| Installiert | einen Skill-Ordner im eigenen Agenten-Programm | Klon oder Fork |
| Bekommt | Einstieg und die Module, die gebraucht werden | alles, dazu die Skills zum Bauen |
| Stand | freigegebene Version | aktueller Stand in Git |
| Braucht | Agenten-Programm und `uv`, für die Aktensicherung auch `git` und `age` | zusätzlich ein GitHub-Konto |

Rückmeldungen und Fallspenden gehören zum Anwender. Wer einen Stolperstein meldet, muss dafür nichts klonen. Contributor wird, wer Dateien im Repository ändert.

Die Skills zum Bauen liegen in den Projektordnern, die Agenten-Programme beim Öffnen des Repositorys selbst lesen. Im Skill für Anwender sind sie nicht enthalten.

### Was wo liegt

| Teil | Inhalt | Aktualisierung |
|---|---|---|
| **Skill `schwarm`** | Einstieg, Umgang mit Akte und Schutzstufe, Rückmeldung, Startskript | selten |
| **Von GitHub geladen** | Modulverzeichnis, Module, die dazugehörigen Rechner und Vorlagen | bei jeder Freigabe |
| **Beim Anwender** | Akte und geladene Versionen, getrennt voneinander | nur mit Zustimmung |

Die Rechner werden zusammen mit dem Modul geladen. Lägen sie im Skill, bräuchte jeder neue Programmablaufplan ein Update des Skills, und Regeln und Rechner könnten auseinanderlaufen. Am Grundsatz aus KONZEPT.md ändert das nichts: Module enthalten keinen ausführbaren Code, die Rechner gehören zum Kern und kommen im selben Paket.

### Nur freigegebene Versionen

Geladen wird die neueste freigegebene Version, nie der laufende Stand von `main`:

- **Nachvollziehbarkeit.** Dieselbe Abrechnung soll morgen nicht unbemerkt anders ausfallen. Die Akte hält fest, mit welcher Version gerechnet wurde.
- **Sicherheit.** Rechner sind Code, der neben den Gehaltsdaten der Person läuft. Ein fehlerhafter oder manipulierter Commit soll nicht sofort bei allen ankommen.
- **Halbfertiges** bleibt bei den Contributors.

Gibt es eine neue Version, erklärt der Agent, was sich geändert hat und ob es den Fall betrifft, und fragt, bevor er aktualisiert. Ist eine Version geladen, geht die Arbeit damit auch ohne Netz.

### Wann nachgesehen wird

Das Nachsehen ist fest im Startskript eingebaut und hängt nicht daran, dass der Agent daran denkt:

- zu Beginn jedes Vorgangs, auch bei einer bestehenden Akte,
- vor jedem Schritt, der zählt, beim Lohn vor dem Rechnen und Buchen eines Monats.

Liegt die letzte Prüfung weniger als einen Tag zurück, wird nichts abgerufen. Ein Agent läuft nur, wenn jemand ihn benutzt, deshalb zählt der Zeitpunkt des Rechnens und nicht ein fester Abstand. Wer will, lässt sich zusätzlich erinnern, wenn das eigene Programm geplante Aufgaben kann.

### Neue Version und Warnung

Eine neue Version gibt es erst, wenn jemand das Modul angepasst hat. Das Recht kann sich schon vorher ändern. Deshalb werden zwei Arten von Meldungen veröffentlicht:

| Meldung | Beispiel | Was der Agent tut |
|---|---|---|
| **Neue Version** | „Rechner für das neue Jahr ergänzt“ | erklärt die Änderung und fragt, ob er aktualisieren soll |
| **Warnung** | „Regel X ändert sich zum 1. Januar, Modul noch nicht angepasst“ | sagt es vor dem Rechnen, wenn es den Fall betrifft |

Warnungen sollen später die Wächter vorschlagen, bis dahin achtet die Modulpatin selbst auf Änderungen.

Jedes Modul nennt außerdem ein Datum, bis zu dem sein Rechtsstand geprüft ist. Liegt der Zeitraum des Vorgangs danach, weist der Agent darauf hin, auch ohne Netz. Klappt das Nachsehen nicht, arbeitet er mit der vorhandenen Version weiter und sagt, wann zuletzt nachgesehen wurde. Er warnt und fragt nach, er sperrt nicht.

### Wann eine neue Version erscheint

| Art | Nummer | Wann |
|---|---|---|
| **Korrektur** | 0.1.1, 0.1.2 | sofort, wenn ein Rechner falsch rechnet, eine Regel nicht stimmt, sich ein Gesetz oder Steuerwert ändert oder bei einem Sicherheitsproblem |
| **Funktionen** | 0.2.0, 0.3.0 | gebündelt, wenn ein Thema rund ist, ohne festen Takt |

Jede Version führt bei Anwendern zu einer Rückfrage, deshalb nicht für jede Kleinigkeit. Neue Funktionen liegen bis zur Veröffentlichung auf einem eigenen Branch. `main` passt so zur Anleitung, und eine Korrektur kann jederzeit ohne halbfertige Funktionen erscheinen.

### Wenig laden, wenig lesen

| Stufe | Was geladen wird | Wann |
|---|---|---|
| **1. Nachsehen** | Statusdatei mit Version, Rechtsstand und Kurzwarnungen je Modul, Ziel unter 2 KB | höchstens einmal am Tag |
| **2. Änderungen lesen** | kurze Änderungsliste des betroffenen Moduls | nur bei neuer Version |
| **3. Aktualisieren** | das Paket | nur nach Zustimmung |

- **Bedingter Abruf.** Hat sich die Statusdatei nicht geändert, antwortet der Server ohne Inhalt.
- **Einfache Datei statt GitHub-API.** Die API begrenzt Abrufe ohne Anmeldung je IP-Adresse, das wird in einem Büro mit gemeinsamem Anschluss schnell eng.
- **Größenordnung.** 10.000 Anwender mit täglichem Abruf von 2 KB ergeben rund 600 MB im Monat. Ein Paket von 3 MB für alle sind 30 GB. Gespart wird deshalb vor allem am Paket: Testfälle, Szenarien und Entwicklungsunterlagen bleiben draußen.
- **Klein anfangen.** Zuerst lädt das Skript ein Paket mit allen Modulen. Pakete je Modul kommen, wenn es mehrere Module gibt. Für die Person ändert sich dadurch nichts.

Der Agent liest die Statusdatei nicht. Das Skript vergleicht und gibt meist eine Zeile aus:

```text
OK   lohnsteuer-anmeldung 1.4.0 aktuell, geprüft heute
```

Warnungen filtert das Skript lokal anhand der Akte, mit Bedingungen wie `wann` in `luecken.md`. Ist unklar, ob eine Warnung zutrifft, wird sie gezeigt.

**Datenschutz.** Abgerufen werden nur öffentliche Dateien. Angaben aus der Akte werden nicht übertragen. GitHub sieht den Abruf mit IP-Adresse und, sobald es Pakete je Modul gibt, welches Modul geladen wird.

### Was sich dafür ändern muss

1. **Aktenort.** Der Standard ist heute `akten/` neben dem Repository. Aus einem geladenen Paket heraus läge die Akte damit neben Programmdateien und könnte bei einem Update oder beim Deinstallieren verloren gehen. Anwender wählen den Ort deshalb beim ersten Start.
2. **Version.** Akte und Belege halten den Stand heute als Git-Commit fest. Ein geladenes Paket braucht stattdessen eine Versionsnummer.
3. **Pfade.** Skills rufen `werkzeuge/...` relativ zum Repository auf. Das muss auch aus einem geladenen Paket heraus gehen.
4. **Freigabe.** Es braucht einen Ablauf, der Paket, Statusdatei und Änderungsliste erzeugt, und eine Regel, wer freigibt.

### Grenzen

Zum Start werden nur Agenten-Programme unterstützt, die Skripte lokal ausführen. In Chat-Anwendungen, die Skripte in der Cloud ausführen, läge die Akte nicht mehr nur bei der Person. Das sagen wir offen dazu.

### Offen

- Welche Freigaben verlangen die Agenten-Programme für Download, Start und Schreiben in die Akte?
- Eine Prüfsumme erkennt beschädigte Downloads, aber kein übernommenes GitHub-Konto. Brauchen wir Signaturen?
- Projekt-E-Mail für Menschen ohne GitHub-Konto: zurückgestellt (30.12.2026), siehe [Roadmap](../ROADMAP.md#später-wenn-das-projekt-wächst). Bis dahin setzt jeder Beitrag ein GitHub-Konto voraus.
- Wo liegt die Statusdatei, und wer gibt Versionen und Warnungen frei?

## Technischer Aufbau

### Ein Skill-Ordner als Kern

Das Projekt soll in vielen Agenten-Programmen laufen, zuerst in quelloffenen. Gemeinsam haben sie das Skill-Format (`SKILL.md`) und die Kommandozeile. Plugins hat jedes Programm in einem eigenen Format. Deshalb steht ein Skill-Ordner im Zentrum, Plugins sind später eine bequemere Verpackung desselben Ordners.

```text
schwarm/
  SKILL.md                 Einstieg und feste Regeln
  references/akte.md       Umgang mit Akte und Schutzstufe
  references/melden.md     Stolpersteine und Fehler melden
  references/fall.md       echte Fälle beisteuern
  scripts/schwarm.py       lädt Module, prüft Versionen, startet Werkzeuge
```

Alles Nötige liegt im Ordner selbst, weil Installer teils nur ihn kopieren. Er heißt wie der Skill, das verlangen manche Programme. `~/.agents/skills` und `~/.claude/skills` decken die meisten Programme ab. Geladene Pakete und Akte liegen außerhalb, so lässt sich das Agenten-Programm wechseln und dieselbe Akte weiternutzen.

### Befehle

Der Agent ruft `uv run <skill-ordner>/scripts/schwarm.py <befehl>` auf. Es läuft kein Server.

| Befehl (Arbeitsname) | Aufgabe | Stand |
|---|---|---|
| `finden` | Verzeichnis der Module mit Zielgruppe und Reifegrad | im Skill |
| `laden` | Modul in freigegebener Version holen | im Skill |
| `stand` | Version, Warnungen, Rechtsstand | im Skill |
| `regeln` | Regeln, offene Fragen und Lücken für diesen Fall | `regeln_fuer_fall.py` |
| `akte` | anlegen, finden, sichern | `akte.py`, `akte_sichern.py` |
| `rechnen` | rechnen und Belege erzeugen | Lohnwerkzeuge |
| `melden` | Meldung vorbereiten und auf Personendaten prüfen | im Skill ab 0.2.0 |
| `melden ergebnis`, `melden ablauf` | echten Fall beisteuern, Stufe 1 und 2 nach [0013](../entscheidungen/0013-echte-faelle-beisteuern.md) | im Skill ab 0.2.0 |

Welches Skript ein Befehl startet, steht in einer Datei im geladenen Paket. Neue Rechner brauchen so kein Update des Skills. Das Startskript nutzt nur die Standardbibliothek von Python. Ob `uv` da ist, prüft der Agent zuerst und hilft sonst bei der Einrichtung.

Die Module selbst werden nicht als Skills installiert. Der Agent liest `SKILL.md` des Moduls nach dem Laden, einzelne Regeln und Quellen nur bei Bedarf.

### Was fest vorgegeben ist

- Beträge kommen aus dem Rechner, nie vom Sprachmodell.
- Personendaten gehören in die Akte, nicht in Meldungen.
- Der Hinweis zur Verantwortung kommt vor dem Laden und vor der Übergabe.
- Unsicheres und bekannte Lücken werden benannt.
- **Eine Meldung sendet der Mensch ab.** Einige Agenten-Programme führen Befehle ohne Rückfrage aus. `melden` bereitet deshalb nur vor und öffnet das ausgefüllte Formular bei GitHub im Browser. Zugangsdaten für GitHub braucht das Skript nicht.

Wie der Agent fragt und erklärt, bleibt ihm überlassen.

### Ausbaustufen

| Stufe | Was dazukommt | Für wen |
|---|---|---|
| **1** | Skill-Ordner mit Skript | Programme mit Skills und Kommandozeile |
| **2** | lokaler MCP-Server mit denselben Funktionen | Desktop-Programme ohne Kommandozeile |
| **3** | MCP-Dienst nur für öffentliche Inhalte, ohne Rechnen mit echten Angaben | Web-Chats |

Die Logik steht in Python-Funktionen mit klaren Ein- und Ausgaben. Kommandozeile und MCP rufen nur diese Funktionen auf.

### Welche Programme zuerst

| Programm | Warum | Worauf zu achten ist |
|---|---|---|
| **OpenCode** | verbreitet, Terminal und Desktop, lokale Modelle | erlaubt vieles ohne Rückfrage |
| **Goose** | Desktop-App, auch ohne Terminal nutzbar, lokale Modelle | arbeitet standardmäßig ohne Rückfrage |
| **Mistral Vibe** | europäischer Anbieter, lokale Modelle | kleinere Verbreitung |
| **Codex CLI** | verbreitet, quelloffen, strengste Voreinstellung | Netz aus, Schreiben nur im Arbeitsordner |

Claude Code wird mitgetestet, ist aber nicht quelloffen. Danach folgen Cline, Kilo Code, Qwen Code, Pi und OpenHands. Andere Programme sind nicht ausgeschlossen, wir haben sie dann nur nicht geprüft.

### Testliste und Betriebssysteme

Als „getestet“ gilt nur, was jemand wirklich ausprobiert hat, mit Programm, Version, Betriebssystem, Datum und Ergebnis. Begonnen wird auf macOS. Windows und Linux kann die Community beisteuern, das ist ein guter Einstieg zum Mitmachen.

Einrichtungsprobleme auf Windows, etwa ein fehlendes `uv` oder ein Pfad, kann der Agent mit der Person meist selbst lösen. Was in unseren Skripten steckt, soll er nicht bei jeder Person neu umgehen müssen. Beim Durchsehen des Codes fielen auf:

- Viele Lese- und Schreibzugriffe nennen keine Zeichenkodierung. Mit älteren Python-Versionen können auf Windows Umlaute kaputtgehen.
- Es gibt keine `.gitattributes`. Git kann auf Windows Zeilenenden umschreiben, dann passen Prüfsummen abgelegter Quellen nicht mehr. Das trifft vor allem Contributors.
- `.claude/skills/modul-bauen` ist ein symbolischer Link, den Windows je nach Einstellung nicht anlegt.

Kleine und lokale Modelle sind ein eigener Arbeitszweig: [Kleine und lokale Modelle](kleine-modelle.md).

### Ergebnisse des Prototyps

Getestet am 29.12.2026 auf macOS mit zwei ausgedachten Fällen: einem, der passt (richtig sind 952,83 € Lohnsteuer), und einem mit Minijobberin, bei dem das Modul abbrechen muss. Es sind wenige Läufe je Programm, also Hinweise und keine Statistik.

| Programm und Modell | Skill von selbst genutzt | Skill ausdrücklich genannt |
|---|---|---|
| Claude Code 2.1.357, Sonnet | 2 von 2, beide richtig | nicht getestet |
| Codex CLI 0.180.0, gpt-6-luna ohne Reasoning | 0 von 6 | 5 von 5 richtig, zwei weitere Läufe wegen ausgefallener Testquelle ungültig |
| OpenCode 2.5.1, Qwen 3.8 27B (Cloud) | 1 von 4 | 2 von 2 richtig |
| OpenCode 2.5.1, Qwen 3.5 4B (lokal) | nicht getestet | 0 von 2, siehe [Kleine und lokale Modelle](kleine-modelle.md) |

Was funktioniert: Das Paket ist 507 KB groß, die Statusdatei 556 Bytes. Laden, tägliches Nachsehen, Arbeiten ohne Netz, Prüfsumme und Aktualisieren nach Zustimmung sind durch Tests abgedeckt.

Was wir gelernt haben:

- **Der Name muss fallen.** Außer Claude Code suchten die Programme meist lieber selbst im Netz und nannten dann falsche oder geschätzte Beträge. Die Anleitung für Anwender sagt deshalb: „Nutze die Schwarm-Bürokratie“.
- **Wichtiges gehört in die Ausgabe des Skripts, nicht nur in die Anleitung.** Codex rechnete einmal vor der Fallprüfung und ließ den Hinweis zur Verantwortung weg. Seit das Skript beides selbst ausgibt, kam im nächsten Lauf beides richtig.
- **Agenten forschen nach, wenn etwas scheitert.** Ohne erreichbare Quelle durchsuchte OpenCode Ordner und Prozesse und bekam dabei Zugangsdaten aus der Umgebung zu sehen. Fehlermeldungen sagen jetzt, dass der Agent aufhören und fragen soll. Das ist eine Bitte, keine Sperre. Anwender sollten wissen, dass ein Agent ohne Rückfragen mehr sieht als die Akte.
- **Tests laufen mit leerer Umgebung und eigenem Home-Ordner.**

Offen bleiben die Freigaben in Codex bei strenger Voreinstellung im Einzelnen, Goose, Mistral Vibe, die Vorbereitung von Meldungen und die Filterung von Warnungen nach Fall.

## Erster Start und Entscheidungen des Anwenders

### Leitgedanke

Jede Entscheidung kommt erst dann, wenn sie Folgen hat, immer mit einer Empfehlung. Beim Installieren selbst wird nichts gefragt.

### Die Geschichte von Mira

Mira ist ausgedacht. Sie hat eine UG, ist alleinige Gesellschafterin und Geschäftsführerin und bekommt als Einzige Lohn. Bisher rechnet ein Steuerbüro ab.

| Schritt | Was passiert | Was Mira entscheidet |
|---|---|---|
| **1. Einstieg** | Mira schreibt: „Ich will meine Lohnsteuer selbst anmelden.“ Der Agent nennt das passende Modul, seinen Reifegrad und wer wofür verantwortlich ist (siehe unten). | Modul laden? |
| **2. Passt der Fall?** | Der Agent sagt, dass alles im Chat beim Anbieter des Sprachmodells ankommt und er noch keine Namen oder Nummern braucht. Dann stellt er die Fragen aus „Passt der Fall?“. | nichts, sie antwortet nur |
| **3. Akte anlegen** | Der Fall passt, erst jetzt gibt es etwas zu speichern. Die Antworten aus Schritt 2 werden übernommen. | Speicherort und Schutzstufe |
| **4. Vorjahresprobe** | Der Agent bietet an, alte Abrechnungen lokal nachzurechnen. | Probe machen? |
| **5. Erster Beitrag** | Die Probe stimmt. Der Agent fragt, ob das Ergebnis ohne Beträge ins Projekt zurückfließen darf. | Teilen? (mit GitHub-Konto) |
| **6. Erster Monat** | Angaben sammeln, rechnen, Werte prüfen. Mira überträgt sie selbst in Mein ELSTER. | Stimmen die Werte? Absenden |
| **7. Sichern** | In der Akte liegen jetzt Belege, die aufbewahrt werden müssen. | Sicherungsort |
| **8. Folgemonate** | Der Agent erkennt die Akte wieder und fragt nur nach Änderungen. | nur bei Änderungen oder neuer Version |

Passt der Fall in Schritt 2 nicht, endet es dort, ohne Akte und ohne Einrichtung.

### Speicherort

Der Agent schlägt einen konkreten Ordner vor, die Person bestätigt oder nennt einen anderen. Wird der Ordner mit einer Cloud abgeglichen, sagt er das dazu. Der Ort gilt danach für alle weiteren Akten.

### Schutzstufe

Zum Start stehen zwei Stufen zur Wahl. Für „pseudonym“ und „lokal“ fehlen noch die Werkzeuge.

- **Sparsam (empfohlen):** Steuer-ID, Anschrift und Geburtsdatum trägt die Person selbst in eine Datei ein. Gehalt und Steuermerkmale sieht der Agent, sonst kann er kaum helfen.
- **Offen:** Der Agent darf alles in der Akte lesen. Das ist bequemer, dafür gehen mehr Daten an den Anbieter.

Die Stufe lässt sich jederzeit ändern. Was schon beim Anbieter liegt, holt ein Wechsel nicht zurück.

### Beitragen bei Anlass

Am Anfang fragt der Agent nicht nach Beiträgen. Die Person weiß dann noch nicht, was sie beitragen könnte und ob ihr das Modul hilft.

| Anlass | Angebot |
|---|---|
| etwas hakt oder ist unverständlich | Stolperstein melden |
| eine Abweichung lässt sich nicht erklären | Fehler mit ausgedachten Werten nachbauen und melden |
| die Vorjahresprobe ist fertig | Ergebnis ohne Beträge teilen |
| der erste Monat ist abgegeben | kurzer Erfahrungsbericht |
| der Fall ist selten und fehlt im Katalog | verfremdeten Ablauf spenden |

Die Person sieht jedes Mal den vollständigen Text, bevor etwas rausgeht. Eine Zustimmung gilt nur für diesen einen Beitrag. Sagt sie „frag mich nicht mehr“, merkt sich das die Akte.

### Wer wofür verantwortlich ist

Die Regelung steht im [README](../README.md#was-wir-zusagen-und-was-nicht). Wer nur den Skill benutzt, liest sie dort kaum. Deshalb sagt der Agent sie im Ablauf, kurz und an den Stellen, an denen sie zählt:

| Wann | Was der Agent sagt |
|---|---|
| **Vor dem Laden eines Moduls** (Schritt 1) | den Text unten, mit Link auf die vollständige Regelung |
| **Vor jeder Übergabe** (Schritt 6) | einen Satz zum konkreten Ergebnis: was die Person prüfen soll, was ungeprüft oder Auslegung ist, und dass sie entscheidet und absendet |
| **In erzeugten Ausfüllhilfen** | eine Zeile im Abschnitt „Herkunft“: Vorbereitungshilfe, vor dem Absenden selbst prüfen |

Entwurf für den Text vor dem Laden:

> Die Schwarm-Bürokratie ist ein freies Open-Source-Projekt. Ich arbeite dir zu: Ich erkläre, rechne und bereite vor. Du prüfst die Ergebnisse, entscheidest und reichst selbst ein. Die Verantwortung für das, was du abgibst, liegt bei dir. Das Projekt sagt nicht zu, dass jedes Ergebnis richtig und aktuell ist, und ersetzt keine Steuer- oder Rechtsberatung. Was das für Gewährleistung und Haftung heißt, steht hier: [Link].

Lädt die Person danach das Modul, genügt das. Die Akte hält beim Anlegen fest, wann der Hinweis in welcher Fassung gezeigt wurde. Vollständig wiederholt wird er nur, wenn sich der Text ändert oder ein neues Modul dazukommt. Ein Hinweis, der jeden Monat gleich erscheint, wird nicht mehr gelesen.

Zwei Formulierungen vermeidet der Text bewusst:

- **„Gemeinnützig“** erst, wenn es einen anerkannten Träger gibt. Bis dahin „freies Open-Source-Projekt“.
- **„Jede Gewährleistung und Haftung ist ausgeschlossen“** trägt nach deutschem Recht voraussichtlich nicht ([Open-Source-Werkzeuge und Haftung](open-source-werkzeuge-und-haftung.md)). Der Text sagt, was das Projekt nicht zusagt, und verweist für die Haftung auf die Regelung im README.

Der Hinweis ersetzt keine Sorgfalt: Bekannte Lücken und Auslegungen nennt der Agent weiterhin dort, wo sie den Fall betreffen ([Entscheidung 0006](../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)).

### Was sich dafür ändern muss

1. [Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md), `AGENTS.md` und der Modul-Skill verlangen die Akte vor der ersten Frage. Künftig entsteht sie nach der Fallprüfung.
2. `akte.yaml` bekommt Felder für die Schutzstufe, den gezeigten Hinweis und den Wunsch, nicht nach Beiträgen gefragt zu werden.
3. Der Hinweistext und die Regelung im README gehen zusammen in die anwaltliche Prüfung.

## Noch zu besprechen

- Skills für den Bau und die Prüfung von Modulen
