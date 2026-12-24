# Konzept

*Wie die Schwarm-Bürokratie funktioniert. Stand: Entwurf, November 2026. Vieles hier wird sich beim Bauen noch ändern.*

## Die Grundidee

Hinter jedem Verwaltungsvorgang stehen Regeln: Wen betrifft er, was steht zu oder ist zu tun, bis wann, mit welchem Nachweis, auf welcher Rechtsgrundlage. Liegt dieses Wissen offen und maschinenlesbar vor, kann ein KI-Agent verlässlich zuarbeiten: erklären, rechnen, prüfen und vorausfüllen. Die Person entscheidet und reicht selbst ein.

Wir bauen keinen KI-Agenten. Wir bauen das offene Format, die Wissensbasis und die Werkzeuge, die vorhandene Agenten nutzen, unabhängig vom Modell.

```text
  Menschen ── fragen ──► eigener Agent oder Chat-Anwendung (europäisch, lokal, andere)
                                       │
                          Einstiegsdokument · Skill · MCP-Server
                                       │
                  ┌────────────── Schwarm-Bürokratie ───────────────┐
                  │ Verzeichnis · Module · Profil · Prüfregeln ·     │
                  │ Formulare · Rückmeldung                          │
                  └──┬─────────┬─────────┬──────────┬────────────┬──┘
                   FIM/LeiKa  Gesetze   PVOG      GETTSIM     Formulare
                                        (Stelle)  (Rechnen)   Bund, Länder
```

Bündeln allein reicht nicht. Den Wert machen drei Dinge: Kuratierung mit Herkunft und Reifegrad, gemeinsame Bausteine über alle Vorgänge und die Pflege aus echten Rückmeldungen.

## Drei Schichten

Bürokratie besteht aus Tausenden Inseln, die Arbeit darauf ist fast immer dieselbe.

| Schicht | Inhalt | Wer pflegt |
|---|---|---|
| Kern | Formulare verstehen und füllen, Dokumente auswerten, mit GETTSIM rechnen, Rechtstexte mit Fassung, Prüfregeln ausführen, Bescheide erklären | Kernteam, Code |
| Gemeinsame Bausteine | Profil (Haushalt, Wohnung, Einkommen, Unternehmen), Begriffe je Gesetz, Nachweise, Fristen | Kernteam mit Fachleuten |
| Module | was einen bestimmten Vorgang ausmacht, mit Verweisen auf alles andere | Community |

Ein Beispiel für die gemeinsamen Bausteine: „Einkommen“ beim Wohngeld ist nicht dasselbe wie „Einkommen“ beim Elterngeld. Solche Begriffe werden einmal sauber beschrieben und dann von allen Modulen genutzt.

Neben den drei Schichten gibt es die **Fallakte**: den konkreten Vorgang einer Person mit ihren Angaben, Bescheiden und Belegen. Sie liegt nie im Repository, sondern bei der Person, empfohlen in einem Ordner `akten/` neben dem Repository. Das Modul gibt vor, wie die Akte aufgebaut ist, und der Agent legt sie an, bevor er die erste Frage stellt. Ins Modul fließt aus einer Akte nur, was verallgemeinert und anonymisiert ist ([Entscheidung 0003](entscheidungen/0003-modul-und-fallakte.md)).

## Was ein Modul ist

Ein Modul ist ein versionierter Ordner mit Markdown-Dateien:

- Überblick in einfacher Sprache
- Ausschlussfragen: Passt der Fall überhaupt?
- Fragen und Felder mit Erklärung und Abhängigkeiten
- Regeln mit Testfällen
- Quellen mit Fassung
- Formularzuordnung je Variante, etwa je Bundesland
- Nachweise und Fristen
- Erfahrungen und Stolpersteine
- ein Skill, der dem Agenten Ablauf und Grenzen beschreibt

Blöcke mit festem Schema machen Bedingungen und Felder prüfbar. Module enthalten keinen ausführbaren Code. Regeln sind deklarativ beschrieben, ausgeführt werden sie vom Kern. So kann ein Modul auf dem Rechner der Nutzenden nichts anrichten, und später lassen sich auch Module aus anderen Repositories sicher einbinden.

## Was ein Modul dem Agenten gibt

| Schritt | Was das Modul liefert |
|---|---|
| 1 Passt der Fall? | Ausschlussfragen, Vorrang zwischen Leistungen, grobe Schätzung |
| 2 Angaben sammeln | Fragen mit Abhängigkeiten, Erklärung in einfacher Sprache, Übernahme aus Profil und Vorjahr |
| 3 Belege auswerten | welcher Nachweis welchen Wert enthält |
| 4 Prüfen | Regeln in vier Schichten: Form, Vollständigkeit, Plausibilität, Ergebnis |
| 5 Vorausfüllen | Zuordnung zu den Feldern des amtlichen Formulars, PDF-Erzeugung |
| 6 Übergeben | Prüfliste, fehlende Nachweise, zuständige Stelle, Fristen |

Entscheiden, unterschreiben und einreichen tut die Person selbst.

## Reifegrade

Damit Agenten vom ersten Tag an zu jedem Vorgang etwas sagen können und trotzdem klar ist, wie belastbar die Auskunft ist:

| Grad | Inhalt | Entsteht durch |
|---|---|---|
| 0 Verzeichnis | Beschreibung, Rechtsgrundlage, zuständige Stelle, amtliches Formular | automatisch aus Verwaltungsdaten |
| 1 Entwurf | Fragen, Felder, Stolpersteine | Aufbereitung, von einem Menschen geprüft |
| 2 Geprüft | Regeln mit Testfällen, Formularausgabe, Modulpatin, mindestens ein echter Vorgang damit vorbereitet | Community |
| 3 Erprobt | mindestens ein Vorgang vollständig durchlaufen, bis zum Bescheid oder zur Bestätigung, Rückmeldungen eingearbeitet | Nutzende und Beratungsstellen |

Unabhängig vom Reifegrad trägt ein Modul das Kennzeichen „fachlich begleitet“, wenn Fachleute aus Beratung, Verband oder Verwaltung es mit bewerten. Am Anfang ist das erwünscht, aber keine Voraussetzung. Agenten sagen den Menschen, auf welchem Reifegrad ein Modul steht und ob es fachlich begleitet ist.

## Schnittstellen

- **Einstiegsdokument** (`AGENTS.md`, `llms.txt`): erklärt einem Agenten, wie er mit den Modulen arbeitet.
- **Skill:** die Module als Dateien für den eigenen Agenten, auch ohne Netz.
- **MCP-Server** über das offene Model Context Protocol, mit wenigen allgemeinen Werkzeugen, etwa `find_procedure`, `get_module`, `calculate`, `check`, `fill_form`, `submit_feedback`. Läuft lokal und als Dienst in der EU, ohne Personendaten zu speichern.

## Pflege: die eigentliche Aufgabe

Offene Projekte in diesem Bereich scheitern selten am Bauen, häufiger an der Pflege. Gesetze und Formulare ändern sich ständig. Darum ist Pflege von Anfang an Teil der Architektur:

- **Wächter** prüfen Gesetze und Formulare auf Änderungen und schlagen Anpassungen vor.
- **Patenschaften:** Jedes Modul hat genau eine Modulpatin oder einen Modulpaten, möglichst mit Fachbegleitung aus einer Beratungsstelle an der Seite. Die Patenschaft hat Pflichten, darunter einen Zeitplan und regelmäßige Lebenszeichen. Steht ein Modul im Bau 60 Tage still, wird es wieder frei ([MODULWEG.md](MODULWEG.md)).
- **Rückkanal:** Nach einem Vorgang kann der Agent mit Zustimmung der Person einen Erfahrungsbericht ohne Personendaten schicken: was gut lief, wo es hakte. Die Person sieht den Bericht vor dem Senden. Ein Agent bündelt gleiche Meldungen, sie landen als Aufgabe beim Modul.
- **Vorprüfung:** Tests und ein Prüf-Agent prüfen Beiträge vor, freigeben dürfen nur Menschen.
- **Verwaiste Module werden sichtbar:** Reagiert niemand auf eine Änderung, bekommt das Modul den Hinweis „ohne Pflege“ und fällt später im Reifegrad zurück.

## Andocken an Bestehendes

| Grundlage | Wofür |
|---|---|
| GETTSIM | Berechnung von Elterngeld, Wohngeld, Kinderzuschlag und mehr |
| FIM und LeiKa | Leistungsbeschreibungen und Antragsfelder der Verwaltung |
| PVOG | zuständige Stelle je Gemeinde |
| gesetze-im-internet.de, NeuRIS | Rechtstexte mit Fassung |
| offene PDF-Bibliotheken | amtliche Formulare ausfüllen |
| Beyond Forms (CityLAB Berlin) | Formularverständnis und Ausfüllen, als Ergänzung |
| FörderFunke | Prüfung von Ansprüchen, als Ergänzung |

Lücken und Fehler, die wir in diesen Grundlagen finden, melden wir dort und tragen Korrekturen bei.

## Was es schon gibt und was fehlt

| Vorhandenes | Was dort fehlt |
|---|---|
| FIM, LeiKa, PVOG | Stammdaten für die Verwaltung, keine Sprache für Menschen, keine Rechenregeln, keine Plausibilität |
| GETTSIM, OpenFisca | Rechnen für die Forschung, kein Formular, kein Einzelfall |
| Online-Anträge einzelner Leistungen | je Vorgang eine eigene Oberfläche, nicht von Agenten nutzbar, keine gemeinsamen Bausteine |
| Beyond Forms | starke Formularwerkzeuge, wir ergänzen offene, gepflegte Regeln und Module über viele Vorgänge |
| einzelne Gesetzes- oder Rechner-Server für Agenten | Texte oder einzelne Rechner, keine geprüften Vorgänge, keine Pflege |
| kommerzielle Steuer- und Antragssoftware | geschlossen, auf einzelne Bereiche beschränkt |

## Grenzen

- Wir leisten keine Rechts- oder Steuerberatung. Module beschreiben Regeln und verweisen bei Sonderfällen an Beratungsstellen.
- Wir reichen nichts ein und automatisieren keine Behördenportale. Das tut die Person selbst.
- Die Einkommensteuererklärung gehört vorerst nicht dazu.

## Lizenzen

- **Code** (Kern, Server, Werkzeuge): AGPL-3.0. GETTSIM steht unter derselben Lizenz, und wer den Dienst verändert betreibt, soll seine Verbesserungen teilen.
- **Module und Texte**: CC BY 4.0. Sie sollen so frei wie möglich nutzbar sein, auch für die Verwaltung und für andere Anwendungen.
