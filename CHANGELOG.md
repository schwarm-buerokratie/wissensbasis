# Changelog

Wesentliche Änderungen an Vision, Konzept und Werten werden hier festgehalten.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).

## [Unveröffentlicht]

### Hinzugefügt

- Änderungsanzeige der Lohnwerkzeuge: `lohnangaben.py --aenderungen` nennt ohne Beträge, was sich gegenüber dem Vormonat ändert (neuer Stand mit Feldnamen, Abweichung und ihr Ende, ELStAM-Abruf, sonstiger Bezug, neues Kalenderjahr mit PAP), dazu die fälligen Unterlagen aus `unterlagen.md` (`faellig_monat`, `nur_wenn`) und die erwartete Tantieme. Routinemonate zeigen „keine“. `lohnbelege.py` bucht einen geänderten Monat erst mit `--aenderungen-bestaetigt`. 6 neue Tests.
- Unterlagen (Entscheidung 0011): neuer Blocktyp `schwarm:unterlage` mit Personenkreis, Zuführung (Person, persönlicher Abruf, offen), Takt, Verweisen und Erfahrung. Das Lohnmodul listet in `unterlagen.md` 20 Unterlagen für Geschäftsführer und andere Beschäftigte, 11 davon mit Erfahrung aus einem echten Fall, und der Agent fragt nach Takt danach. `pruefen.py` prüft den Typ und meldet nicht gelesene Blöcke; das deckte einen fehlenden Codezaun in `fristen-nachweise.md` auf, durch den ein Nachweis nie gelesen wurde.
- Angaben mit Gültigkeit (Entscheidung 0010, [`werkzeuge/lohnangaben.py`](werkzeuge/lohnangaben.py)): Die Lohnakte führt `angaben/stammdaten.yaml` als Liste von Ständen mit `ab` und `beleg`, die Monatsdatei nur noch Zahltag, sonstigen Bezug, ELStAM-Abruf und einmalige Abweichungen. Die Werkzeuge führen beides zusammen, legen die verwendeten Angaben mit Herkunft je Feld neben die Belege, leiten für einen sonstigen Bezug Jahresarbeitslohn und bisherige sonstige Bezüge aus Lohnjournal und Ständen ab, melden gebuchte Monate, die nach einer rückwirkenden Änderung nicht mehr stimmen, und prüfen die Weichen mit den Antworten unter `fall`. Flache Monatsdateien funktionieren weiter. Fragen tragen `ebene`, `kv_zuschuss_monat` heißt wie im Rechner `steuerpflichtiger_kv_zuschuss_monat`. 20 neue Tests.
- `akte.py siegeln`, `sichern`, `pruefen` und `wiederherstellen` (Entscheidung 0005, [`werkzeuge/akte_sichern.py`](werkzeuge/akte_sichern.py)): Siegel über `belege/` und Verfahrensdokumentation, verschlüsseltes Bündel mit Zeitstempel nach RFC 3161, Upload an Ordner oder S3 mit Object Lock nur ohne Überschreiben, Prüfung gegen Prüfwert und `VersionId`. Test-Ziele nehmen nur Akten mit `testakte: true`, produktive nie. Ein Lauf ohne neue Belege lädt nichts hoch. Erprobt mit einer Testakte gegen einen Test-Bucket und einen Ordner, 11 neue Tests.
- Tantieme im Lohnmodul: Frage `tantieme`, Regeln zum Zufluss bei Fälligkeit (beherrschender Gesellschafter, BFH VI R 44/17, VI R 3/19, VI R 20/22; ohne Ausweis im festgestellten Abschluss erst bei Zahlung, BMF-Schreiben von 2014 am 11.05.2026 aufgehoben), zur Abrechnung als sonstiger Bezug im Zuflussmonat und zum Ablauf über zwei Jahre, mit zwei Begründungen, Lücken zur Körperschaftsteuer und zum noch ungeprüften Rechenweg, vier Stolpersteinen und einem Testfall. Lücke `tantieme-verzicht`: ob ein Verzicht vor Ende des Geschäftsjahres ohne Zufluss bleibt, ist nicht belegt. Der Rechner nimmt `sonstiger_bezug` (Bezeichnung, Betrag, optional Jahresarbeitslohn) und rechnet ihn nach dem PAP mit SONSTB und JRE4; zwei Rechenfälle stimmen mit der BMF-Testschnittstelle überein. Lohnkonto, Verdienstabrechnung und DLS-Export führen die Tantieme als Lohnart 1200 (Steuerschlüssel 3). Wortlaut der BFH-Urteile noch nicht abgelegt, die Seite war im Wartungsmodus.
- Entscheidung 0009 „Akte und Betriebsunterlagen verbinden“: Abschnitt `betrieb:` in `akte.yaml` nennt Unterlagen außerhalb der Akte, die den Fall berühren. Der Agent liest sie zu Beginn und schreibt jede Angabe an ihrem Ort. Aktenvorlagen, Modul-Skill, Skill `modul-bauen` und `AGENTS.md` angepasst.

- Relevante Regeln finden umgesetzt (Entscheidung 0008): `werkzeuge/regeln_fuer_fall.py module/<id> <angaben>.yaml` wertet die Regeln dreiwertig aus und zeigt Weichen, zutreffende und offene Regeln, die nächste Frage und die Lücken, ohne Beträge; endet eine Weiche mit nein, Exit-Code 3. `pruefen.py` prüft Weichen (`wenn_nein`, nicht `vermutet`, Testfälle mit ja und nein, ab Reifegrad 2 geprüft). Die Lesefassung zeigt Weichen oben mit eigenem Abzeichen. Im Lohnmodul sind `beherrschend` und `modul_passt` Weichen, Vorlage und Skill `modul-bauen` nachgezogen.
- Entscheidung 0008 „Relevante Regeln finden“: Relevanz folgt aus den Bedingungen statt aus einer Priorität, dreiwertige Auswahl (trifft zu, trifft nicht zu, offen), Feld `rolle: weiche` mit strengeren Prüfungen, Lesereihenfolge Katalog, Weichen, Regeln im Zweig, Lücken, geplantes Werkzeug `regeln_fuer_fall.py`, Häufigkeit aus der Abdeckung gemessen, Teilen statt Wachsen.
- Erste menschliche Prüfung im Lohnmodul: Der Modulpate hat am 26.12.2026 alle zehn Regeln und fünf Begründungen in der Lesefassung gegen den abgelegten Wortlaut gelesen und keinen Fehler gefunden. Vermerkt unter `geprueft` je Quelle mit Schnappschuss-Hash, die Belege nennen das im Herkunftsvermerk. Was unter `offen` steht, bleibt offen.
- Lesefassung für Menschen: `werkzeuge/lesefassung.py module/<id>` erzeugt aus Regeln, Begründungen und Quellen eine HTML-Datei. Jede Regel in Worten mit Status und ihrer Grundlage in derselben Karte: bei belegten Regeln die Zitate, bei ausgelegten die Begründung als nummerierte Kette mit „Offen“ hervorgehoben. Zu jedem Zitat die markierte Stelle im abgelegten Wortlaut, Fassung und Abruf, sichtbar auch nicht eingearbeitete Änderungen; IDs und Hashes eingeklappt. Die Datei wird erzeugt und nicht eingecheckt. Regeln dürfen dafür einen `titel` tragen, das Lohnmodul hat ihn bei sieben Regeln.
- Herkunft umgesetzt (Entscheidung 0006): `pruefen.py` prüft Status, Begründungen, Belege mit Zitat gegen den abgelegten Wortlaut, Quellen mit fester Fassung und Prüfvermerke, fehlende Angaben als Hinweise. Neues Werkzeug `quelle_sichern.py` legt den Wortlaut von Gesetzen, BMF-Schreiben und Urteilen ab. Lohnmodul umgestellt: fünf Regeln belegt, fünf ausgelegt mit Begründung, 24 von 26 Quellen mit Schnappschuss oder Hash (die übrigen sind Fachliteratur und ein Werkzeug). Belege tragen einen Herkunftsvermerk. Vorlage und Skill `modul-bauen` mit Begründungen, Rechnerbeschreibung samt „Programmumfang und Grenzen“ und Prüfprotokoll.
- Entscheidung 0007 „Abdeckung aus echten Fällen“: Format von `schwarm:abdeckung` mit Pflichtfeldern, erlaubten Merkmalen je Modul (`abdeckung_merkmale` in `modul.yaml`), Zustimmung im Block und in der Akte, zwei Wege der Einreichung, ein Fall reicht als Bestätigung. `pruefen.py` prüft die Blöcke, `vorjahresprobe.py` schreibt den Vorschlag ohne Zustimmung. Vorlagen `abdeckung.md` und `abdeckung_merkmale` im Skill `modul-bauen`.
- Warnung bei unbekannten Feldern in der Eingabedatei des Lohnsteuer-Rechners: Vorschlag bei Tippfehlern, Hinweis auf die Grenzen bei Dienstwagen, Tantiemen, Einmalzahlungen und ähnlichen Fällen, freier Text unter `notizen:`. Der Rechner zeigt das Ergebnis „unter Vorbehalt“ mit Exit-Code 2, das Belegskript bucht erst nach `--trotz-warnung` und vermerkt das in den Belegen, Rechenfälle müssen ohne Warnung durchlaufen.
- Lücken des Lohnmoduls als Blöcke `schwarm:luecke` in `module/lohnsteuer-anmeldung/luecken.md` (sieben Einträge aus den `grenzen`, bekannt oder vermutet). `pruefen.py` prüft die Blöcke und erwartete Lücken in Testfällen, die Vorjahresprobe meldet Monate unter einer Lücke als „nicht abgedeckt“. Vorlage `luecken.md` im Skill `modul-bauen`.
- Werkzeug `vorjahresprobe.py`: alte Lohnabrechnungen per Layout-Vorlage lesen (ADDISON Lohn, ohne Sprachmodell), Plausibilität prüfen, mit dem Rechner nachrechnen, Abweichungen vorsortieren, Ansicht und Abdeckungsvorschlag ohne Beträge. Konzept um „Wer was macht“ und die Erfahrungen der ersten Probe ergänzt; echte Daten gehen nicht an die BMF-Testschnittstelle. Erster Eintrag in `abdeckung.md` des Lohnmoduls (Blocktyp `schwarm:abdeckung`), Stolperstein „Basisbeitrag steht nicht auf den Unterlagen des Steuerbüros“.
- Abschnitt „Programmumfang und Grenzen“ in der Beschreibung des Lohnsteuer-Rechners (§ 87c Abs. 2 AO), Prüfprotokoll mit Programmauflistung je Freigabe über `pruefen.py --protokoll` (§ 87c Abs. 3 AO).
- Deutsche Regelung zu Gewährleistung und Haftung im README als zusätzliche Bedingung nach Ziffer 7 a AGPL-3.0, Zustimmung der Mitwirkenden in `CONTRIBUTING.md`. Entwurf, noch nicht anwaltlich geprüft.
- Konzept „Validierung mit Altfällen“: drei Prüfquellen (fachlich, amtlich, historisch), Nachrechnen und Durchspielen, Abwandlungen, Vorjahresprobe vor dem ersten echten Lauf, Rückfluss als Abdeckung ohne Beträge. Skill `modul-bauen`, Modulvorlage und Lohnmodul verweisen darauf.
- Herkunft und Nachprüfbarkeit: Regeln mit Status und Begründung als Baum, Quellen in fester Fassung mit Schnappschuss, benannte Lücken, Prüfvermerk, Herkunftsvermerk auf Belegen, Abschnitt „Was wir zusagen und was nicht“ im README (Entscheidung 0006).
- Konzept „Träger und Haftung je Ausbaustufe“: Produkthaftung, freiwillige Datenspende, Speicherdienst, Rechtsform und Gemeinnützigkeit.
- Konzept „Wie Steuersoftware mit StBerG und Haftung umgeht“: Rechtslage nach der Reform 2026, Vergleich kommerzieller Anbieter, Disclaimer und Pflichten als ELSTER-Hersteller.
- Konzept „Wie Open-Source-Werkzeuge mit Haftung umgehen“: Wirksamkeit der Lizenz-Ausschlüsse, Vergleich freier Steuerprojekte, Entwurf einer deutschen Haftungsklausel, ERiC-Regeln.
- Fallakten sichern und siegeln (Entscheidung 0005): immer ein kostenloser Standardweg und ein Komfortweg, `belege/` getrennt von löschbaren `notizen/`, Siegel mit Zeitstempel und `VersionId`, Anlauftest statt Dauer-Testbetrieb, Abschnitt `sicherung:` in `akte.yaml`. Vorlagen und Verfahrensdokumentation angepasst.
- Konzept „Fallakten DSGVO- und GoBD-konform speichern“ mit Praxistest bei AWS.
- Module nach Rechtsgebiet, Zuständigkeit nach Rechtsgrundlage, Bereichspatenschaft und Übergabe einer Patenschaft (Entscheidung 0004, MODULWEG.md).
- Konzept „Welche Daten sieht der Agent?“: Schutzstufen zur Wahl, Pseudonymisierung mit ihren Grenzen, Prüfung am Lohnmodul. Grundsatz: sensibilisieren, nicht erzwingen.
- Lohnkonto als Journal, das nur angehängt wird, mit Prüfsummenkette, Stammdaten mit Änderungszähler und Korrekturen als Differenz (`werkzeuge/lohnbelege.py`, `werkzeuge/lohnkonto.py`).
- Export im Format der Digitalen LohnSchnittstelle 2027.1 (`werkzeuge/lohn_dls.py`), dazu Vorlage für die Verfahrensdokumentation.
- Aufbewahrungspflichten, Pflichtinhalte des Lohnkontos, DLS und GoBD im Modul `lohnsteuer-anmeldung`.
- Skill `modul-bauen` mit Vorlagen für Konzept und Modul, erster Entwurf aus dem Modul `lohnsteuer-anmeldung`.
- Modul `lohnsteuer-anmeldung` (Reifegrad 1) mit Rechner nach dem amtlichen Programmablaufplan.
- Fallakte getrennt vom Modul, Aktenort frei wählbar (Entscheidung 0003).
- Manifest: Grundsatz „Ohne Bezahlsoftware“. Module setzen zuerst auf kostenlose amtliche Wege und offene Werkzeuge, Ausnahmen werden begründet.

### Behoben

- Lizenztext von LstGen beim erzeugten Lohnsteuer-Rechner beigelegt (`werkzeuge/pap/THIRD-PARTY.md`), Lizenzangabe des BMF zum PAP ergänzt.

## [0.1.0] 2026-11-30

### Hinzugefügt

- README mit Stand und Überblick
- Manifest mit Motivation, Werten und Grundsätzen der Zusammenarbeit
- Vision mit Stufen bis in zehn Jahren und Gedanken zur Trägerschaft
- Konzept: Module, Schichten, Reifegrade, Schnittstellen, Pflege, Abgrenzung, Lizenzen
- Roadmap mit den ersten drei Vorgängen Elterngeld, Wohngeld und Künstlersozialabgabe
- Leitfaden zum Mitmachen mit Regeln für die Arbeit mit KI
- Lizenzen: AGPL-3.0 für Code, CC BY 4.0 für Inhalte
