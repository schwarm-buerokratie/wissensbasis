# Konzept: Werkzeuge und Ansichten im Agentenbetrieb

- **Stand:** 25.12.2026
- **Anlass:** Beim Akten-Toolkit ([Entscheidung 0005](../entscheidungen/0005-akte-sichern.md)) stellte sich die Frage, wie eine Person Übersichten, Listen und Formulare sieht, wenn sie nur mit einem Agenten arbeitet und es keine eigene Anwendung gibt.
- **Bezug:** [Welche Daten sieht der Agent?](datenschutz-agent-und-akte.md) (Schutzstufen), [Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md) (Akte und Werkzeuge).
- **Status der Inhalte:** Entwurf zur Besprechung, nicht umgesetzt. Aussagen zu Fremdprodukten nicht geprüft.

## Kurz gesagt

Werkzeuge lesen die Akte, rechnen und bauen eine Ansicht für den Menschen. Der Agent ruft sie auf, bekommt eine knappe Rückmeldung ohne Personendaten und sagt der Person, wo die Ansicht liegt. Eine Ansicht ist eine eigenständige HTML-Datei in der Akte, die ohne Netz und ohne Server im Browser oder in der Vorschau des Agenten-Programms aufgeht. Formulare funktionieren genauso: Die Person tippt Werte in eine lokale Seite, das Werkzeug schreibt sie in die Akte, der Agent erfährt nur, ob alles vollständig ist. So arbeitet das Projekt am Anfang ohne eigene Anwendung, und die Ansichten sind später der Kern einer Oberfläche, falls eine gebraucht wird.

## Warum

| Ziel | Wie die Aufteilung hilft |
|---|---|
| Datensparsamkeit | Beträge, Namen, Kennnummern laufen durch das Werkzeug, nicht durch das Sprachmodell. Passt zur Schutzstufe „sparsam“. |
| Verlässlichkeit | Rechnen, Prüfen und Darstellen macht Code, der getestet ist. Das Modell muss keine Tabelle abschreiben und kann dabei keine Zahl verdrehen. |
| Kosten | Eine Ansicht mit zwölf Monaten Lohnkonto kostet das Modell ein paar Zeilen Rückmeldung statt tausender Token. |
| Kein Betrieb | Keine Web-Anwendung, kein Server, keine Anmeldung, nichts zu hosten. Wer das Repository hat, hat alles. |
| Spätere Oberfläche | Dieselben Werkzeuge und Ansichten lassen sich später in eine Anwendung einbetten, ohne die Logik neu zu schreiben. |

## Zwei Ebenen: Erfassen und Verarbeiten

Die Arbeitsteilung hängt davon ab, was gerade passiert.

| Ebene | Was passiert | Rolle des Sprachmodells | Datensparsamkeit |
|---|---|---|---|
| **Erfassen** | Die Person bringt Daten ein: erzählt, lädt einen Bescheid hoch, beantwortet Fragen. Die Daten müssen verstanden, eingeordnet und in die richtige Form gebracht werden, etwa beim Anlegen eines Beschäftigtenprofils. | groß: Freitext und Dokumente verstehen, nachfragen, Widersprüche erkennen, erklären, welche Angabe wofür gebraucht wird | nicht künstlich einschränken. Wer hier alles am Modell vorbeischleust, verliert genau den Nutzen, für den es da ist. Die Person wählt die Schutzstufe; einzelne Kennnummern lassen sich trotzdem am Modell vorbei eingeben (siehe Formulare). |
| **Verarbeiten** | Gespeicherte Daten werden in einem Ablauf geladen: Monat buchen, Anmeldung vorbereiten, prüfen, siegeln, sichern | klein: Werkzeug aufrufen, Rückmeldung deuten, nächsten Schritt erklären | hoch, und das kostet nichts. Werkzeuge lesen die Akte, der Agent bekommt nur Zustände und Pfade. |

Der Schwerpunkt dieses Konzepts liegt auf der zweiten Ebene. Bei der ersten sind Ansichten und Formulare ein Angebot, kein Ersatz für das Gespräch.

## Arbeitsteilung

| Wer | Macht | Macht nicht |
|---|---|---|
| **Person** | entscheidet, gibt Werte ein, liest Ansichten, sendet bei Behörden ab | Befehle auswendig kennen |
| **Agent** | führt durch den Vorgang, wählt das Werkzeug, erklärt, beantwortet Fragen, erkennt Lücken aus der Rückmeldung | Personendaten lesen, wenn die Schutzstufe es nicht vorsieht; Tabellen selbst bauen |
| **Werkzeug** | liest und schreibt die Akte, rechnet, prüft, siegelt, baut Ansichten und Formulare | entscheiden, wann etwas eingereicht wird |

Faustregel: Alles, was immer gleich abläuft und ein richtiges Ergebnis hat, gehört ins Werkzeug. Alles, was Abwägen, Erklären oder Nachfragen braucht, macht der Agent.

## Die Rückmeldung an den Agenten

Jedes Werkzeug gibt zwei Dinge aus: eine Ansicht für den Menschen und eine kurze Rückmeldung für den Agenten. Die Rückmeldung ist festgelegt und enthält keine Personendaten.

```text
OK   lohnkonto 2027: 3 Monate gebucht, Prüfsummenkette intakt
     Ansicht: /…/akte/ansichten/lohnkonto-2027.html
     Hinweis: Lohnsteuer-Anmeldung März fällig am 10.04.2027
```

Mit `--json` dasselbe maschinenlesbar, etwa `{"status": "ok", "monate": 3, "kette": "intakt", "ansicht": "…", "hinweise": […]}`. Erlaubt sind Zustände, Zählungen, Fristen, Feldnamen und Pfade. Nicht erlaubt sind Namen, Anschriften, Kennnummern, Geburtsdaten und Beträge. Bei einem Fehler nennt die Meldung das Feld und die Regel („`steuerklasse` fehlt in angaben/2027-03.yaml“), nicht den Wert. Das ist dieselbe Regel, die das Datenschutz-Konzept schon für Skripte aufstellt.

Bei der Schutzstufe „offen“ darf der Agent die Ansicht zusätzlich selbst lesen, etwa um eine Frage zu einem Betrag zu beantworten. Bei „sparsam“ liest er sie nicht, sondern fragt die Person.

## Ansichten

### Form

- **Eine HTML-Datei je Ansicht**, alles darin: Stile und Daten eingebettet, keine Schriften, Skripte oder Bilder aus dem Netz. Eine Seite, die eine Schrift von einem fremden Server lädt, verrät schon beim Öffnen, dass jemand sie liest.
- **Ablage in `ansichten/`** in der Akte. Ansichten lassen sich jederzeit neu erzeugen; sie stehen deshalb wie `notizen/` nicht im Git der Akte und nicht im gesicherten Bündel. Aufbewahrt werden die Daten, nicht ihre Darstellung.
- **Schlicht und druckbar.** Tabellen, Überschriften, Hinweiskästen. Eine Druckansicht ersetzt den Ausdruck für die Ablage. Lesbar mit Bildschirmleser, keine Information nur über Farbe.
- **Kopierknöpfe dort, wo Werte übertragen werden**, etwa bei der Ausfüllhilfe für Mein ELSTER: Feld für Feld kopieren statt abtippen.
- **Stand und Herkunft im Fuß:** erzeugt am, aus welcher Datei, mit welchem Commit des Werkzeugs.

### Wo sie erscheinen

| Umgebung | Wie die Ansicht aufgeht |
|---|---|
| jeder Rechner | Browser, per Klick auf den Pfad oder `open` (macOS), `xdg-open` (Linux) |
| Agenten-Programme mit Vorschau | Einige Programme zeigen HTML-Dateien direkt neben dem Chat an oder machen aus einem Pfad einen klickbaren Verweis. Der Agent gibt dafür den absoluten Pfad aus. |
| Artefakte oder geteilte Seiten | nur, wenn die Person es ausdrücklich will, denn dann liegt die Ansicht beim Anbieter |
| Werkzeugschnittstellen mit eigener Darstellung | Es gibt Ansätze, mit denen ein Werkzeug über das Model Context Protocol eine Oberfläche zurückgibt, die das Agenten-Programm anzeigt. Nicht geprüft; interessant für später, weil die Daten dann gar nicht erst im Chatverlauf landen müssten. |

Der kleinste gemeinsame Nenner ist die Datei im Browser. Sie ist das Mindestmaß, das jede Ansicht erfüllen muss. Ziel ist aber, dass die Ansicht direkt im Agenten-Programm erscheint, wo die Person ohnehin arbeitet. Welche Programme das wie können, wird eigens geprüft; die Ansicht selbst bleibt dieselbe Datei.

## Formulare

Formulare sind ein Weg, Personendaten in die Akte zu bringen, ohne sie in den Chat zu schreiben. Sie ergänzen das Gespräch beim Erfassen, sie ersetzen es nicht. Sinnvoll sind sie vor allem für einzelne Werte, die der Agent nicht verstehen muss: Steuer-ID, IBAN, Versicherungsnummer, Zugangsdaten.

Ein vierter Weg kommt oft schon vom Agenten-Programm selbst: Manche Programme haben eine Eingabe für Geheimnisse, etwa für Zugangsschlüssel, deren Wert an ein Werkzeug geht, ohne im Gespräch mit dem Modell zu landen. Wo es das gibt, ist es der einfachste Weg für einzelne Kennnummern. Welche Programme das wie anbieten, wird mit der Darstellung im Agenten-Programm zusammen geprüft.

Drei eigene Bauarten, von einfach nach bequem:

| Bauart | Ablauf | Für |
|---|---|---|
| **Vorlage zum Ausfüllen** | Werkzeug legt `angaben/…yaml` mit Platzhaltern und Erklärungen an, die Person füllt sie im Editor aus, `akte.py pruefen` meldet fehlende Felder | Leute, die Textdateien nicht scheuen. Heute schon so im Lohnmodul. |
| **HTML-Formular mit Download** | Werkzeug erzeugt eine Formularseite; „Speichern“ lädt die fertige YAML-Datei herunter, ein Befehl übernimmt sie in die Akte | ohne Server, funktioniert überall, ein Schritt Handarbeit |
| **Formular mit lokalem Empfänger** | `akte.py formular <name>` startet für die Dauer der Eingabe einen kleinen Server nur auf diesem Rechner (`127.0.0.1`), öffnet die Seite, schreibt die Eingaben direkt in die Akte und beendet sich | am bequemsten; braucht ein offenes Browserfenster und einen freien Port |

**Empfehlung: lokaler Empfänger als Standard, Download als Ausweichweg.** Eine Seite, die direkt aus einer Datei im Browser geöffnet wird, darf aus Sicherheitsgründen nichts auf die Festplatte schreiben. Die Eingaben müssen also auf einem von zwei Wegen in die Akte: Beim Download landet die Datei zuerst im Ordner „Downloads“, der bei manchen Rechnern in eine Cloud synchronisiert wird, und die Person muss sie mit einem zweiten Befehl übernehmen. Der lokale Empfänger schreibt direkt in die Akte, nichts liegt dazwischen. Er lauscht nur auf diesem Rechner, nur für die Dauer der Eingabe und nimmt nur Daten für genau dieses Formular an (zufälliges Einmal-Kennwort in der Adresse). Geht das nicht, etwa weil ein Port gesperrt ist, bleibt der Download.

**Empfehlung: die Formularbeschreibung steht in `fragen.md`.** Jede Frage ist dort schon ein strukturierter Block (`schwarm:frage` mit `id`, `typ`, `optionen`, `frage`, `erklaerung`, `nur_wenn`). Daraus lässt sich ein Formular erzeugen, ohne eine zweite Datei zu pflegen, die auseinanderlaufen könnte. Agent, Vorlage und Formular kommen so aus derselben Quelle. Ergänzt werden nur wenige Felder:

| Feld | Bedeutung |
|---|---|
| `sensibel: true` | Kennnummer, Geburtsdatum und Ähnliches: der Agent bietet die Eingabe am Modell vorbei an (Geheimnis-Eingabe des Programms, Formular oder Vorlage). Will die Person den Wert lieber im Gespräch nennen, darf sie das; je nach Schutzstufe weist der Agent einmal auf den Weg der Daten hin |
| `ziel` | wohin der Wert geschrieben wird, z. B. `angaben/stammdaten.yaml#steuer_id` |
| `muster` | Prüfregel, z. B. Steuer-ID mit elf Ziffern und Prüfziffer |
| `gruppe` | welche Fragen zusammen auf ein Formular gehören, z. B. `stammdaten` |

Prüfregeln laufen im Werkzeug, nicht nur im Browser.

## Beispiele aus dem Lohnmodul

| Befehl | Ansicht | Rückmeldung an den Agenten |
|---|---|---|
| `akte.py pruefen` | Prüfbericht: Siegel, Prüfsummenkette, fehlende Angaben, letzte Sicherung, je Punkt grün oder rot mit Erklärung | „OK, 2 Hinweise: Sicherung älter als 35 Tage; Übertragungsprotokoll Februar fehlt“ |
| `akte.py fristen` | Fristenübersicht: nächste Anmeldungen, Zahlungen, Jahresmeldungen, Aufbewahrung je Jahrgang mit „löschbar ab“ | nächste Frist mit Datum |
| `lohnbelege.py … --ansicht` | Lohnkonto des Jahres als Tabelle, Ausfüllhilfe mit Kopierknöpfen, Verdienstabrechnung zum Drucken | „März gebucht, Ausfüllhilfe unter …“ |
| `akte.py formular stammdaten` | Eingabe von Name, Anschrift, Steuer-ID, Steuerklasse | „Stammdaten vollständig, gültig ab 01.01.2027“ |

`akte.py pruefen` eignet sich als erstes Beispiel: klein, ohne Formular, nützlich in jedem Modul, und es zeigt das Muster aus Rückmeldung und Ansicht vollständig.

## Grenzen

- **Schutzstufen betreffen den Agenten, nicht die Person.** Was die Person sieht, zeigt immer die echten Werte, egal welche Stufe gewählt ist. Die Stufe regelt nur, was beim Agenten ankommt: bei „offen“ alles, bei „sparsam“ nur die Rückmeldung, bei „pseudonym“ die Rückmeldung und auf Wunsch eine maskierte Lesefassung (`akte.py zeigen`), in der Kennungen und Namen durch Platzhalter ersetzt sind. Eine Ansicht gibt es deshalb nur in einer Fassung, für den Menschen; was der Agent bekommt, ist ein eigener Kanal.
- **Je mehr das Werkzeug verbirgt, desto weniger kann der Agent helfen.** Fragt die Person „Warum ist die Lohnsteuer im März höher?“, braucht der Agent die Beträge. Die Schutzstufe entscheidet, ob er sie lesen darf; sonst erklärt er den Rechenweg allgemein und zeigt, wo in der Ansicht die Werte stehen.
- **Was die Person in den Chat schreibt, ist beim Modell.** Formulare helfen nur, wenn sie benutzt werden. Der Agent bietet sie an, wenn Kennnummern gefragt sind, statt nach dem Wert zu fragen.
- **Ansichten sind keine Belege.** Aufbewahrt werden die Daten und die erzeugten Belege nach Modul; eine Ansicht ist eine Darstellung davon.
- **Jede Ansicht ist Code, der gepflegt werden muss.** Darum nur dort, wo eine Tabelle oder ein Formular wirklich hilft, nicht für jede Ausgabe.

## Vorschlag für die Umsetzung

1. Rückmeldungsformat und Ablage `ansichten/` als Teil einer Entscheidung festhalten, zusammen mit den Befehlen des Akten-Toolkits.
2. Ein kleines gemeinsames Modul in `werkzeuge/` für HTML-Ansichten: Grundgerüst, Tabelle, Hinweis, Kopierknopf, Druckstil. Ohne Abhängigkeiten außer der Standardbibliothek.
3. `akte.py pruefen` mit Ansicht als erstes Beispiel bauen und am Lohnmodul erproben.
4. Danach `fristen`, dann die Ansichten im Lohnmodul, zuletzt Formulare.

## Besprochen am 25.12.2026

- **Darstellung:** Datei im Browser ist das Mindestmaß, Ziel ist die Anzeige direkt im Agenten-Programm.
- **Schutzstufen:** gelten für das, was an den Agenten geht, nicht für das, was der Person angezeigt wird. Ansichten zeigen immer echte Werte.
- **Zwei Ebenen:** Beim Erfassen wird das Sprachmodell nicht künstlich eingeschränkt, es soll verstehen, einordnen und nachfragen. Beim Verarbeiten gespeicherter Daten arbeiten Werkzeuge datensparsam.
- **Formulare:** Angebot für einzelne Werte, die das Modell nicht braucht. Geheimnis-Eingaben der Agenten-Programme zuerst nutzen. Für eigene Formulare Empfehlung lokaler Empfänger mit Download als Ausweichweg, Beschreibung in `fragen.md` (zur Bestätigung).

## Offene Fragen

- Welche Agenten-Programme können eine lokale HTML-Ansicht direkt anzeigen oder einen Wert am Modell vorbei abfragen, und wie spricht ein Werkzeug sie an (Pfad ausgeben, Vorschau-Schnittstelle, Geheimnis-Eingabe, Model Context Protocol)?
- Wie viel Formular-Logik (Bedingungen mit `nur_wenn`, Prüfungen) läuft im Browser, wie viel nur im Werkzeug?
