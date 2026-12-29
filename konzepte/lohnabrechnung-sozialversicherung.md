# Konzept: Sozialversicherung in der Lohnabrechnung einer kleinen Gesellschaft (Fall B und C)

- **Schritt:** 2 Konzept (siehe [MODULWEG.md](../MODULWEG.md)), Detailplanung zu [Lohnabrechnung einer kleinen Gesellschaft](lohnabrechnung-kleine-gesellschaft.md)
- **Stand:** 29.12.2026, Rechtslage zum 01.01.2027
- **Status der Inhalte:** recherchiert, nicht fachlich geprüft. Keine Steuer- oder Rechtsberatung. Alle Links abgerufen am 29.12.2026.
- **Bezug:** Entscheidungen [0003](../entscheidungen/0003-modul-und-fallakte.md) (Akte), [0004](../entscheidungen/0004-rechtsgebiet-und-patenschaft.md) (Zuschnitt nach Rechtsgebiet), [0006](../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md) (Herkunft), [0010](../entscheidungen/0010-angaben-mit-gueltigkeit.md) (Stände), [0011](../entscheidungen/0011-unterlagen.md) (Unterlagen), [0012](../entscheidungen/0012-szenarien.md) (Szenarien), [0013](../entscheidungen/0013-echte-faelle-beisteuern.md) (echte Fälle), Modul [`lohnsteuer-anmeldung`](../module/lohnsteuer-anmeldung/modul.yaml)
- **Entscheidungen:** am 29.12.2026 von Jakob getroffen, Abschnitt 12. Damit ist der Zuschnitt angenommen, Bau beginnt mit der gemeinsamen Lohnakte

Quellenkennzeichen: **P** Primärquelle (Gesetz, Verordnung, Bekanntmachung, Vorgabe oder Rundschreiben der Träger), **H** halbamtlich (Seite einer Krankenkasse), **Z** Zweitquelle. Ein Link auf `gesetze-im-internet.de` zeigt die dort konsolidierte Fassung. Am 29.12.2026 war sie für mehrere Vorschriften noch nicht auf dem Stand 2027 (§ 20 Abs. 2a SGB IV, § 249b SGB V, § 360 SGB III). Maßgeblich ist dann das Bundesgesetzblatt, das jeweils daneben steht.

## Kurz gesagt

1. **Es gibt keine Schnittstelle, und eine eigene ist verboten.** Das SV-Meldeportal wird ausschließlich von Hand ausgefüllt. Die Nutzungsbedingungen untersagen automatisierte Eingabe, eigene Schnittstellen und die Einbindung in fremde Software, auch Skripte im Browser. Wer selbst maschinell meldet, braucht eine Systemuntersuchung, auch für den Eigengebrauch, mit großem Prüfumfang und jährlicher Wiederholung. Für das Projekt bleibt der Weg, den das Lohnsteuermodul schon geht: rechnen, prüfen und eine Ausfüllhilfe in der Reihenfolge der Portalmasken ausgeben, die die Person abtippt.
2. **Das Portal deckt die laufenden Pflichten ab**, von der Anmeldung über den Beitragsnachweis bis zu eAU, Entgeltbescheinigungen, A1 und Lohnnachweis an die Berufsgenossenschaft, für 36 € netto in drei Jahren. Es rechnet nicht. Die Beiträge rechnet ein Werkzeug im Repository.
3. **Die eigentliche Hürde ist die Betriebsprüfung.** Elektronische Entgeltunterlagen und die elektronisch unterstützte Betriebsprüfung (euBP) setzen ein systemgeprüftes Programm voraus. Mit dem Portal allein geht das nicht. Bis Ende 2026 kann man sich befreien lassen, eine Verlängerung bis Ende 2027 ist beschlossen, aber am 29.12.2026 noch nicht verkündet. Was ab 2028 gilt, ist offen. Davon hängt ab, ob ein Weg ohne Lohnprogramm auf Dauer trägt.
4. **Für die Beiträge gibt es keinen Programmablaufplan.** Die Rechenregeln stehen verstreut in Gesetz, Beitragsverfahrensverordnung und Rundschreiben. Die Werte gibt es maschinenlesbar in der Stammdatendatei der ITSG, einschließlich Zusatzbeitrag und Umlagen je Kasse, aber ohne freie Lizenz. Eine Testschnittstelle wie beim BMF fehlt. Prüfen lässt sich gegen die Cent-Beispiele der Rundschreiben und die Rechner von Minijob-Zentrale, Knappschaft-Bahn-See und Rentenversicherung.
5. **Vorschlag:** nach Entscheidung 0004 ein Modul `sozialabgaben` mit dem Minijob als erstem Fall und ein kleines Modul `unfallversicherung`, davor eine gemeinsame Lohnakte für mehrere Beschäftigte. Fall C kommt in dasselbe Modul, sobald ein echter oder gespendeter Fall da ist.
6. **Perspektive:** ein offenes, kostenloses und systemgeprüftes Lohn- und Meldewerkzeug unter einem gemeinnützigen Träger. Die Prüfung ist gebührenfrei, aber der Umfang entspricht einem vollständigen Lohnprogramm mit jährlicher Neuprüfung. Sinnvoll als spätere Ausbaustufe, vorbereitet durch die Module dieses Konzepts (Abschnitt 11).

## 1. Schnittstellen

### SV-Meldeportal

| Punkt | Befund | Quelle |
|---|---|---|
| API, Datei-Upload, Import | keiner vorgesehen. Automatisierte Erstellung oder Eingabe von Meldedaten, eigene Schnittstellen und Einbindung in Fremdsoftware sind untersagt, bei Verstoß kann der Zugang entzogen werden | [Nutzungsbedingungen V01.02 vom 05.06.2026](https://info.sv-meldeportal.de/wp-content/uploads/Nutzungsbedingungen.pdf), Ziff. 10.3 und 10.5 (P) |
| | Formulare „ausschließlich und ohne jede Ausnahme nur händisch“ zu füllen | [FAQ](https://info.sv-meldeportal.de/fragen-antworten/) Nr. 9.7 (P) |
| | maschinelle Zuführung in Ausfüllhilfen unzulässig, ausgenommen Daten aus dem eigenen Online-Speicher | [Gemeinsame Grundsätze § 22 DEÜV, gültig ab 01.01.2026](https://www.gkv-datenaustausch.de/media/dokumente/arbeitgeber/entgeltabrechnung/systemuntersuchung/GG_DEUEV_22_012026.pdf), Ziff. 4 (P) |
| Stammdaten, Wiederverwendung | Firmen-, Mitarbeiter- und Abrechnungsdaten speicherbar, per Assistent ins Formular übernehmbar, Entwürfe und „Als Duplikat öffnen“ | [Benutzerhandbuch V01.05 vom 01.12.2025](https://info.sv-meldeportal.de/wp-content/uploads/de-benutzerhandbuch.pdf), Abschn. 3.2, 5.2, 6.1, 6.2 (P) |
| Export | nur PDF von Rückmeldungen und Meldebestätigungen | Benutzerhandbuch Abschn. 6.1, 6.2 (P) |
| Postfach | Posteingang für Rückmeldungen mit E-Mail-Hinweis. Ohne Online-Speicher löscht das Portal Meldungen nach 30 Tagen, eigene Sicherung verlangt | Benutzerhandbuch Abschn. 6.1; Nutzungsbedingungen Ziff. 8.3, 9.2 (P) |
| Kosten | 36 € netto (42,84 € brutto) für drei Jahre und eine Betriebsnummer, Zahlung vorab, keine Mengengrenze | FAQ Nr. 2.1, 2.11, 2.15 (P) |
| Voraussetzungen | ELSTER-Organisationszertifikat, Betriebsnummer, Freischaltcode per Post an die Betriebsstätte | Nutzungsbedingungen Ziff. 4.1; FAQ Nr. 1.1, 1.6 (P) |
| Zielgruppe | „vorrangig“ Klein- und Kleinstarbeitgeber, keine Obergrenze gefunden. Nur die eigene Betriebsnummer, fremde Mandate erst in der Variante für mehrere | Nutzungsbedingungen Ziff. 1.2, 5.3, 7.1 (P) |

Meldbar sind laut Benutzerhandbuch Kap. 4 (P): An-, Ab-, Jahres-, Unterbrechungs-, Änderungs- und Sondermeldung, GKV-Monatsmeldung, Sofortmeldung, UV-Jahresmeldung, Beitragsnachweis, Abfrage der Versicherungsnummer, eAU-Abruf, Erstattung nach dem AAG, Arbeitsbescheinigung für die Bundesagentur (BEA), Entgeltbescheinigungen (EEL), A1, Unbedenklichkeitsbescheinigung und der UV-Lohnnachweis. Nicht möglich ist die Übermittlung für die euBP (FAQ Nr. 9.6). Eine Statusanfrage haben wir im Handbuch nicht gefunden.

### Maschinelle Meldung und Systemuntersuchung

- Meldungen und Beitragsnachweise dürfen nur aus systemgeprüften Programmen oder maschinell erstellten Ausfüllhilfen kommen ([§ 95b Abs. 1 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__95b.html), P). Das Portal beruht auf [§ 95a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__95a.html), Abs. 6 erlaubt die Kostenbeteiligung (P).
- Technisch gehen Meldungen signiert und verschlüsselt als eXTra-Nachricht per HTTPS an den Kommunikationsserver von GKV oder DSRV, mit einem Zertifikat des ITSG-Trust-Centers zur Betriebsnummer ([Gemeinsame Grundsätze Technik, gültig ab 01.01.2027](https://www.gkv-datenaustausch.de/media/dokumente/standards_und_normen/gg_technik/GGT.pdf), Ziff. 2.4, 4.1, 4.2, 5.1, P). Das Zertifikat kostet 79 € netto im ersten Jahr, danach 49 € je Jahr ([Trust-Center-Nutzungsbedingungen, Stand 01.10.2025](https://www.itsg.de/wp-content/uploads/Trust-Center-Nutzungsbedingungen-4.pdf), Anlage 1, P). Für das Portal braucht man es nicht.
- Die Systemuntersuchung verlangt ein Pflichtenheft, Testaufgaben und eine Pilotprüfung bei zwei Arbeitgebern, die für Eigenentwickler entfällt. Sie gilt auch für reine Eigenanwendung und wird mindestens jährlich wiederholt. Das Basismodul umfasst Beitragsberechnung, Rückrechnung, Entgeltunterlagen, Meldungen, Beitragsnachweise, Lohnnachweis, AAG, eAU, EEL, A1 und euBP. Ausfüllhilfen müssen die Vorgaben „gleichermaßen“ erfüllen (Gemeinsame Grundsätze § 22 DEÜV, Ziff. 2.1, 2.3, 2.5.1, 3.1, 4, P; [§§ 19 bis 23 DEÜV](https://www.gesetze-im-internet.de/de_v/__19.html), P). Das [Pflichtenheft Entgeltabrechnung 2027.1](https://gkv-ag.de/wp-content/uploads/2026/12/Pflichtenheft_EA-2027.1.pdf) hat 654 Seiten (P).
- Die Prüfung selbst ist „grundsätzlich kostenfrei“, mit bis zu zehn Beratungsstunden je Jahr, jede weitere Stunde 140 € netto ([GKV-AG, Preisgestaltung, Stand 20.04.2026](https://gkv-ag.de/systemuntersuchung/preisgestaltung/), P). Antragsteller sind „Software-Ersteller“. Ob ein offenes Projekt ohne Firma antragsberechtigt ist, steht nirgends ([ITSG, Systemuntersuchung](https://www.itsg.de/produkte/systemuntersuchung/), P).
- Die Kernprüfprogramme der DSRV sind kostenlos, aber nicht übertragbar und nur für den eigenen Betrieb lizenziert ([DSRV, Kernprüfung](https://www.dsrv.info/de/Navigation/20_Unsere_Verfahren/01_Nationaler_Datenaustausch/09_Kernpr%C3%BCfung/Kernpr%C3%BCfung_node.html), P). Die Meldebibliothek dakota.ag gibt es nur für systemuntersuchte Software ([ITSG, dakota](https://www.itsg.de/produkte/dakota-ag-dakota-le/), P).
- Als systemgeprüfte Ausfüllhilfen sind nur das SV-Meldeportal und ein kommerzielles Angebot gelistet ([GKV-AG, zertifizierte Programme](https://gkv-ag.de/systemuntersuchung/zertifizierte-programme/), Filter „Ausfüllhilfe“, P). Eine systemgeprüfte offene Lohnsoftware haben wir nicht gefunden.
- Einen eigenen Meldeweg der Minijob-Zentrale für gewerbliche Arbeitgeber gibt es nicht. Sie nennt Lohnprogramm oder SV-Meldeportal ([Minijob-Zentrale, Rund um die Meldung](https://www.minijob-zentrale.de/DE/fuer-gewerbetreibende/minijob-rechner/rund-um-die-meldung/detailseite.html), P). Papier geht nur für private oder gemeinnützige Arbeitgeber ohne Internet ([§ 28a Abs. 6a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28a.html), P).

### Antwort und Folgerung

Datensätze vorbereiten, die die Person nur hochlädt, geht nicht. Selbst eine Hilfe, die das Portal im Browser ausfüllt, verstößt gegen die Nutzungsbedingungen. Eine eigene Systemuntersuchung wäre nach heutigem Stand gebührenfrei, aber der Prüfumfang entspricht einem vollständigen Lohnprogramm, dazu kommen eXTra, Zertifikat, Kernprüfung und eine jährliche Wiederholung mit verantwortlichem Ersteller. Für ein Projekt dieser Größe ist das auf absehbare Zeit nicht realistisch.

Das Nächstbeste ist ein **Ausfüllblatt in der Feldreihenfolge der Portalmasken**: Die Person legt Firmen- und Mitarbeiterdaten einmal im Online-Speicher des Portals an, danach öffnet sie jeden Monat das Duplikat und tippt nur die geänderten Werte ab. Unser Werkzeug rechnet, prüft und übermittelt nichts. Dass es damit selbst keiner Systemprüfung bedarf, ist unsere Auslegung: Systemgeprüft muss sein, woraus gemeldet wird, und das ist das Portal (§ 95b Abs. 1 und 2 SGB IV). Bestätigt ist das nicht.

### Betriebsprüfung und elektronische Entgeltunterlagen

| Punkt | Befund | Quelle |
|---|---|---|
| Übermittlung für die Prüfung | Arbeitgeber übermitteln die Prüfdaten aus einem systemgeprüften Programm | [§ 28p Abs. 6a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28p.html) (P) |
| | Ausfüllhilfe, GoBD-Export, Datentool oder Upload gehen nicht, auch nicht für kleine Arbeitgeber | [DRV, euBP, FAQ](https://www.deutsche-rentenversicherung.de/DRV/DE/Experten/Arbeitgeber-und-Steuerberater/elektronisch-unterstuetzte-Betriebspruefung-euBP/euBP) (P) |
| elektronische Entgeltunterlagen | bestimmte Unterlagen sind elektronisch zu führen, Befreiung auf Antrag | [§ 8 Abs. 2 und 3 BVV](https://www.gesetze-im-internet.de/beitrvv/__8.html), [§ 9 BVV](https://www.gesetze-im-internet.de/beitrvv/__9.html) (P) |
| Befreiung, geltender Stand | bis 31.12.2026 (§ 8 Abs. 3 Satz 2 BVV, [§ 126 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__126.html)) | (P) |
| Verlängerung | Pflegeneuordnungsgesetz, Art. 4 Nr. 4 und Art. 13: 31.12.2027, Inkrafttreten 01.01.2027. Bundesrat am 18.12.2026, Verkündung im BGBl am 29.12.2026 nicht gefunden | [BR-Drs. 727/26](https://www.bundesrat.de/SharedDocs/drucksachen/2026/0701-0800/727-26.pdf) (P) |
| | erteilte Befreiungen gelten bis 31.12.2027 fort, neue auf formlosen Antrag mit Betriebsnummer beim Prüfdienst | [DRV Rheinland-Pfalz, Meldung vom 21.12.2026](https://www.deutsche-rentenversicherung.de/RheinlandPfalz/DE/Presse/Meldungen/2026-12-21_euBP_Fristverlaengerung) (P, nur als Suchtreffer gesehen) |

Für 2027 heißt das: mit Befreiung tragfähig, ohne Befreiung nicht. Für die Zeit danach ist offen, ob der Gesetzgeber erneut verlängert oder ob jeder Arbeitgeber ein systemgeprüftes Programm braucht. Im zweiten Fall müsste das Modul ab 2028 für Betriebe mit Beschäftigten ein Lohnprogramm voraussetzen und wäre selbst nur noch Prüf- und Erklärwerkzeug daneben (Entscheidung 5).

## 2. Pflichten je Fall

**Fall B:** gewerblicher Minijob mit Entgelt bis zur Geringfügigkeitsgrenze ([§ 8 Abs. 1 Nr. 1 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__8.html)). **Fall C:** sozialversicherungspflichtige Beschäftigung einschließlich Übergangsbereich ([§ 20 Abs. 2 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__20.html)). „Portal“ heißt SV-Meldeportal oder systemgeprüftes Lohnprogramm. Gesetzeslinks ohne weiteren Hinweis sind P.

### Einmal und bei Änderungen

| Pflicht | B | C | Frist | an | Grundlage | Weg |
|---|---|---|---|---|---|---|
| Unternehmen bei der Berufsgenossenschaft anmelden | ja | ja | eine Woche nach Beginn | zuständige BG | [§ 192 Abs. 1 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__192.html) | Portal oder Formular der BG |
| Betriebsnummer beantragen | ja | ja | vor der ersten Meldung | Betriebsnummern-Service der BA | [§ 18i SGB IV](https://www.gesetze-im-internet.de/sgb_4/__18i.html); [BA](https://www.arbeitsagentur.de/unternehmen/betriebsnummern-service/alles-wichtige/beantragung) | online, Unternehmensnummer der BG nötig. Kosten: keine Angabe gefunden |
| Änderung der Betriebsdaten | ja | ja | unverzüglich | BA | § 18i Abs. 4 SGB IV | ab 2027 als Dialogverfahren mit der BA ([AOK, Neues im Meldeverfahren](https://www.aok.de/fk/jahreswechsel/neues-im-elektronischen-meldeverfahren/), H) |
| Zugang SV-Meldeportal | ja | ja | vor der ersten Meldung | ITSG | § 95a SGB IV | 36 € netto je drei Jahre |
| Krankenkasse der beschäftigten Person | Status gesetzlich oder privat erfragen, gemeldet wird an die Minijob-Zentrale | Person wählt und meldet binnen zwei Wochen, sonst letzte Kasse oder Wahl durch den Arbeitgeber mit Unterrichtung | zwei Wochen ab Beginn der Pflicht | Arbeitgeber, Kasse | [§ 175 Abs. 3 SGB V](https://www.gesetze-im-internet.de/sgb_5/__175.html); § 28a Abs. 3c, 9a SGB IV | elektronische Mitgliedsbestätigung |
| Versicherungsnummer abfragen | ja | ja | vor der Anmeldung | Datenstelle der RV | [Benutzerhandbuch](https://info.sv-meldeportal.de/wp-content/uploads/de-benutzerhandbuch.pdf) Abschn. 4.3 (P) | Portal |
| Sofortmeldung (Grund 20) | nur Branchen nach § 28a Abs. 4 SGB IV (Bau, Gastgewerbe, Personenbeförderung, Logistik, Gebäudereinigung, Friseur und andere) | ebenso | spätestens bei Arbeitsaufnahme | Datenstelle der RV | [§ 28a Abs. 4 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28a.html); [§ 7 DEÜV](https://www.gesetze-im-internet.de/de_v/__7.html) | Portal, zusätzlich zur Anmeldung |
| Anmeldung (Grund 10) | Personengruppe 109 | Personengruppe 101 | mit der ersten Abrechnung, spätestens sechs Wochen | B: Minijob-Zentrale, C: Krankenkasse | § 28a Abs. 1 SGB IV; [§§ 6](https://www.gesetze-im-internet.de/de_v/__6.html), [13 DEÜV](https://www.gesetze-im-internet.de/de_v/__13.html) | Portal |
| Abmeldung (30), An- und Abmeldung (40) | ja | ja | nächste Abrechnung, spätestens sechs Wochen | wie Anmeldung | [§ 8 DEÜV](https://www.gesetze-im-internet.de/de_v/__8.html) | Portal |
| Änderungsmeldungen (Kassenwechsel, Beitragsgruppe, Wechsel Minijob und Übergangsbereich) | ja | ja | sechs Wochen | alte und neue Einzugsstelle | § 8 Abs. 3, [§ 12 DEÜV](https://www.gesetze-im-internet.de/de_v/__12.html) | Portal |
| Unterbrechung (51 Entgeltersatz, 52 Elternzeit, 53 Dienst) | soweit es vorkommt | ja | zwei Wochen nach Ablauf des ersten vollen Unterbrechungsmonats | wie Anmeldung | [§ 9 DEÜV](https://www.gesetze-im-internet.de/de_v/__9.html) | Portal |
| Einmalzahlung (54) | in den Fällen des § 11 DEÜV | ebenso | sechs Wochen | wie Anmeldung | [§ 11 DEÜV](https://www.gesetze-im-internet.de/de_v/__11.html) | Portal |
| Stornierung | ja | ja | unverzüglich | ursprüngliche Stelle | [§ 14 DEÜV](https://www.gesetze-im-internet.de/de_v/__14.html) | Portal |
| Befreiung von der Rentenversicherungspflicht | Antrag der Person in Text- oder elektronischer Form, Eingang dokumentieren, wirkt nach Meldung ab dem Monat des Eingangs, Widerspruch der Minijob-Zentrale binnen eines Monats | nein | Meldung mit der nächsten Abrechnung, spätestens sechs Wochen | Minijob-Zentrale | [§ 6 Abs. 1b, 3, 4 SGB VI](https://www.gesetze-im-internet.de/sgb_6/__6.html); § 8 Abs. 2 Nr. 4a BVV | Antrag zu den Entgeltunterlagen, Meldung über die Beitragsgruppe |
| Erklärung über weitere Beschäftigungen einholen | ja, wegen Zusammenrechnung | ja, wegen Übergangsbereich und Mehrfachbeschäftigung | bei Beginn | eigene Unterlagen | § 8 Abs. 2 SGB IV; [§ 8 Abs. 2 Nr. 7 BVV](https://www.gesetze-im-internet.de/beitrvv/__8.html) | Unterlage |
| Beschäftigung von Angehörigen, Gesellschafter-Geschäftsführer | Kennzeichen in der Anmeldung, bei geschäftsführenden Gesellschaftern beantragt die Kasse die Statusfeststellung | ebenso | mit der Anmeldung | Einzugsstelle, DRV | § 28a Abs. 3 Nr. 1e SGB IV; [§ 7a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__7a.html) | Portal |

### Laufend je Monat

| Pflicht | B | C | Frist | an | Grundlage | Weg |
|---|---|---|---|---|---|---|
| Beitragsnachweis | einer, an die Minijob-Zentrale, mit Umlagen und Pauschsteuer | je Einzugsstelle einer | zu Beginn des fünftletzten Bankarbeitstags (zwei Arbeitstage vor Fälligkeit) | Einzugsstelle | [§ 28f Abs. 3 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28f.html) | Portal; Dauer-Beitragsnachweis bei gleichen Werten |
| Beiträge zahlen | Pauschalbeiträge, Umlagen, ggf. Pauschsteuer | Gesamtsozialversicherungsbeitrag und Umlagen | drittletzter Bankarbeitstag des Monats; Wahl: Höhe des Vormonats, Rest im Folgemonat | Einzugsstelle | [§ 23 Abs. 1 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__23.html) | Lastschrift oder Überweisung |
| Säumniszuschlag | 1 % je angefangenem Monat auf den auf 50 € abgerundeten Rückstand | ebenso | ab Fälligkeit | Einzugsstelle | [§ 24 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__24.html) | |
| Umlage U1 (Krankheit) | ja, 0,80 %, Erstattung 80 % | ja, Satz je Kasse und Erstattungsstufe | mit den Beiträgen; Teilnahme je Kalenderjahr, wenn im Vorjahr höchstens 30 Beschäftigte | B: Knappschaft-Bahn-See, C: Krankenkasse der Person | [§§ 1](https://www.gesetze-im-internet.de/aufag/__1.html), [3](https://www.gesetze-im-internet.de/aufag/__3.html), [7 AAG](https://www.gesetze-im-internet.de/aufag/__7.html) | Beitragsnachweis |
| Umlage U2 (Mutterschaft) | ja, 0,22 % | ja, Satz je Kasse | mit den Beiträgen | wie U1 | § 1 Abs. 2, § 7 AAG | Beitragsnachweis |
| Insolvenzgeldumlage | ja, 0,12 % (2027) | ja, 0,12 % | mit den Beiträgen | Einzugsstelle | [§§ 358 bis 360 SGB III](https://www.gesetze-im-internet.de/sgb_3/__358.html); [BGBl. 2026 I Nr. 411](https://www.recht.bund.de/bgbl/1/2026/411/VO.html) | Beitragsnachweis |
| Pauschsteuer 2 % oder Lohnsteuer nach ELStAM | Wahl: 2 % an die Minijob-Zentrale, wenn RV-Pauschalbeitrag anfällt, sonst individuelle Lohnsteuer über das Finanzamt | Lohnsteuer nach ELStAM | mit den Beiträgen bzw. 10. des Folgemonats | Minijob-Zentrale bzw. Finanzamt | [§ 40a Abs. 2, 2a, 6 EStG](https://www.gesetze-im-internet.de/estg/__40a.html); [§ 41a EStG](https://www.gesetze-im-internet.de/estg/__41a.html) | Beitragsnachweis bzw. Mein ELSTER |
| Arbeitszeit aufzeichnen | ja | nur Branchen nach § 2a SchwarzArbG | binnen sieben Tagen, zwei Jahre aufbewahren | eigene Unterlagen | [§ 17 Abs. 1 MiLoG](https://www.gesetze-im-internet.de/milog/__17.html) | formfrei |
| Entgeltabrechnung an die Person | ja | ja | bei Zahlung, entfällt ohne Änderung | Beschäftigte | [§ 108 GewO](https://www.gesetze-im-internet.de/gewo/__108.html); [§ 1 EBV](https://www.gesetze-im-internet.de/entgbv/__1.html) (Pflichtinhalt) | Textform |
| Entgeltunterlagen und Beitragsabrechnung führen | ja | ja | laufend | eigene Unterlagen | [§ 28f Abs. 1 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28f.html); §§ 8, 9 BVV | elektronisch, Befreiung siehe Abschnitt 1 |

### Bei Anlass

| Pflicht | B | C | Frist | an | Grundlage | Weg |
|---|---|---|---|---|---|---|
| eAU abrufen | nur bei gesetzlich Versicherten, bei deren Krankenkasse | ja | nach Mitteilung der Arbeitsunfähigkeit | Krankenkasse | [§ 109 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__109.html) | Portal |
| AAG-Erstattung beantragen | ja | ja | nach Zahlung des Entgelts | B: Knappschaft-Bahn-See, C: Krankenkasse | [§ 2 AAG](https://www.gesetze-im-internet.de/aufag/__2.html) | Portal |
| Entgeltbescheinigung für Entgeltersatzleistungen (EEL), etwa Kranken-, Kinderkranken- oder Mutterschaftsgeld | soweit ein Anspruch besteht | ja | im Einzelfall auf Anforderung | Leistungsträger | [§ 107 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__107.html) | Portal |
| A1 bei Arbeit im EU-Ausland | ja | ja | vor der Entsendung | Krankenkasse, DRV oder Versorgungswerk | [§ 106 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__106.html) | Portal |
| Arbeitsbescheinigung für die Bundesagentur | auf Verlangen | auf Verlangen | auf Verlangen | BA | [§§ 312](https://www.gesetze-im-internet.de/sgb_3/__312.html), 313a SGB III; § 108 Abs. 1 SGB IV | Portal |
| Meldung auf Anforderung (GKV-Monatsmeldung, Arbeitgeberkonto) | selten | bei Mehrfachbeschäftigung | sechs Wochen bzw. nächste Abrechnung | Krankenkasse | [§ 11b DEÜV](https://www.gesetze-im-internet.de/de_v/__11b.html); § 28a Abs. 3b SGB IV | Portal |
| Betriebsprüfung | durch die DRV, nicht die Minijob-Zentrale | durch die DRV | mindestens alle vier Jahre | DRV | [§ 28p SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28p.html) | euBP aus Programm oder Befreiung |

### Jährlich

| Pflicht | B | C | Frist | an | Grundlage | Weg |
|---|---|---|---|---|---|---|
| Jahresmeldung (50) | ja (kurzfristig Beschäftigte nicht) | ja | erste Abrechnung des Folgejahres, spätestens 15.02. | Einzugsstelle | § 28a Abs. 2 SGB IV; [§ 10 DEÜV](https://www.gesetze-im-internet.de/de_v/__10.html) | Portal |
| UV-Jahresmeldung (92) | ja | ja | 16.02. | Einzugsstelle | § 28a Abs. 2a SGB IV | Portal; besteht 2027 weiter ([AOK-Kalender Fälligkeiten 2027](https://www.aok.de/fk/fileadmin/user_upload/tools/downloads/universell/aok-kalender-faelligkeiten-sv-beitraege-2027-beitragsnachweise.pdf), H) |
| Stammdatenabruf UV | ja | ja | vor dem Lohnnachweis, frühestens ab 01.11. des Vorjahres | DGUV-Stammdatendienst | [§ 101 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__101.html); [DGUV, FAQ Stammdaten](https://www.dguv.de/de/versicherung/uv-meldeverfahren/faq/stammdaten/index.jsp) (P) | im Portal automatisch, mit PIN und Unternehmensnummer |
| Digitaler Lohnnachweis | ja | ja | 16.02., bei Einstellung des Unternehmens binnen sechs Wochen | UV-Träger | [§ 99 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__99.html); [§ 165 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__165.html) | Portal |
| UV-Beitrag | nach Bescheid | nach Bescheid | 15. des Monats nach Bekanntgabe | BG | § 23 Abs. 3 SGB IV; [§ 168 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__168.html) | Überweisung |
| Kopie der Meldungen an die Person | ja | ja | bis 30.04., bei Ausscheiden unverzüglich | Beschäftigte | § 28a Abs. 5 SGB IV | Textform |
| Lohnsteuerbescheinigung | nur bei Lohnsteuer nach ELStAM | ja | letzter Tag im Februar | Finanzverwaltung | [§ 41b EStG](https://www.gesetze-im-internet.de/estg/__41b.html) | Mein ELSTER |
| U1-Teilnahme feststellen | einmal je Jahr nach den Beschäftigten des Vorjahres | ebenso | zu Jahresbeginn | eigene Feststellung | § 3 AAG | |

Aufbewahrung: Entgeltunterlagen bis zum Ablauf des Kalenderjahres nach der letzten Betriebsprüfung (§ 28f Abs. 1 SGB IV), Lohnkonto sechs Jahre ([§ 41 Abs. 1 EStG](https://www.gesetze-im-internet.de/estg/__41.html)), UV-Aufzeichnungen fünf Jahre (§ 165 Abs. 4 SGB VII), Arbeitszeitnachweise zwei Jahre (§ 17 MiLoG).

Fälligkeiten 2027 laut [AOK-Kalender](https://www.aok.de/fk/fileadmin/user_upload/tools/downloads/universell/aok-kalender-faelligkeiten-sv-beitraege-2027-beitragsnachweise.pdf) (H): Zahlung am 27.01., 24.02., 25.03., 28.04., 26.05. (27.05. ohne Fronleichnam am Kassensitz), 28.06., 28.07., 27.08., 28.09., 27.10., 26.11., 28.12.; der Beitragsnachweis jeweils zwei Bankarbeitstage vorher. Ein Werkzeug sollte die Tage selbst aus dem Bankarbeitstagskalender ableiten und gegen diese Liste prüfen.

**Zum beherrschenden Gesellschafter-Geschäftsführer (Fall A) neben B oder C:** Er ist in der UV nicht kraft Gesetzes versichert, kann sich freiwillig versichern, und seine Bezüge gehören dann nicht in den Lohnnachweis ([VBG, Informationen für GmbH-Gesellschafter-Geschäftsführer](https://cdn.vbg.de/media/83451349f2b64642bd48fe7c27afad8b/dld:attachment/Informationen_GmbH_Gesellschafter_Geschaeftsfuehrer.pdf), P für die VBG). Eine Satzung kann Unternehmer pflichtversichern ([§ 3 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__3.html)), das ist je BG zu prüfen. Bei der 30er-Grenze für U1 zählen Geschäftsführer nicht mit ([Grundsätzliche Hinweise zum AAG vom 07.11.2017](https://www.tk.de/resource/blob/2038316/2cb56540115bb3551f5adf0934334b47/aufwendungsausgleichsgesetz-data.pdf), P, eine Fassung von 2019 ist ungelesen). Umlagen fallen für ihn nach unserer Ableitung nicht an, ausdrücklich belegt haben wir das nur für U2.

**Mitgliedschaft in der BG schon ohne Beschäftigte (geklärt am 29.12.2026):** Die Mitteilung nach [§ 192 Abs. 1 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__192.html) binnen einer Woche gilt für jedes Unternehmen, auch ohne Beschäftigte ([VBG, Gründung](https://www.vbg.de/cms/unternehmer/startup), P). Sie gilt als erfüllt, wenn die Gewerbeanzeige rechtzeitig erstattet wurde, denn die Daten gehen über [§ 14 GewO](https://www.gesetze-im-internet.de/gewo/__14.html) an die BG; wer kein Gewerbe anmeldet, meldet selbst. Beiträge fallen erst an, wenn Versicherte tätig sind ([§ 150 Abs. 1 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__150.html)), einen Lohnnachweis über 0 € gibt es nicht ([VBG, Entgeltmeldung](https://www.vbg.de/cms/mitgliedschaft-und-versicherung/mitgliedschaft-und-beitrag/beitrag/entgeltmeldung), P). Ein Begrüßungsschreiben der VBG an eine Gesellschaft nur mit beherrschendem Geschäftsführer bestätigt das: keine Beitragspflicht, Meldung innerhalb von vier Wochen, sobald erstmals jemand beschäftigt wird (gesehen am echten Fall, ohne Daten; deckt sich mit [§ 192 Abs. 2 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__192.html)). Eine versäumte Mitteilung kann bis 2.500 € Bußgeld kosten ([§ 209 Abs. 1 Nr. 8, Abs. 3 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__209.html)). Für das Modul `unfallversicherung` heißt das: vor der ersten Einstellung fragen, ob ein Bescheid mit Unternehmensnummer vorliegt, und die Vierwochenmeldung als Frist führen.

## 3. Rechnen

### Werte 2027

| Größe | Wert | Quelle |
|---|---|---|
| Beitragsbemessungsgrenze RV und AV | 8.850 € im Monat | [SV-Rechengrößenverordnung 2027, BGBl. 2026 I Nr. 387](https://www.recht.bund.de/bgbl/1/2026/387/VO.html), § 5 (P) |
| Beitragsbemessungsgrenze KV | 6.375 € im Monat | ebd. § 3 (P) |
| Beitragsbemessungsgrenze PV | **offen:** 6.375 € nur mit dem Pflegeneuordnungsgesetz, ohne es 6.075 € (Kopplung an § 6 Abs. 7 SGB V) | [BT-Drs. 21/9687](https://dserver.bundestag.de/btd/21/096/2109687.pdf) (P, Vorabfassung); [§ 55 Abs. 2 SGB XI](https://www.gesetze-im-internet.de/sgb_11/__55.html) |
| Jahresarbeitsentgeltgrenze | 84.150 € | SV-Rechengrößenverordnung 2027 § 2 (P) |
| Mindestlohn | 14,60 € | [BGBl. 2025 I Nr. 268](https://www.recht.bund.de/bgbl/1/2025/268/VO.html) (P) |
| Geringfügigkeitsgrenze | 633 € | § 8 Abs. 1a SGB IV; [BMAS vom 21.12.2026](https://www.bmas.de/DE/Service/Presse/Pressemitteilungen/2026/das-aendert-sich-im-neuen-jahr.html) (P) |
| Übergangsbereich | 633,01 bis 2.000 € | § 20 Abs. 2 SGB IV; BMAS (P) |
| Faktor F | **widersprüchlich:** 0,7683 laut BMAS und Stammdatendatei, 0,6619 im Bundesanzeiger (BAnz AT 21.12.2026 B5, nach der alten Formel 28 / 42,3). Nach der neuen Formel (32,5 / 42,3) ergibt sich 0,7683 | BMAS (P); BAnz (P); [GKV-Beitragssatzstabilisierungsgesetz, BGBl. 2026 I Nr. 228](https://www.recht.bund.de/bgbl/1/2026/228/VO), Art. 2 Nr. 1 (P) |
| KV allgemein, ermäßigt | 14,6 %, 14,0 % | [§§ 241](https://www.gesetze-im-internet.de/sgb_5/__241.html), [243 SGB V](https://www.gesetze-im-internet.de/sgb_5/__243.html) (P) |
| durchschnittlicher Zusatzbeitrag | 2,9 % | [BMG vom 30.10.2026](https://www.bundesgesundheitsministerium.de/presse/pressemitteilungen/zusatzbeitragssatz-gkv-2027-festgelegt) (P) |
| Zusatzbeitrag je Kasse | 2,40 bis 4,35 % | Stammdatendatei der ITSG vom 28.12.2026 (P), unten |
| PV | 3,6 %; Zuschlag für Kinderlose **0,9 % nur mit Pflegeneuordnungsgesetz, sonst 0,6 %**, trägt die Person allein; Abschlag 0,25 % je Kind vom zweiten bis fünften Kind unter 25; Sachsen: Arbeitgeber 1,3 % | [§§ 55](https://www.gesetze-im-internet.de/sgb_11/__55.html), [58 SGB XI](https://www.gesetze-im-internet.de/sgb_11/__58.html) (P); BT-Drs. 21/9687 (P) |
| RV | 18,6 % | [BGBl. 2026 I Nr. 375](https://www.recht.bund.de/bgbl/1/2026/375/VO.html) (P) |
| AV | 2,6 % | [§ 341 Abs. 2 SGB III](https://www.gesetze-im-internet.de/sgb_3/__341.html) (P) |
| Insolvenzgeldumlage | 0,12 % (2028 wieder 0,15 %) | BGBl. 2026 I Nr. 411, Art. 1 Nr. 49a (P) |
| Minijob, Arbeitgeber | KV 17,5 % (bisher 13 %, nur bei gesetzlich Versicherten), RV 15 % | BGBl. 2026 I Nr. 228, Art. 1 Nr. 64 (§ 249b SGB V); [§ 172 Abs. 3 SGB VI](https://www.gesetze-im-internet.de/sgb_6/__172.html) (P) |
| Minijob, Person | RV 3,6 %, Mindestbemessungsgrundlage 175 € | [§ 168 SGB VI](https://www.gesetze-im-internet.de/sgb_6/__168.html), § 163 Abs. 8 SGB VI (P) |
| Minijob, Pauschsteuer | 2 %. Die Anhebung auf 5 % im Entwurf des Einkommensteuerreformgesetzes 2027 ist nicht beschlossen | § 40a Abs. 2 EStG (P); [Minijob-Zentrale, Vorhaben](https://magazin.minijob-zentrale.de/aktuelle-minijob-vorhaben/) (P) |
| Minijob, U1 und U2 | 0,80 % und 0,22 % | Stammdatendatei (P), Betriebsnummer der Minijob-Zentrale |
| U1 und U2 je Kasse | kassenindividuell | Stammdatendatei (P) |

Ab 2028 kommt ein Arbeitgeberbeitrag zur PV im Minijob hinzu, ebenfalls aus dem noch nicht verkündeten Pflegeneuordnungsgesetz.

### Maschinenlesbar: die Stammdatendatei der ITSG

Die [Stammdatendatei](https://stammdatendatei.gkv-ag.de/V300/Stammdatendatei300.zip) ([Spezifikation V3.4](https://gkv-ag.de/wp-content/uploads/2026/12/2027-01-01_Spezifikation-Stammdatendatei300_V3.4.pdf), P) ist das nächste Gegenstück zur maschinenlesbaren Fassung des PAP. XML mit Schema, ohne Anmeldung, mit sechs Jahren Historie, Grundlage § 98a SGB IV. Sie enthält Beitragssätze, Rechengrößen, Faktor F, die Kassen mit Betriebsnummer, Zusatzbeitrag und Umlagesätzen. Lohnprogramme müssen sie verwenden. Die frühere Beitragssatzdatei ist Ende 2025 eingestellt worden.

Zwei Haken:

- **Lizenz.** Die [Nutzungsbedingungen vom 07.10.2025](https://download.gkv-ag.de/Content/Stammdatendatei_Nutzungsbedingungen.pdf) untersagen, die Daten „für nicht nutzerbedingte Zwecke zu veröffentlichen oder inhaltlich zu verändern“. Ins Repository gehört die Datei deshalb nicht. Ein Werkzeug kann sie bei der Person laden und dort lesen.
- **Sie greift vor.** Am 28.12.2026 enthielt sie PV 0,9 % und die PV-Grenze 6.375 €, obwohl das Gesetz noch nicht verkündet war. Sie ersetzt also nicht die Prüfung gegen das Gesetzblatt.

Die [Krankenkassenliste des GKV-Spitzenverbands](https://www.gkv-spitzenverband.de/krankenkassenliste.pdf) nach § 242 Abs. 5 SGB V (P) nennt die Zusatzbeiträge als PDF und HTML, ohne Umlagen und Betriebsnummern. Sie taugt als zweite Quelle zum Abgleich.

### Keine Rechenvorschrift wie der PAP

Die Regeln stehen in [§ 1](https://www.gesetze-im-internet.de/beitrvv/__1.html) und [§ 2 BVV](https://www.gesetze-im-internet.de/beitrvv/__2.html), [§ 23a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__23a.html) (Einmalzahlungen, März-Klausel), § 20 Abs. 2a SGB IV (Übergangsbereich) und in den Rundschreiben der Spitzenorganisationen. Am nächsten an einer Spezifikation kommt das Pflichtenheft der Systemuntersuchung, mit Kriterien-IDs und Fundstellen, aber „alle Rechte vorbehalten“. Es kann als Prüfliste dienen, die wir zitieren, nicht abschreiben.

Kern der Rechnung, wie ihn die Recherche aus BVV und Rundschreiben zusammengetragen hat (vor dem Bau einzeln an der Quelle zu belegen):

- Zwischenergebnisse nicht runden, Beiträge kaufmännisch auf den Cent.
- Hälftig getragene Beiträge: halben Satz anwenden, runden, verdoppeln. Bei ungleicher Teilung (PV-Zuschlag, Sachsen) die Anteile getrennt runden.
- Teilmonat: 30 SV-Tage je Monat, anteilige Bemessungsgrenze = Jahresgrenze × SV-Tage / 360.
- Übergangsbereich gesamt: `BE = F·G + (2000/(2000−G) − G/(2000−G)·F)·(AE−G)`, Anteil der Person: `BE_AN = 2000/(2000−G)·(AE−G)`, mit G = Geringfügigkeitsgrenze. Gesamtbeitrag aus BE, Anteil der Person aus BE_AN, der Arbeitgeber trägt die Differenz.
- Einmalzahlungen anteilig gegen die Jahresgrenze, von Januar bis März unter Umständen dem Vorjahr zuzuordnen.

### Woher kommen die Zusatzbeiträge verlässlich

In dieser Reihenfolge: Stammdatendatei bei der Person geladen, abgeglichen mit der Krankenkassenliste des GKV-Spitzenverbands; für den einzelnen Fall die Mitgliedsbestätigung oder die Seite der Kasse als Beleg in der Akte. Der Zusatzbeitrag ist damit eine Angabe mit Gültigkeit im Sinne von Entscheidung 0010, kein Wert im Modul.

## 4. Zuschnitt

### Module nach Rechtsgebiet

Das bestehende Konzept plant ein Modul „Minijob“ und ein Modul „sozialversicherungspflichtige Beschäftigung“. Entscheidung 0004 hat das schon verworfen: Ein Modul schneidet nach Rechtsgebiet und Behörde, die Art der Beschäftigung ist ein Fall darin. Daraus folgt:

| Modul | Inhalt | Fälle |
|---|---|---|
| `lohnsteuer-anmeldung` (besteht) | Lohnsteuer, Lohnkonto, Anmeldung, Bescheinigung, Pauschsteuer nach § 40a EStG als Regel | A heute; später weitere Beschäftigte nach ELStAM |
| `sozialabgaben` (neu) | Meldungen nach DEÜV, Beitragsnachweis, Beiträge, Umlagen, eAU, EEL, AAG-Erstattung, Entgeltunterlagen, Betriebsprüfung | B zuerst, C danach |
| `unfallversicherung` (neu, klein) | Anmeldung bei der BG, Stammdatenabruf, Lohnnachweis, Beitragsbescheid | alle |

Die Pauschsteuer von 2 % ist eine Regel der Lohnsteuer, auch wenn sie mit dem Beitragsnachweis an die Minijob-Zentrale geht. `sozialabgaben` beschreibt nur den Zahlweg und verweist darauf (0004, Abschnitt 2). Die UV-Jahresmeldung beruht auf § 28a SGB IV und läuft mit den DEÜV-Meldungen, sie gehört zu `sozialabgaben`.

### Minijob zuerst

- Eine Einzugsstelle, Pauschalsätze, kein Zusatzbeitrag je Kasse, kein Übergangsbereich, kaum Entgeltersatz. Der Rechner ist klein.
- Fast alle gemeinsamen Bausteine entstehen trotzdem: Lohnakte für mehrere Personen, Profil Unternehmen, Portal, Beitragsnachweis, DEÜV-Meldungen, BG.
- Für kleine Gesellschaften ist der Minijob die häufigste erste Einstellung.
- Fall C bringt danach Kassenwahl, Zusatzbeitrag, Übergangsbereich, PV-Merkmale, Unterbrechungen und Entgeltfortzahlung dazu. Das baut auf B auf.

### Gemeinsame Bausteine

| Baustein | heute | künftig |
|---|---|---|
| Akte | eine Akte je Modul und Person, `angaben/stammdaten.yaml` mit einem `arbeitnehmer` | eine Lohnakte je Arbeitgeber mit Ordner je Person, beide Module lesen dieselbe Akte (0003 sah die gemeinsame Profilvorlage für das zweite Modul vor) |
| Profil Unternehmen | `arbeitgeber` in den Ständen des GGF | eigene Stände-Datei: Name, Steuernummer, Betriebsnummer, Unternehmensnummer der BG, Gefahrtarifstelle, U1-Teilnahme je Jahr, Befreiung nach § 8 Abs. 3 BVV |
| Profil Beschäftigung | Steuermerkmale und Vertrag | dazu Art (Minijob, pflichtig, Übergangsbereich), Personengruppe, Beitragsgruppe, Tätigkeitsschlüssel, Einzugsstelle, RV-Befreiung, Kinder für die PV, weitere Beschäftigungen, Versicherungsnummer |
| Lohnjournal | eine Person, Lohnsteuerspalten | je Person, dazu Beitragsspalten und SV-Tage; Summen je Einzugsstelle für den Beitragsnachweis |
| Lohnkonto | je Person nach § 41 EStG | bleibt, ergänzt um die Entgeltunterlagen nach § 8 BVV |
| Verdienstabrechnung | Lohnsteuer | vollständig nach § 1 EBV mit Beiträgen und Netto |
| Fristen | Lohnsteuer-Anmeldung | Kalender aus Bankarbeitstagen für Beitragsnachweis und Zahlung, Meldefristen ab Ereignis |
| Änderungsanzeige | Stände, ELStAM, Tantieme | dazu Eintritt, Austritt, Grenzwechsel Minijob und Übergangsbereich, neue Kasse, neuer Zusatzbeitrag, Jahreswechsel mit neuen Werten |

### Was sich am Lohnsteuermodul ändern muss

1. **Mehrere Personen.** Die Anmeldung summiert über alle Beschäftigten mit Lohnsteuer nach ELStAM und setzt Kennzahl 86 auf deren Zahl. Heute steht dort fest 1 (`werkzeuge/lohnbelege.py`, `module/lohnsteuer-anmeldung/rechner.md`). Ob pauschal versteuerte Minijobs in Kennzahl 86 mitzählen, ist zu klären.
2. **Lohnkonto und DLS je Person.** Das Format der Digitalen LohnSchnittstelle trägt mehrere Arbeitnehmer, der Export schreibt heute einen.
3. **Rentenversicherte rechnen.** Die Felder `rentenversicherungspflichtig` und `arbeitslosenversichert` gibt es, geprüft sind sie nicht. Für Fall C braucht es Rechenfälle gegen die BMF-Testschnittstelle, auch zur Vorsorgepauschale gesetzlich Versicherter mit Zusatzbeitrag und PV-Merkmalen.
4. **Weichen.** Die Lücke `weitere-beschaeftigte` verweist dann auf `sozialabgaben` statt auf ein Lohnprogramm. Die Regel zur Pauschsteuer kommt dazu, mit der Folge, dass ein pauschal versteuerter Minijob nicht in die Anmeldung gehört.
5. **Migration.** Die bestehende Akte des GGF wandert in die neue Lohnakte, ohne dass gebuchte Monate neu gerechnet werden. Das braucht ein Werkzeug und einen Test.

Diese Änderungen berühren gemeinsame Werkzeuge. Nach 0004 Abschnitt 3 brauchen sie die Freigabe aller betroffenen Patinnen.

## 5. Grenzen

Bewusst draußen, mit Verweis an Lohnprogramm oder Steuerbüro, jeweils als `schwarm:luecke`:

| Fall | Warum draußen | Verweis |
|---|---|---|
| Statusfeststellung, Scheinselbständigkeit, Gesellschafter-Geschäftsführer mit Minderheit | Urteil im Einzelfall | Kriterien erklären, Statusfeststellungsverfahren nach § 7a SGB IV |
| Beschäftigung von Ehegatten und Kindern | Statusfrage und Kennzeichen | wie oben |
| Kurzarbeit, Saison-Kurzarbeitergeld | eigenes Verfahren der BA | Arbeitsagentur |
| Betriebliche Altersversorgung, Entgeltumwandlung | eigene Beitragsregeln | Steuerbüro |
| Pfändung, Abtretung | Zivilrecht, Pfändungstabelle | Steuerbüro oder Rechtsberatung |
| Dienstwagen, Sachbezüge, steuerfreie Zuschläge | wie im Lohnsteuermodul | Steuerbüro |
| Einmalzahlungen und März-Klausel | erst mit Fall C, wenn überhaupt | anfangs Verweis |
| Entsendung ins Ausland, A1 | selten, eigenes Recht | Krankenkasse oder DRV |
| Mehrfachbeschäftigung über der Grenze, GKV-Monatsmeldung | Zusammenrechnung mit fremden Arbeitgebern | Erklärung einholen, bei Zusammenrechnung Verweis |
| Azubis, Praktikanten, Werkstudenten, Rentner, Altersteilzeit, Wertguthaben | eigene Personengruppen und Sätze | später als Fälle in C |
| Privat versicherte Beschäftigte mit Zuschuss nach § 257 SGB V | erst mit Fall C | später |
| Sofortmeldebranchen | Zusatzpflicht | anfangs als `grenze`: Hinweis und Ausfüllhilfe für die Sofortmeldung, sonst nichts |
| Privathaushalte, Haushaltsscheck | anderer Arbeitgeber, anderer Weg | eigenes Modul, falls jemand es braucht |
| Kurzfristige Beschäftigung | Zeitgrenzen über das Kalenderjahr, anderer Beitragsgruppenschlüssel | Kandidat für einen zweiten Fall in B, anfangs `grenze` |
| Elternzeit, Mutterschutz, U2-Erstattung | Fall C | später |
| Insolvenz, Stundung von Beiträgen | Einzelfall | Einzugsstelle |

Der Agent reicht nichts ein und bedient das Portal nicht. Das schließen schon die Nutzungsbedingungen aus.

## 6. Bausteine und Aufwand

Aufwand grob in Arbeitstagen mit Agent, wie beim Lohnsteuermodul gemessen (Konzept bis Szenarien rund zehn Tage). S bis 2 Tage, M 3 bis 5, L 6 bis 10.

| Nr. | Baustein | Modul | Aufwand |
|---|---|---|---|
| 1 | Lohnakte je Arbeitgeber, Profile Unternehmen und Beschäftigung, Migration der bestehenden Akte | gemeinsam | L |
| 2 | Lohnsteuermodul auf mehrere Personen: Anmeldung, Kennzahl 86, Lohnkonto, DLS, Regel Pauschsteuer | `lohnsteuer-anmeldung` | M |
| 3 | Werte je Jahr als Quelle mit Fundstelle (Rechengrößen, Sätze, Minijob-Pauschalen, Faktor F) und Lesen der Stammdatendatei bei der Person | `sozialabgaben` | S |
| 4 | Beitragsrechner Minijob: Pauschalen, RV-Eigenanteil mit Mindestbemessung, Befreiung, Umlagen, Grenze und gelegentliches Überschreiten | `sozialabgaben` | M |
| 5 | Beitragsnachweis und Fälligkeitskalender als Ausfüllhilfe in Portalreihenfolge | `sozialabgaben` | S |
| 6 | DEÜV-Ausfüllhilfe: Anmeldung, Abmeldung, Jahresmeldung, UV-Jahresmeldung, mit Fristen aus der Änderungsanzeige | `sozialabgaben` | M |
| 7 | Inhalte Fall B: Fragen, Regeln, Begründungen, Quellen mit Schnappschuss, Lücken, Unterlagen, Stolpersteine, Fristen | `sozialabgaben` | M |
| 8 | Unfallversicherung: Anmeldung, Lohnnachweis als Ausfüllhilfe, Inhalte | `unfallversicherung` | S |
| 9 | Verdienstabrechnung nach § 1 EBV mit Beiträgen | gemeinsam | S |
| 10 | Szenario-Katalog B nach 0012, Rechenfälle aus Rundschreiben | `sozialabgaben` | M |
| 11 | Fall C: Rechner für hälftige Beiträge, PV-Merkmale, Sachsen, BBG mit SV-Tagen, Übergangsbereich | `sozialabgaben` | L |
| 12 | Fall C: Kassenwahl, Zusatzbeitrag je Kasse, Unterbrechungen, eAU, AAG-Erstattung, EEL als Ausfüllhilfen, Inhalte, Szenarien | `sozialabgaben` | L |
| 13 | Lohnsteuer für Rentenversicherte gegen die BMF-Testschnittstelle | `lohnsteuer-anmeldung` | S |

Bis Fall B einsatzbereit ist (1 bis 10): etwa 25 bis 35 Arbeitstage. Fall C (11 bis 13): weitere 15 bis 20.

## 7. Validierung ohne echten Fall

| Prüfquelle | was sie prüft | Grenze |
|---|---|---|
| **Cent-Beispiele der Rundschreiben**, vor allem das [Gemeinsame Rundschreiben zum Übergangsbereich vom 20.12.2022](https://www.minijob-zentrale.de/SharedDocs/Downloads/DE/Rundschreiben/Rundschreiben_Uebergangsbereich.pdf?__blob=publicationFile&v=5) mit 28 Beispielen (P) und die [Geringfügigkeits-Richtlinien vom 05.01.2026](https://www.minijob-zentrale.de/SharedDocs/Downloads/DE/Rundschreiben/Geringfuegigkeitsrichtlinien-2026.pdf?__blob=publicationFile) (P) | Formel und Rundung als Rechenfälle; Grenze, Zusammenrechnung und Überschreiten als Testfälle der Regeln | rechnen mit den Werten ihres Jahres. Der Rechner muss deshalb Werte je Jahr nehmen, wie der Lohnsteuerrechner Fassungen des PAP |
| **Beispiele im [Gemeinsamen Rundschreiben Meldeverfahren, Fassung 17.06.2026](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/10_Rundschreiben_SpV/50_meldeverfahren/gem_rs_meldeverf.pdf?__blob=publicationFile&v=10)** (P) | welche Meldung mit welchem Grund und welcher Frist; nach 0012 ist jedes amtliche Beispiel ein Szenario | keine Beträge |
| **Amtliche Rechner:** [Minijob-Rechner](https://www.minijob-zentrale.de/DE/fuer-gewerbetreibende/minijob-rechner), [Midijob-Rechner der Knappschaft-Bahn-See](https://www.kbs.de/SiteGlobals/Forms/Rechner/Midijobrechner/seite1/node.html), [Übergangsbereichsrechner der DRV](https://www.deutsche-rentenversicherung.de/DRV/DE/Experten/Arbeitgeber-und-Steuerberater/Gleitzone-Uebergangsbereich/uebergangsbereich_gleitzone) (alle P) | Beträge 2027 für ausgedachte Fälle | keine Schnittstelle, nur von Hand; am 29.12.2026 noch auf Stand 2026. Ergebnisse als Rechenfall mit Abrufdatum ablegen |
| **Szenario-Katalog nach 0012** mit den Standardpersonen `minijob`, `alleinerziehend-teilzeit` und `angestellt-ledig` aus `szenarien/personen.md` | Abläufe: Eintritt im Monat, Austritt, Grenzwechsel, Kassenwechsel, Jahreswechsel mit neuen Sätzen, später erfahrener Zusatzbeitrag | prüft unsere Auslegung, nicht die Praxis |
| **Pflichtenheft der Systemuntersuchung** | Prüfliste: welche Kriterien unser Rechner abdeckt und welche bewusst nicht | darf nur zitiert werden |
| **Kernprüfprogramm der DSRV, lokal** (optional) | ob die Schlüssel einer Meldung (Personengruppe, Beitragsgruppe, Tätigkeitsschlüssel) plausibel sind, an einem nur lokal erzeugten Datensatz | Lizenz nur für den eigenen Betrieb, Java; Aufwand M, Nutzen erst in C groß |
| **Testfall-Spende nach 0013** | echte Minijob-Abrechnungen aus Lohnprogrammen, Stufe 0 und 1 lokal, Stufe 2 verfremdet | braucht Menschen, die mitmachen. Minijobs sind häufig, die Chance ist gut |
| **Fachbegleitung** durch ein Lohnbüro | ob die Auslegung trägt, besonders zu Ausfüllhilfe und Betriebsprüfung | braucht einen Kontakt |

Reifegrad: Ohne echten Fall bleibt das Modul im Entwurf. „Erprobt“ ist es nach MODULWEG erst nach einem vollständigen Durchlauf bis zur Rückmeldung der Einzugsstelle. Ohne Portalzugang lassen sich die Ausfüllblätter nur gegen das Benutzerhandbuch prüfen, das die Masken beschreibt.

## 8. Kosten

| Posten | Betrag | wann |
|---|---|---|
| SV-Meldeportal | 36 € netto je drei Jahre | ab der ersten Meldung, von Jakob schon akzeptiert |
| ELSTER-Organisationszertifikat | kostenlos, für das Lohnsteuermodul schon vorhanden | |
| Betriebsnummer | keine Kosten genannt gefunden | einmal |
| Beiträge zur Berufsgenossenschaft | nach Gefahrtarif und Lohnsumme, kein Werkzeugpreis | jährlich |
| Stammdatendatei, Rundschreiben, Rechner der Träger | kostenlos | |
| Trust-Center-Zertifikat | 79 € netto, dann 49 € je Jahr | nur bei eigener maschineller Meldung, nicht vorgesehen |
| Systemuntersuchung | Prüfung gebührenfrei, Beratung über zehn Stunden 140 € je Stunde, der eigentliche Aufwand ist der Bau | nicht vorgesehen |
| Lohnprogramm | etwa 10 bis 30 € netto im Monat für bis zu fünf Beschäftigte, Übersicht in Abschnitt 9 | nur falls die Befreiung von der euBP ausläuft (Entscheidung 5) |

## 9. Wann der agentische Weg trägt

Ein systemgeprüftes Lohnprogramm für bis zu fünf Beschäftigte kostet laut Anbieterseiten etwa 120 bis 360 € netto im Jahr (Übersicht unten). Der agentische Weg spart das Geld, kostet aber Zeit am Portal und trägt das Risiko, dass ein Sonderfall übersehen wird. Wo die Grenze liegt, hängt weniger an der Zahl der Beschäftigten als daran, wie viel Sozialversicherung im Spiel ist und wie oft sich etwas ändert. Vorschlag (Einschätzung, keine Quelle):

| Lage | Agentischer Weg | Grund |
|---|---|---|
| Fall A: nur sozialversicherungsfreier Geschäftsführer | trägt | Lohnsteuer nach amtlichem PAP, kostenlos über Mein ELSTER, jeder Monat gleich. Ein Lohnprogramm bringt hier wenig |
| Fall B: dazu ein oder zwei Minijobs | trägt | Pauschalsätze, eine Einzugsstelle, wenige Ereignisse. Mehraufwand ist ein Ausfüllblatt im Portal je Monat |
| Fall C: wenige Pflichtversicherte ohne Besonderheiten | Grenze | geht, aber jede Krankheit, Elternzeit oder jeder Kassenwechsel löst Meldungen, eAU, Erstattungen und Bescheinigungen aus, und der Tippaufwand wächst mit jeder Person |
| Fall C mit Entgeltersatz, Einmalzahlungen, Azubis oder mehr als etwa drei Beschäftigten | Lohnprogramm | zu viele Sonderwege; ab 2028 verlangt die euBP wahrscheinlich ohnehin ein systemgeprüftes Programm (Abschnitt 1) |

Zwei Folgerungen:

1. **Die Schwelle gehört als Regel ins Modul**, mit Begründung und Status `ausgelegt`, nicht in das Urteil des Agenten im Einzelfall. Treffen ihre Merkmale zu, empfiehlt der Agent ausdrücklich ein Lohnprogramm und nennt, was dagegen spricht, weiterzumachen. Das entspricht „lieber unvollständig als falsch“ aus dem Manifest.
2. **Oberhalb der Schwelle bleibt das Werkzeug nützlich, in anderer Rolle:** als Zweitmeinung neben einem Lohnprogramm. Es rechnet die Abrechnung nach, macht Änderungen sichtbar, erklärt eine Zahl und erlaubt eine Vorjahresprobe ([Konzept Validierung mit Altfällen](validierung-mit-altfaellen.md)). Dafür braucht es einen Export des Lohnjournals aus dem Programm, das ist bei der Programmwahl mitzuprüfen.

### Etablierte Programme für Selbstbucher

Stand 29.12.2026. Systemprüfung laut [GKV-AG, zertifizierte Programme](https://gkv-ag.de/systemuntersuchung/zertifizierte-programme/) (P), Filter „Entgeltabrechnungssoftware“. Die Liste zeigt nur Hersteller, die der Veröffentlichung zugestimmt haben, und weist DEÜV, Beitragsnachweis, eAU oder AAG nicht als einzelne Module aus. Preise netto laut Herstellerseite, wenn nicht anders vermerkt. Die Zertifikate laufen fast alle im Lauf von 2027 aus und werden jährlich erneuert, die Liste ist vor einer Wahl neu zu prüfen.

| Programm | Einstieg | systemgeprüft bis | Plattform | Bemerkung |
|---|---|---|---|---|
| [Lexware Office Lohn & Gehalt](https://www.lexware.de/preise/) | 12,90 € im Monat, 25,90 € bei fünf Beschäftigten; eine [Aktionsseite](https://lohnabrechnungen.lexware.de/) nennt 9,90 € bis zwei | 31.05.2027 | Cloud, auch macOS | laut [Funktionsumfang 12.2026](https://office.lexware.de/app/uploads/lexware-office-lohn-funktionsumfang.pdf): Minijob, Mehrheitsgesellschafter, Meldungen, Beitragsnachweis, Lohnsteuer über ELSTER, UV-Lohnnachweis, eAU, AAG, EEL, DLS, euBP; Übergangsbereich dort nicht ausdrücklich genannt; monatlich kündbar |
| [Quick-Lohn](https://www.quick-lohn.de/preise/) | 18 € im Monat bis fünf Beschäftigte, jährlich abgerechnet | 30.04.2027 | Download, Betriebssystem nicht belegt | Schwerpunkt Baulohn, Variante für Handel und Dienstleistung; drei Monate Test |
| [DATALINE LOHN S](https://www.dataline.de/lohnsoftware/lohn-s/) | 229 € im Jahr, höchstens fünf Beschäftigte | 30.06.2027 | Windows | Meldungen, AAG, Lohnsteuer, euBP; die kleinere Variante [LOHN XS](https://www.dataline.de/lohnsoftware/lohn-xs/) ist nicht systemgeprüft und meldet nicht |
| [Sage Payroll](https://www.sage.com/de-de/sage-business-cloud/lohnabrechnung/preis/) | 20 € im Monat mit fünf Beschäftigten | unklar, gelistet ist „Sage HR Personalabrechnung“ | Cloud | vor einer Wahl beim Hersteller klären, ob die Prüfung das Produkt abdeckt |
| [Lexware lohn+gehalt](https://www.lexware.de/lohnprogramm-lohnsoftware/) | rund 360 € im Jahr (Händlerpreis brutto, Z) | 31.03.2027 | Windows | Desktop-Fassung |
| [Agenda](https://a.storyblok.com/f/290023826414423/x/cb63fc2fce/770115-preisuebersicht-personalwesen-kmu.pdf), [edlohn](https://www.edlohn.de/), [DATEV](https://www.datev.de/web/de/shop/produkt-details/lohn-und-gehalt-classic-41842), ADDISON | ab 50 € im Monat oder nicht veröffentlicht | geprüft | unterschiedlich | eher für Fachleute und Kanzleien; DATEV vertreibt überwiegend über Steuerberater |

Keine eigene Abrechnung, sondern Dienstleistung: Lohn bei sevdesk über einen Partner ([sevdesk](https://sevdesk.de/lohnabrechnung/)) und Lohnbits ([lohnbits.de](https://www.lohnbits.de/)), jeweils ab etwa 10 € je Beschäftigtem und Monat. Eine dauerhaft kostenlose systemgeprüfte Software für Kleinstbetriebe haben wir nicht gefunden. Das offene Projekt [openemployed](https://github.com/schlummer13/openemployed) (AGPL) nennt DEÜV-Meldungen und Beitragsnachweise, steht aber nicht in der Liste der geprüften Programme.

Für den Weg als Zweitmeinung zählt neben dem Preis der Export: Das Lohnjournal muss sich maschinenlesbar ausgeben lassen (CSV oder DLS). Bei Lexware Office sind DATEV- und DLS-Export genannt, ob das Lohnjournal als CSV kommt, ist in einem Testzugang zu prüfen. Nach den Daten wäre Lexware Office für einen Minijob und für bis zu zwei Beschäftigte die günstigste systemgeprüfte Wahl mit macOS, ab drei Beschäftigten liegen Quick-Lohn und DATALINE S gleichauf. Das ist ein Preisvergleich, keine Empfehlung eines Anbieters.

Gesellschafter einer Personengesellschaft (GbR, OHG, KG) beziehen keinen Arbeitslohn, sondern einen Gewinnanteil. Für sie selbst gibt es keine Lohnabrechnung. Hat die Personengesellschaft Beschäftigte, gilt dieselbe Tabelle.

## 10. Rückmeldung an Normenkontrollrat und Bürokratieentlastung

Beim Recherchieren zeigen sich Hürden, die für Kleinstarbeitgeber unverhältnismäßig sind und sich ohne Verlust an Datenqualität abbauen ließen. Sie eignen sich als Rückmeldung an den [Nationalen Normenkontrollrat](https://www.normenkontrollrat.bund.de) oder an die Verfahren der Bundesregierung zur Bürokratieentlastung. Welcher Kanal Eingaben von außen annimmt und in welcher Form, ist vor dem Einreichen zu klären.

| Hürde | Fundstelle | Vorschlag | Vergleich |
|---|---|---|---|
| Keine offene Rechenvorschrift für Beiträge, die Regeln stehen verstreut in Gesetz, BVV und Rundschreiben, das Pflichtenheft ist urheberrechtlich geschützt | Abschnitt 3 | maschinenlesbare, frei lizenzierte Rechenvorschrift mit Testschnittstelle | der Programmablaufplan des BMF mit [Testschnittstelle](https://www.bmf-steuerrechner.de) |
| Beitragssätze und Umlagen nur in der Stammdatendatei, deren Nutzungsbedingungen Veröffentlichung untersagen, obwohl die Kassen die Zusatzbeiträge veröffentlichen müssen | [§ 242 Abs. 5 SGB V](https://www.gesetze-im-internet.de/sgb_5/__242.html); Nutzungsbedingungen der Stammdatendatei | Stammdatendatei unter freier Lizenz | Open-Data-Gesetz, [§ 12a EGovG](https://www.gesetze-im-internet.de/egovg/__12a.html) |
| Elektronisch unterstützte Betriebsprüfung nur aus systemgeprüftem Programm, ohne kostenlosen amtlichen Weg und ohne Ausnahme für Kleinstbetriebe; Befreiung nur befristet | § 28p Abs. 6a SGB IV; § 8 Abs. 3 BVV; § 126 SGB IV | Übermittlung aus dem SV-Meldeportal oder dauerhafte Ausnahme für Arbeitgeber mit wenigen Beschäftigten | Mein ELSTER für die Lohnsteuer |
| Kein Import und keine Schnittstelle im SV-Meldeportal, Automatisierung untersagt | Nutzungsbedingungen Ziff. 10.3 | Import des eigenen DEÜV-Datensatzes mit Prüfung durch die Kernprüfung | ELSTER erlaubt Belegdaten aus eigener Software über ERiC |
| Portal kostet, obwohl die Pflicht gesetzlich ist | § 95a Abs. 6 SGB IV | kostenlos für Kleinstarbeitgeber | Mein ELSTER ist kostenlos |

Eine Rückmeldung wirkt stärker mit Belegen aus der Praxis: wie lange ein Monat am Portal dauert, was eine Betriebsprüfung ohne Programm verlangt hat. Diese Erfahrungen sammeln die Module als Stolpersteine. Eingereicht wird erst, wenn mindestens ein echter Durchlauf von Fall B dahintersteht.

## 11. Ausbaustufe: gemeinnütziges, systemgeprüftes Meldewerkzeug

Die Module dieses Konzepts übermitteln nichts. Eine spätere Ausbaustufe könnte ein offenes, kostenloses Lohn- und Meldewerkzeug unter einem gemeinnützigen Träger sein, das die Systemuntersuchung besteht und selbst meldet. Ziel: Kleinstbetriebe sparen die Kosten eines Lohnprogramms und die Zeit am Portal, und sie erfüllen die elektronisch unterstützte Betriebsprüfung, die mit dem Portal allein nicht geht. Ab 2028 könnte das der einzige kostenlose Weg sein, falls die Befreiung nicht verlängert wird (Abschnitt 1).

### Was dafür gilt

| Vorgabe | Inhalt | Quelle | Folge für ein offenes Projekt |
|---|---|---|---|
| Antragsteller | „Software-Ersteller“ beantragt und schließt die Vereinbarung | Gemeinsame Grundsätze § 22 DEÜV, Ziff. 2.1 (P) | braucht einen Träger als Rechtsperson ([Träger und Haftung](traeger-und-haftung.md)). Ob ein gemeinnütziger Träger mit offenem Quellcode angenommen wird, ist nicht geregelt und zu erfragen |
| Umfang | vollständiges Basismodul: Beitragsberechnung, Rückrechnung, Aufrollung, Entgeltunterlagen, Meldungen, Beitragsnachweise, Lohnnachweis, AAG, eAU, EEL, A1, euBP; Ausfüllhilfen „gleichermaßen“ | ebd. Ziff. 3.1, 4; [Pflichtenheft 2027.1](https://gkv-ag.de/wp-content/uploads/2026/12/Pflichtenheft_EA-2027.1.pdf), 654 Seiten (P) | der Umfang eines vollständigen Lohnprogramms, kein Teilprodukt für Minijobs |
| Ablauf | Pflichtenheft, Testaufgaben, Pilotprüfung bei mindestens zwei Arbeitgebern innerhalb von neun Monaten; entfällt nur für Eigenentwickler | ebd. Ziff. 2.3 (P) | ein Werkzeug für viele Betriebe ist keine Eigenentwicklung, die Pilotbetriebe müssen gefunden werden |
| Fortbestand | Qualitätskontrolle anlassbezogen, mindestens jährlich, mit neuer Mod-ID; neue Prüfung bei wesentlicher Änderung; bei negativem Ergebnis endet die Zulassung nach drei Monaten | ebd. Ziff. 2.5.1 (P); [§ 20 DEÜV](https://www.gesetze-im-internet.de/de_v/__20.html) (P) | jedes Jahr zum 01.01. eine geprüfte Fassung, unterjährige Änderungen dazu. Das ist die eigentliche Dauerlast |
| Gebühren | Prüfung grundsätzlich kostenfrei, zehn Beratungsstunden je Jahr inklusive, jede weitere 140 € netto | [GKV-AG, Preisgestaltung](https://gkv-ag.de/systemuntersuchung/preisgestaltung/) (P) | Geld ist nicht die Hürde, die Arbeit ist es |
| Übermittlung | eXTra per HTTPS an den Kommunikationsserver, signiert und verschlüsselt, Zertifikat des Trust-Centers zur Betriebsnummer | Gemeinsame Grundsätze Technik (P) | jeder Betrieb braucht ein Zertifikat, 79 € netto im ersten Jahr, dann 49 € ([Trust-Center](https://www.itsg.de/wp-content/uploads/Trust-Center-Nutzungsbedingungen-4.pdf), P). Ohne Klärung wäre das Werkzeug kostenlos, die Nutzung nicht |
| Fehlerprüfungen | festgelegte Prüfungen sind umzusetzen; Kernprüfprogramme kostenlos, aber nicht übertragbar | ebd. Ziff. 2.2 (P); [DSRV, Kernprüfung](https://www.dsrv.info/de/Navigation/20_Unsere_Verfahren/01_Nationaler_Datenaustausch/09_Kernpr%C3%BCfung/Kernpr%C3%BCfung_node.html) (P) | das Werkzeug lädt sie beim Betrieb, statt sie mitzuliefern; Lizenzfrage für diesen Weg klären |
| Werte | Abrechnungsprogramme verwenden die Stammdatendatei | § 95b, [§ 98a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__98a.html) (P) | zur Laufzeit laden wie in Abschnitt 3 |
| Lohnsteuer | Übermittlung an die Finanzverwaltung über die kostenlose, aber geschlossene Bibliothek ERiC; Programmhinweise nach § 87c AO | [§ 87c AO](https://www.gesetze-im-internet.de/ao_1977/__87c.html) (P) | eine geschlossene Komponente im offenen Werkzeug, wie bei jeder ELSTER-fähigen Software |
| Offener Quellcode | die Prüfung gilt für eine bestimmte Fassung mit Mod-ID | ebd. Ziff. 2.4, 2.5.1 (P) | geprüft ist nur der Build des Trägers. Geänderte Forks sind nicht geprüft und dürfen nicht melden; das muss im Werkzeug und in der Lizenz sichtbar sein |

### Was es bringen würde

- Kostenlos und offen für die Betriebe, für die ein Lohnprogramm im Verhältnis zur Lohnsumme am teuersten ist.
- Die euBP wäre für Kleinstbetriebe ohne kommerzielles Programm erfüllbar.
- Nachprüfbar wie die Lohnsteuerwerkzeuge: Regeln mit Herkunft, Rechenfälle, Szenarien, Prüfprotokolle.
- Lokale Schnittstelle für Agenten, ohne Portal und ohne Abtippen. Ein geprüftes Programm darf das, das Portal nicht.

### Was dagegen spricht

- Der Erstbau entspricht einem vollständigen Lohnprogramm. Nach unserer Einschätzung sind das mehrere Personenjahre und danach mindestens eine dauerhafte Stelle für Pflege, Jahreswechsel und Rückfragen der Kassen. Kommerzielle Anbieter tragen das über viele zahlende Kunden.
- Haftung: Ein Träger, der Meldesoftware herausgibt, steht für Fehler anders ein als ein Repository mit Erklärwerkzeugen. Das ist im Konzept [Träger und Haftung](traeger-und-haftung.md) noch nicht betrachtet.
- Abhängigkeit von Personen: Fällt die Pflege aus, endet die Zulassung nach drei Monaten, und alle Betriebe müssen kurzfristig wechseln.

### Der Weg dorthin

| Stufe | Inhalt | Prüfung nötig |
|---|---|---|
| 1 | Module dieses Konzepts: offener Beitragsrechner mit Rechenfällen, Ausfüllblätter für das Portal | nein |
| 2 | erst wenn das Projekt etabliert ist und genutzt wird: Anfrage bei GKV-AG und ITSG: Antragsberechtigung eines gemeinnützigen Trägers, Verteilung als offener Quellcode, Builds und Mod-ID, Kernprüfung, Zertifikatskosten für die Betriebe | nein |
| 3 | Rechner und Meldelogik an den Kriterien des Pflichtenhefts ausrichten und jedes Kriterium als erfüllt, offen oder bewusst ausgelassen führen | nein |
| 4 | mit Träger, Förderung und zwei Pilotbetrieben: Systemuntersuchung des Basismoduls, eigene Übermittlung, euBP | ja |

Ein anderer Weg zum selben Ziel: Die Träger erweitern das SV-Meldeportal um Import, Beitragsrechner und euBP (Abschnitt 10). Für die Allgemeinheit wäre das billiger als ein zweites Werkzeug. Beides schließt sich nicht aus. Die Rückmeldung kommt zuerst, und wenn sie nichts bewegt, ist das eigene Werkzeug die Antwort.

**Zeitpunkt (entschieden am 29.12.2026):** Zuerst etabliert sich das Projekt als offenes Projekt mit Nutzerinnen und Nutzern. Rückmeldungen, Anfragen mit Vorhaben und Anträge folgen danach, weil sie mit einer nachweisbaren Nutzung eher gehört werden. Reine Sachfragen, die ein Modul zum Bau braucht, etwa zur Lizenz der Stammdatendatei, sind davon nicht berührt.

## 12. Entscheidungen

Am 29.12.2026 hat Jakob alle Empfehlungen angenommen, 13 und 14 mit der Ergänzung zum Zeitpunkt.

1. **Zuschnitt nach 0004.** *Angenommen am 29.12.2026.* Statt der Module „Minijob“ und „sozialversicherungspflichtige Beschäftigung“ aus dem Konzept vom 24.12.2026 ein Modul `sozialabgaben` mit B und C als Fällen und ein kleines Modul `unfallversicherung`; die Pauschsteuer bleibt im Lohnsteuermodul. **Empfehlung:** so machen. Das folgt aus 0004, und das ältere Konzept wird mit einem Verweis auf dieses Dokument nachgezogen.
2. **Reihenfolge.** *Angenommen am 29.12.2026.* Erst die gemeinsame Lohnakte (Baustein 1 und 2), dann Fall B, Fall C erst mit einem echten oder gespendeten Fall. **Empfehlung:** so machen. Ohne die Akte für mehrere Personen passt keiner der Fälle, und C ohne Fall wäre viel ungeprüfte Fläche.
3. **Eine Lohnakte je Arbeitgeber.** *Angenommen am 29.12.2026.* Die bestehende Akte des Geschäftsführers wird zur Lohnakte der Gesellschaft mit einem Ordner je Person, beide Module lesen sie. **Empfehlung:** ja, mit Migrationswerkzeug und unveränderten gebuchten Monaten.
4. **Kein eigenes Melden.** *Angenommen am 29.12.2026.* Keine Systemuntersuchung, keine Automatisierung des Portals; das Werkzeug liefert Ausfüllblätter. Dazu eine unverbindliche Anfrage bei der GKV-AG, ob ein offenes Projekt überhaupt antragsberechtigt wäre und ob ein reines Rechenwerkzeug ohne Übermittlung unter § 95b fällt. **Empfehlung:** Ausfüllblätter bauen, Anfrage stellen, die Antwort als Quelle ablegen.
5. **Betriebsprüfung ab 2028.** *Angenommen am 29.12.2026.* Mit dem Portal allein ist die euBP nicht erfüllbar. **Empfehlung:** Im Modul als Lücke mit Bedingung führen, Befreiung nach § 8 Abs. 3 BVV als Schritt bei der ersten Einstellung aufnehmen, Verkündung des Pflegeneuordnungsgesetzes beobachten und im Herbst 2027 neu entscheiden, ob das Modul ab 2028 ein Lohnprogramm voraussetzt.
6. **Werte und Lizenz.** *Angenommen am 29.12.2026.* Allgemeine Werte (Rechengrößen, gesetzliche Sätze, Minijob-Pauschalen) stehen mit Fundstelle im Repository. Kassenwerte (Zusatzbeitrag, U1, U2) lädt das Werkzeug bei der Person aus der Stammdatendatei, ersatzweise trägt die Person sie mit Beleg ein. **Empfehlung:** so machen und bei der ITSG fragen, ob eine Weitergabe einzelner Werte zulässig ist.
7. **Validierung.** *Angenommen am 29.12.2026.* Rechenfälle aus den Rundschreiben mit den Werten ihres Jahres, Abgleich mit den Rechnern der Träger, Szenario-Katalog nach 0012 und ein Aufruf in den Discussions für Testfall-Spenden mit Minijob-Abrechnungen. Das Kernprüfprogramm erst mit Fall C. **Empfehlung:** so machen; der Aufruf geht raus, sobald das Ausfüllblatt für den Beitragsnachweis steht.
8. **Portalzugang.** *Angenommen am 29.12.2026.* Erst bei der ersten echten Einstellung (Betriebsnummer, BG, Portal, Befreiung), bis dahin gegen das Benutzerhandbuch bauen. Die Alternative wäre, Betriebsnummer und Zugang jetzt zu beantragen, um die Masken zu sehen; ob eine Gesellschaft ohne Beschäftigte eine Betriebsnummer bekommt, haben wir nicht geprüft. **Empfehlung:** warten, die Ausfüllblätter als ungeprüft kennzeichnen.
9. **Minijob anfangs nur mit Pauschsteuer 2 %.** *Angenommen am 29.12.2026.* Lohnsteuer nach ELStAM für Minijobber kommt mit Baustein 2. **Empfehlung:** ja, das hält den ersten Durchlauf klein.
10. **Patenschaft.** *Angenommen am 29.12.2026.* MODULWEG wünscht eine Patin mit eigenem Vorgang. **Empfehlung:** Jakob übernimmt vorläufig, das Modul trägt bis zum ersten echten Fall Reifegrad 1, und in der Discussion wird gezielt nach Fachbegleitung durch ein Lohnbüro und nach einer Testerin mit Minijob gesucht.
11. **Grenzen.** *Angenommen am 29.12.2026.* Die Liste in Abschnitt 5. **Empfehlung:** so übernehmen; kurzfristige Beschäftigung und Sofortmeldebranchen als `grenze` statt `aussen`, weil sie nah am Minijob liegen.
12. **Schwelle zum Lohnprogramm.** *Angenommen am 29.12.2026.* Die Tabelle aus Abschnitt 9 wird als Regel ins Modul übernommen, der Agent empfiehlt oberhalb ausdrücklich ein Programm und bietet das Werkzeug als Zweitmeinung an. **Empfehlung:** ja, die Schwelle nach dem ersten echten Fall B nachschärfen.
13. **Rückmeldung an Normenkontrollrat und Bürokratieentlastung.** *Entschieden am 29.12.2026: erst einreichen, wenn das Projekt etabliert ist und genutzt wird.* **Empfehlung war:** die Liste aus Abschnitt 10 pflegen und einreichen, sobald ein echter Durchlauf von Fall B dahintersteht; den Kanal vorher klären.
14. **Ausbaustufe Meldewerkzeug.** *Entschieden am 29.12.2026: als Perspektive aufnehmen, Reihenfolge wie in Abschnitt 11, Anfragen und Anträge erst nach der Etablierung.* Ein gemeinnütziges, systemgeprüftes Lohn- und Meldewerkzeug als Perspektive in die Roadmap aufnehmen, Stufen 1 bis 3 aus Abschnitt 11 jetzt mitdenken, Stufe 4 erst mit Träger, Förderung und Pilotbetrieben. **Empfehlung:** ja; die Anfrage aus Stufe 2 mit den Anfragen aus Entscheidung 4 und 6 bündeln.

## 13. Was vor dem Bau am Original zu prüfen ist

- Verkündung des Pflegeneuordnungsgesetzes: PV-Zuschlag, PV-Bemessungsgrenze, Befreiung bis 31.12.2027.
- Faktor F 2027: Berichtigung des Bundesanzeigers oder Begründung der abweichenden Zahl.
- Geringfügigkeitsgrenze 2027 im Bundesanzeiger.
- Ob pauschal versteuerte Minijobs in Kennzahl 86 der Lohnsteuer-Anmeldung zählen.
- Ob die Minijob-Zentrale bei neuen Sätzen einen neuen Dauer-Beitragsnachweis verlangt ([Minijob-Zentrale, Änderungen 2027](https://magazin.minijob-zentrale.de/minijob-2027-alle-aenderungen/), P, sagt nein).
- Rechenregeln aus Abschnitt 3 einzeln an BVV und Rundschreiben belegen, bevor sie in eine Regel mit Status `belegt` gehen.
- Antragsberechtigung für die Systemuntersuchung und Lizenz der Stammdatendatei (Anfragen aus Entscheidung 4 und 6).
- ~~Ob eine Gesellschaft nur mit beherrschendem Geschäftsführer schon jetzt Mitglied einer BG sein muss.~~ Geklärt am 29.12.2026: ja, ohne Beiträge, siehe Abschnitt 2.
