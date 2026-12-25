# Konzept: Welche Daten sieht der Agent?

- **Stand:** 25.12.2026
- **Anlass:** Lohnsteuer-Anmeldung der eigenen UG. Beim Bau fiel auf, dass Steuer-ID, Gehalt, Geburtsdatum und Anschrift durch den Agenten laufen und damit beim Anbieter des Sprachmodells landen.
- **Status der Inhalte:** recherchiert und diskutiert, nicht fachlich geprüft. Keine Rechtsberatung. Grundlage für eine spätere Entscheidung (geplant 0004, zusammen mit Begleitpflichten und Akten-Toolkit).

## Grundsatz: sensibilisieren, nicht erzwingen

Das Manifest sagt schon: „Wer seine Daten gar nicht aus der Hand geben will, nutzt einen eigenen Agenten mit lokalem Modell. Wohin Daten fließen, sagen wir offen.“ Dieses Konzept macht daraus eine Arbeitsweise.

- **Die Person entscheidet**, wie stark sie ihre Daten schützt und welche Daten an welchen Agenten oder Dienst gehen. Für einen einzelnen Schritt, einen Vorgang oder alles.
- **Das Projekt erzwingt nichts.** Wer ein Risiko kennt und es eingehen will, darf das. Kein Modul verweigert die Arbeit, weil jemand ein Cloud-Modell nutzt.
- **Das Projekt sorgt dafür, dass die Entscheidung informiert fällt.** Module sagen, welche Daten der Vorgang braucht, welche davon der Agent wirklich sehen muss und welche Optionen es gibt. Werkzeuge machen die datensparsame Variante so bequem wie möglich.

## Wohin Daten fließen

| Weg | Was dort ankommt |
|---|---|
| Anbieter des Sprachmodells | alles, was der Agent liest oder schreibt: Dateien, Ausgaben von Befehlen, Suchergebnisse, die eigene Nachricht der Person |
| Unteragenten | was ihnen im Auftrag mitgegeben wird, meist beim selben Anbieter |
| Externe Dienste, die ein Werkzeug aufruft | z. B. die Testschnittstelle des BMF-Steuerrechners. Im Lohnmodul nur mit ausgedachten Fällen |
| Websuche | die Suchbegriffe |
| Versionsarchiv mit Remote | alles in der Akte, wenn sie zu einem Anbieter gepusht wird |

Lokal bleibt, was nur Skripte verarbeiten und was der Agent nicht ausgibt.

## Schutzstufen zur Auswahl

Keine Rangfolge von gut nach schlecht, sondern Optionen. Sie lassen sich je Schritt mischen.

| Stufe | Was passiert | Aufwand für die Person | Restrisiko |
|---|---|---|---|
| **offen** | Agent mit Cloud-Modell liest die Akte wie jede andere Datei | keiner | Personendaten beim Modellanbieter, je nach Anbieter auch außerhalb der EU |
| **sparsam** | Skripte rechnen, füllen und prüfen lokal. Der Agent sieht Feldnamen, Prüfergebnisse, Pfade und Platzhalter, die Person trägt Werte selbst in die Eingabedatei ein | gering | was die Person in den Chat schreibt oder der Agent trotzdem liest |
| **pseudonym** | Der Agent liest die Akte nur über eine maskierte Lesefassung; Kennungen und Namen sind ersetzt, die Zuordnung bleibt lokal | gering, sobald das Werkzeug da ist | Beträge und Freitext, die das Werkzeug nicht erkennt |
| **lokal** | Ein lokales Modell übernimmt einzelne Schritte (z. B. Bescheide lesen) oder den ganzen Vorgang | Einrichtung, langsamer, schwächere Modelle | keins beim Modellanbieter; Sicherheit des eigenen Rechners |

Ein Modul fragt zu Beginn (neben dem Aktenort), welche Stufe die Person möchte, und hält das in `akte.yaml` fest, etwa `datenschutz: sparsam`. Der Agent richtet sich danach und sagt dazu, wo im Vorgang trotzdem Daten zu ihm kommen.

## Pseudonymisierung

Ersetzen von Kennungen durch Platzhalter vor dem Prompt, mit einer Zuordnungstabelle, die lokal in der Akte bleibt. Schreibt der Agent einen Text mit Platzhaltern, setzt ein lokaler Befehl die echten Werte wieder ein.

| Art der Angabe | Erkennung | Zuverlässigkeit |
|---|---|---|
| Steuer-ID, IBAN, Steuernummer, Versicherungsnummer | feste Muster, wie in `pruefen.py` | hoch |
| Geburtsdatum, Telefonnummer, E-Mail | Muster | hoch bis mittel (Datum ist nicht immer Geburtsdatum) |
| Namen, Anschriften in strukturierten Dateien (YAML) | über den Feldnamen | hoch |
| Namen, Anschriften in Freitext, gescannten Bescheiden | Erkennung benannter Entitäten, z. B. das freie Werkzeug Microsoft Presidio oder ein kleines lokales Modell | mittel, Fehlgriffe und Lücken sind normal |
| Beträge (Gehalt, Miete, Einkommen) | maskierbar, nimmt dem Agenten aber die Plausibilitätsprüfung | Zielkonflikt |

Grenzen, die das Werkzeug offen sagen muss:

- **Pseudonym ist nicht anonym.** Nach Art. 4 Nr. 5 DSGVO bleiben pseudonymisierte Daten personenbezogen, solange die Zuordnung existiert (Erwägungsgrund 26). Der Gewinn: Der Modellanbieter hat die Zuordnung nicht.
- **Kombinationen verraten.** Gehalt, Wohnort, Rechtsform und Gründungsjahr zusammen können eine Person erkennbar machen, auch ohne Namen.
- **Nichts ist vollständig.** Das Werkzeug zeigt an, was es ersetzt hat, und verspricht nicht, dass nichts durchrutscht.

## Rechtlicher Rahmen in Kürze

- **Privatpersonen** in eigenen Angelegenheiten fallen unter die Haushaltsausnahme (Art. 2 Abs. 2 lit. c DSGVO). Hier geht es um Vorsicht, nicht um Pflicht.
- **Unternehmen**, auch eine Ein-Personen-GmbH, sind Verantwortliche für die Daten ihrer Beschäftigten, auch wenn die beschäftigte Person die Gesellschafterin selbst ist. Setzen sie ein Cloud-Modell ein, ist der Anbieter in der Regel Auftragsverarbeiter (Art. 28 DSGVO, Vertrag nötig, bei großen Anbietern meist in den Geschäftsbedingungen). Bei Anbietern außerhalb der EU gelten die Regeln für Drittlandübermittlungen (Art. 44 ff. DSGVO).
- **Aufbewahren und Löschen** greifen ineinander: Gelöscht wird erst nach Ablauf gesetzlicher Aufbewahrungsfristen (Art. 17 Abs. 3 lit. b DSGVO), dann aber auch tatsächlich.

## Was das für Module heißt

1. **Abschnitt „Daten und Agent“** je Modul: welche Angaben der Vorgang braucht, welche nur Skripte verarbeiten und welche der Agent sehen muss, um zu helfen.
2. **Sparsam bauen, wo es nichts kostet.** Skripte geben Status, Prüfergebnisse und Pfade aus, keine Personendaten. Fehlermeldungen nennen Feldnamen, nicht Werte.
3. **Schutzstufe abfragen**, festhalten, beachten. Bei „offen“ einmal auf das Risiko hinweisen und dann ohne Ermahnungen arbeiten.

## Werkzeuge, die das Akten-Toolkit anbieten kann

| Werkzeug | Zweck | Stand |
|---|---|---|
| `akte.py zeigen <datei>` | maskierte Lesefassung für den Agenten, Zuordnung lokal | Idee |
| `akte.py einsetzen <datei>` | Platzhalter in einem Entwurf durch echte Werte ersetzen | Idee |
| Sperre für direktes Lesen im Aktenordner | z. B. Hook in Claude Code, nur auf Wunsch der Person | Idee, freiwillig |
| Anleitung lokale Modelle | welche Schritte ein lokales Modell gut kann, wie man es anbindet | Idee |

## Prüfung am Lohnmodul

Am eigenen Vorgang durchgesehen, welche Angaben in welchem Schritt beim Agenten ankommen (Ergebnis für den konkreten Fall in der Akte, allgemein hier):

| Schritt laut SKILL.md | Was der Agent sieht | Nötig? | Sparsame Variante |
|---|---|---|---|
| 1 Fall prüfen | Beteiligung, Stellung, Versicherung | ja, sonst keine Prüfung | Antworten ohne Namen genügen |
| 2 Vorbereitung | ob Zertifikat und ELStAM-Abruf da sind | ja | keine Personendaten nötig |
| 3 Angaben sammeln | Gehalt, Steuerklasse, PKV-Beitrag, Name, Anschrift, Geburtsdatum, Steuer-ID, Steuernummer | Steuermerkmale für die Plausibilität ja, Kennungen und Anschrift nein | Person trägt die Kennungen selbst in die Eingabedatei ein, der Agent prüft nur, ob Felder fehlen |
| 4 Rechnen | Ausgabe von `lohnsteuer.py`: Beträge und PAP-Eingaben | Beträge ja | unverändert |
| 5 Buchen | Pfade, Abbruchmeldungen mit Differenzbeträgen | ja | unverändert |
| 6 Übergeben | Ausfüllhilfe mit Steuernummer und Beträgen, Verdienstabrechnung mit Name, Anschrift, Steuer-ID | Beträge ja, Kopf der Abrechnung nein | Agent liest nur die Tabelle der Ausfüllhilfe oder die maskierte Fassung |
| Belege suchen | Inhalt von Bescheiden und Mitteilungen | teilweise | gezielt nach einem Wert suchen und nur diesen ausgeben, statt das Dokument zu lesen |

Befund: Bei diesem Vorgang braucht der Agent die Steuermerkmale und Beträge, um sinnvoll zu helfen, aber weder Steuer-ID noch Anschrift noch Geburtsdatum. Diese drei lassen sich mit kleinen Änderungen von ihm fernhalten, ohne dass die Hilfe schlechter wird.
