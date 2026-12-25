# Konzept: Wie Open-Source-Werkzeuge mit Haftung umgehen

- **Stand:** 25.12.2026
- **Anlass:** Wir nutzen selbst freie Werkzeuge (LstGen, PyYAML, openpyxl) und wollen später vielleicht über ERiC an ELSTER übermitteln. Wie regeln vergleichbare freie Projekte Haftung, Steuerberatungsrecht und die Herstellerpflichten nach § 87c AO?
- **Status der Inhalte:** recherchiert, nicht fachlich geprüft. Keine Rechtsberatung. Ergänzt die Konzepte [Träger und Haftung](traeger-und-haftung.md) und [Steuersoftware und StBerG](steuersoftware-und-stberg.md).

## Kurzfassung

1. **Die Haftungsausschlüsse der Lizenzen halten in Deutschland nicht.** Die Vollausschlüsse in AGPL, MIT und CC BY sind nach AGB-Recht unwirksam. Das vertritt das ifrOSS klar, ein Urteil dazu gibt es nicht. An ihre Stelle tritt das Gesetz. Bei unentgeltlicher Weitergabe ist das nach herrschender Auffassung das Schenkungsrecht: Haftung nur für Vorsatz und grobe Fahrlässigkeit, Mängel nur bei Arglist.
2. **Kaum ein freies Projekt formuliert mehr als die Lizenz.** Die besseren ergänzen einen Satz „keine Steuerberatung, prüfe vor der Übermittlung“. Das einzige mit vollständigen deutschen Bedingungen war der Steuerlotse des Bundes. Er hatte auch einen eigenen Abschnitt „Programmumfang (§ 87c AO)“.
3. **ERiC gehört nie ins Repo.** Die Lizenz erlaubt keine Weitergabe des Nutzungsrechts. Freie Projekte lassen ERiC von der Person selbst laden und binden es zur Laufzeit ein. Jede Installation oder jeder Fork braucht eine eigene Hersteller-ID.
4. **Wir hatten zwei Lizenzlücken.** Dem erzeugten Lohnsteuer-Rechner fehlte der MIT-Text von LstGen, inzwischen behoben. Und das BMF nennt für den PAP 2026 die Lizenz CC BY-ND 4.0, wir hatten ihn nur als amtliches Werk geführt.

## Werkzeuge, die wir nutzen

| Werkzeug | Lizenz | Haftung | Für uns |
|---|---|---|---|
| LstGen 0.7.1 (Einzelperson) | MIT | nur „AS IS“ | Keine Tests gegen BMF-Werte gefunden. Richtigkeit belegen wir selbst, mit Rechenfällen gegen die BMF-Testschnittstelle. Lizenztext jetzt in `werkzeuge/pap/THIRD-PARTY.md` |
| PyYAML | MIT | nur „AS IS“ | nichts zu tun |
| openpyxl | MIT | nur „AS IS“ | nichts zu tun |
| PAP 2026 des BMF | amtlich bekannt gemacht (§ 39b Abs. 6 EStG), Datenportal nennt CC BY-ND 4.0 | keine Angabe | siehe unten |
| BMF-Testschnittstelle | Nutzungsbedingungen | nur für Programmtests, keine Berechnungen für andere, keine gewerbliche Nutzung | So nutzen wir sie. Bei einem späteren Entgelt neu prüfen |

**Zum PAP:** Nach unserer Auslegung ist er eine amtliche Bekanntmachung nach § 5 Abs. 1 UrhG und damit frei. Dann ginge die CC-Angabe ins Leere. Gilt dagegen § 5 Abs. 2 UrhG, bestünde ein Änderungsverbot. Wir verändern die XML-Datei nicht. Ob der daraus erzeugte Code eine Bearbeitung wäre, ist offen. Für die XML-Fassung auf bmf-steuerrechner.de steht keine Lizenzangabe dabei.

## Vergleichbare freie Projekte

| Projekt | Träger | ELSTER | Was sie zur Haftung sagen |
|---|---|---|---|
| Steuerlotse und erica | DigitalService des Bundes, 2022 eingestellt | über ERiC, Person lädt ERiC selbst | Eigene AGB: Abschnitt zum Programmumfang nach § 87c AO, „keine Steuerberatungsleistungen“, Haftung nur bei Vorsatz und grober Fahrlässigkeit. Eingestellt, um Doppelungen mit einfachELSTER zu vermeiden |
| finamt | GmbH, AGPL | ERiC, Person lädt es selbst, ID der GmbH eingebaut | „does not constitute tax, legal, or accounting advice“, „Users are solely responsible for verifying all outputs before submission“. Forks brauchen eine eigene ID |
| haben | Einzelperson und Mitwirkende, AGPL | keine ID mitgeliefert, jede Installation ist Hersteller | fachliche Prüfung bleibt bei Person und Steuerberatung. „Eine offizielle Aussage der Finanzverwaltung zum Betrieb freier Software für andere gibt es nicht“ |
| eric-py, eric-rs | Einzelpersonen, Apache-2.0 | Bindungen an lokales ERiC | „best-effort, experimental“, „Use it at your own risk“ |
| accounti, OpenBilanz | Einzelpersonen, MIT | teils ERiC | „keine steuerliche Beratung“, „ersetzt keine Steuer- oder Rechtsberatung“ |
| Geierlein, Taxbird | Einzelperson, aufgegeben | alte Schnittstelle bzw. ID nur für unveränderte Quellen | nur der Lizenztext |
| GnuCash (de_DE) | Gemeinschaft, GPL | keine Übermittlung | nur der Lizenztext |
| netflation/payroll | Firma, MPL-2.0 | keine | „These are estimates, not tax advice.“ Bestes Vorbild für den Nachweis der Richtigkeit |
| HabuTax (USA) | GPL-2.0 | keine | Grundsatz „Fail loudly“: nicht abgedeckte Fälle brechen ab |

## Was wir übernehmen

**Rechtlich geboten**

| Maßnahme | Grund | Stand |
|---|---|---|
| Lizenztext von LstGen beilegen | MIT verlangt ihn | erledigt |
| PAP mit Quelle BMF und Lizenzangabe des Datenportals nennen | CC BY-ND, Vorsicht | erledigt in `werkzeuge/pap/README.md` |
| Abschnitt „Programmumfang und Grenzen (§ 87c AO)“ je Rechner, hervorgehoben | § 87c Abs. 2, ob er für reine Rechner gilt, ist offen | erledigt für den Lohnsteuer-Rechner (`module/lohnsteuer-anmeldung/rechner.md`) |
| Testprotokoll je Freigabe als Datei, fünf Jahre | § 87c Abs. 3. Ein Git-Tag allein ist kein Protokoll | erledigt: `pruefen.py --protokoll` |
| Vor ERiC: eigene Hersteller-ID, Lizenz annehmen, Datenschutzhinweise mit Bestätigung, Mindestversion, Supportweg | ERiC-Lizenz | erst bei Bedarf |

**Deutsche Haftungsklausel**, als Entwurf zur anwaltlichen Prüfung. Seit dem 25.12.2026 steht sie so im README und ist in `CONTRIBUTING.md` verankert. Die AGPL erlaubt in Ziffer 7 a ausdrücklich, Gewährleistung und Haftung abweichend von Ziffern 15 und 16 zu regeln. Die CC BY 4.0 lässt eine separate Erklärung zu.

> **Gewährleistung und Haftung.** Wir stellen Software und Inhalte unentgeltlich bereit. Für Fehler haften wir nur, wenn wir sie vorsätzlich oder grob fahrlässig verursacht haben. Wegen Sach- und Rechtsmängeln haften wir nur, wenn wir sie arglistig verschwiegen haben. Unberührt bleibt die Haftung für Schäden an Leben, Körper und Gesundheit, nach dem Produkthaftungsgesetz und aus übernommenen Garantien. Diese Regelung geht für Nutzer, für die deutsches Recht gilt, den Ziffern 15 und 16 der AGPL-3.0 und Abschnitt 5 der CC BY 4.0 vor.

Sie bildet nur das Gesetz ab und verzichtet auf „soweit gesetzlich zulässig“, das ifrOSS für intransparent hält. Unser README sagt heute „ohne Gewährleistung nach Maßgabe der Lizenzen“. Das trägt nach dieser Linie wenig. Ob eine Klausel im README Vertragsbestandteil wird, ist offen. Sie bindet außerdem nur für die Rechteinhaber, die sie erklären. Deshalb gehört sie auch in `CONTRIBUTING.md`, damit Mitwirkende ihr mit dem Beitrag zustimmen.

**Gute Gepflogenheiten**
- **Richtigkeit nachweisen wie netflation:** Tabelle mit Fallzahl und Herkunft der Sollwerte, Falldateien im Repo, ein Befehl zum Nachprüfen. Dazu die Prüftabellen aus dem PAP als Test ohne Netz.
- **Laut scheitern:** Ein Rechner bricht bei einem nicht abgedeckten Fall ab und nennt den Grund. Er rechnet nicht still weiter. Das passt zu den benannten Lücken aus Entscheidung 0006.
- **Kurzer Block im README:** keine Steuerberatung, gedacht für die eigene Angelegenheit, vor der Übermittlung prüfen. Er beschreibt den Zweck, schützt allein aber nicht vor dem StBerG.
- **ERiC-Regeln von haben und finamt:** nie ins Repo, ein Einrichtungsbefehl entpackt das selbst geladene Paket und protokolliert die Bestätigung der Lizenz, die Hersteller-ID kommt nur aus der Umgebung, Forks brauchen eine eigene.

## § 87c AO für reine Rechner

Die Gesetzesbegründung (BT-Drs. 18/7457) nennt Programme zur „Erhebung, die Verarbeitung (einschließlich der Übermittlung an Finanzbehörden) und die Nutzung“. Das spricht dafür, dass auch reine Rechner erfasst sind. Dieselbe Begründung knüpft den Anwendungsbereich der §§ 87b bis 87e aber an Fälle, in denen Daten nach amtlichem Datensatz zu übermitteln sind. Der Anwendungserlass sagt zu § 87c nichts Inhaltliches. Einen Fall, in dem ein Open-Source-Autor als Hersteller behandelt oder nach § 72a AO in Anspruch genommen wurde, haben wir nicht gefunden. Die Pflichten sind nach § 87c Abs. 6 rein öffentlich-rechtlich und schützen keine Dritten (BT-Drs. 18/8434). Nutzer leiten daraus also keine Ansprüche gegen uns ab.

Weil die Pflichten wenig kosten, erfüllen wir sie so, als ob sie gälten.

## Offen

- Gilt § 87c AO für reine Rechner? Literatur in Kommentaren war nicht zugänglich.
- Aktuelle Fassung der ERiC-Lizenz (liegt erst nach der Registrierung vor). Akzeptiert das Landesamt eine öffentlich sichtbare Hersteller-ID in freier Software?
- Kombinierte Verteilung von ERiC mit AGPL-Code bräuchte eine Zusatzerlaubnis nach Ziffer 7, der alle Mitwirkenden zustimmen.
- Wird eine Haftungsklausel im README Vertragsbestandteil?
- Lizenzstatus der XML-Fassung des PAP.
- Laut einer Fremdquelle (netflation) soll ab Januar 2027 nach einem BMF-Schreiben vom 04.12.2026 vorerst mit den Programmen für 2026 gerechnet werden. Das Schreiben selbst haben wir nicht gelesen. Es betrifft das Lohnmodul direkt.

## Belege

| Aussage | Quelle |
|---|---|
| Haftungsausschlüsse unwirksam, Schenkungsmaßstab | ifrOSS-FAQ, https://ifross.org/open-source-lizenzen-uebliche-haftungs-und-gewaehrleistungsausschluss-deutschland-wirksam. Sujecki, JurPC Web-Dok. 145/2005, https://www.jurpc.de/dokument/20050145 |
| Abweichende Haftungsregel erlaubt | AGPL-3.0, Ziffer 7 a |
| CC BY 4.0, Abschnitt 5 | https://creativecommons.org/licenses/by/4.0/legalcode.de |
| LstGen | https://github.com/jenner/LstGen |
| PAP 2026, Lizenzangabe | BMF-Datenportal, https://www.bundesfinanzministerium.de/Datenportal/Daten/frei-nutzbare-produkte/Anwendungen/Programmablaufplan-2026/Programmablaufplan-2026.html. § 39b Abs. 6 EStG, § 5 UrhG |
| Testschnittstelle | https://www.bmf-steuerrechner.de/interface/einganginterface.xhtml |
| ERiC | Entwickler-Infoseite, https://www.elster.de/elsterweb/infoseite/entwickler. Lizenzvertrag in Kopien Dritter (Fassung 2018, Release 41) |
| Steuerlotse | https://github.com/digitalservicebund/steuerlotse. Einstellung: https://digitalservice.bund.de/en/blog/tax-guide-for-pensions-is-terminated |
| finamt, haben | https://github.com/spaceoctahedron/finamt. https://github.com/Speicherstadt/haben |
| netflation/payroll | https://github.com/netflation/payroll |
| § 87c AO, Begründung | https://www.gesetze-im-internet.de/ao_1977/__87c.html. BT-Drs. 18/7457, https://dserver.bundestag.de/btd/18/074/1807457.pdf. BT-Drs. 18/8434, https://dserver.bundestag.de/btd/18/084/1808434.pdf |
