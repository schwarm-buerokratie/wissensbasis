# Konzept: Träger und Haftung je Ausbaustufe

- **Stand:** 25.12.2026
- **Anlass:** Entscheidung 0006 hält fest, was das Projekt zusagt. Offen blieb, welche Haftung das Projekt selbst trifft, heute und in späteren Ausbaustufen, und ob ein gemeinnütziger Träger etwas ändert.
- **Status der Inhalte:** recherchiert, nicht fachlich geprüft. Keine Rechtsberatung. Belege mit Fundstelle stehen am Ende, alle abgerufen am 25.12.2026.

## Kurzfassung

1. **Das Produkthaftungsgesetz ist für unsere Module ein kleineres Thema als gedacht.** Es ersetzt keine reinen Vermögensschäden wie eine falsch berechnete Steuer oder Säumniszuschläge. Es ersetzt auch keine Daten, die ganz oder teilweise beruflich genutzt werden, und nur Schäden natürlicher Personen. Eine GmbH oder UG als Nutzerin hat daraus keinen Anspruch.
2. **Das größere Risiko für einen gehosteten Agenten ist das Steuerberatungsgesetz.** Es gilt auch für unentgeltliche Hilfe. Das behandelt schon 0006.
3. **Ein Projekt ohne Rechtsform kann eine GbR sein**, mit persönlicher Haftung aller Gesellschafter. Das ist der stärkste Grund für einen Träger, schon bevor es einen Dienst gibt.
4. **Gemeinnützigkeit allein schützt nicht vor der Produkthaftung.** Es kommt darauf an, ob eine Geschäftstätigkeit vorliegt. Eine Gebühr, auch eine kostendeckende, ist sehr wahrscheinlich eine.
5. **Open Source ist kein eigener gemeinnütziger Zweck.** Tragfähig ist die Volksbildung, ergänzend Verbraucherberatung und Verbraucherschutz, so wie bei OKF und FSFE.

## Was die Produkthaftung erfasst

Seit 09.12.2026 gilt das neue ProdHaftG (BGBl. 2026 I Nr. 321). Für vorher in Verkehr gebrachte Produkte gilt das alte Gesetz weiter.

| Schaden | Ersetzt? |
|---|---|
| Tod, Körper, Gesundheit, auch anerkannte psychische Beeinträchtigung | ja |
| Sachen, außer dem Produkt selbst und ausschließlich beruflich genutzten Sachen | ja |
| Vernichtete oder beschädigte Daten, die nicht beruflich genutzt werden | ja, neu |
| Daten, die auch nur teilweise beruflich genutzt werden | nein |
| Reine Vermögensschäden (falsche Steuer, Zuschläge, Nachzahlungen) | nein |
| Schäden juristischer Personen | nein, nur natürliche Personen |

Es gibt keinen Selbstbehalt und keine Höchstgrenze mehr. Ein Haftungsausschluss in Lizenz oder AGB ist gegenüber dem Geschädigten unwirksam. Vertragliche Ansprüche und die §§ 823 ff. BGB bestehen daneben weiter, für sie gilt diese Tabelle nicht.

**Ausnahme für freie Software:** Das Gesetz erfasst Software nicht, die außerhalb einer Geschäftstätigkeit entwickelt oder bereitgestellt wird. Organisationen ohne Erwerbszweck handeln nach den Erwägungsgründen grundsätzlich nicht geschäftlich. Die Ausnahme endet, wenn Software gegen einen Preis bereitgestellt wird oder gegen personenbezogene Daten, die für mehr als Sicherheit, Kompatibilität oder Interoperabilität genutzt werden. Eine Geschäftstätigkeit kann auch unentgeltlich sein, etwa bei Sponsoring. Wer freie Software geschäftlich in ein eigenes Produkt einbaut, haftet selbst, der ursprüngliche Autor nicht.

**Markdown-Module sind wohl kein Produkt.** Die Erwägungsgründe nehmen Informationen und „den reinen Quellcode“ aus. Ob direkt ausführbare Python-Skripte darunter fallen, ist offen. Darauf bauen wir nicht.

## Die Stufen im Überblick

| Stufe | Produkthaftung | Hauptrisiko | Haltung des Projekts |
|---|---|---|---|
| 1. Repo mit Modulen und lokalen Werkzeugen, kostenlos | ausgenommen, keine Geschäftstätigkeit | gering. Vertrag und Delikt, Haftung beim Verschenken gemildert (§§ 521, 524 BGB) | so wie heute |
| 2. Gehosteter Agent | SaaS kann Produkt sein. Ausnahme hängt an der Geschäftstätigkeit | StBerG, auch unentgeltlich. Dazu DSGVO | erst nach Klärung mit einer Fachperson für Berufsrecht |
| 3. Speicherdienst gegen Gebühr | sehr wahrscheinlich erfasst, aber nur für privat genutzte Daten natürlicher Personen | Vertrag (§ 280 BGB, Verschulden vermutet) und Art. 82 DSGVO, auch für Vermögensschäden | Haftung bewusst übernehmen und durch Infrastruktur und Versicherung klein halten |

## Freiwillige Datenspende (Stufe 2)

Jakob schlägt vor: Wer Daten bereitstellt, tut das völlig freiwillig. Alle Funktionen bleiben auch ohne Freigabe verfügbar. Dann ist es eine Spende, keine Bezahlung mit Daten.

**Was dafür spricht:** Richtlinie und Gesetzesbegründung knüpfen an eine Bereitstellung „gegen“ Daten an, englisch „in exchange for“. Fehlt jede Gegenleistung, fehlt der Austausch. Der Cyber Resilience Act stellt ähnlich darauf ab, ob Daten „als Bedingung für die Nutzung“ verlangt werden. Auch das Kopplungsverbot der DSGVO (Art. 7 Abs. 4) ist damit erfüllt. Literatur zu genau dieser Frage gibt es noch nicht, es bleibt Auslegung.

**Was dagegen spricht:**
- Das BGB ist strenger. Bei Verbraucherverträgen genügt für „Bezahlen mit Daten“, dass jemand die Verarbeitung zulässt, eine Gegenleistung braucht es nicht (Begründung zu § 312 Abs. 1a BGB). Das gilt allerdings nur, wenn ein Unternehmer anbietet.
- Werden gespendete Daten für Training oder Produktverbesserung genutzt, ist das genau der Zweck, den die Ausnahme nicht abdeckt. Das wäre das stärkste Argument für eine Geschäftstätigkeit.

**Gestaltung, wenn wir es so machen:**
- Opt-in, standardmäßig aus, getrennt von Download und Nutzung.
- Kein Vorteil für Spendende, keine Funktion hinter der Spende.
- Möglichst anonymisiert, Zweck je Einwilligung einzeln benannt, jederzeit widerrufbar.
- Die Nutzung für Training gesondert klären, bevor wir sie anbieten.

## Speicherdienst: Haftung übernehmen und klein halten (Stufe 3)

Jakob hält es für akzeptabel, dass der Träger beim Speicherdienst für Datenverlust haftet. Das Risiko soll eine sehr gute Infrastruktur klein halten. Die Recherche stützt das. Eine weitgehende Haftungsfreistellung ginge ohnehin nicht, weil sichere Aufbewahrung die Kernpflicht eines solchen Vertrags ist.

**Was sich vertraglich begrenzen lässt:**
- Nicht begrenzbar: Vorsatz, grobe Fahrlässigkeit, Leben, Körper, Gesundheit (§ 309 Nr. 7, § 276 Abs. 3 BGB).
- Bei wesentlichen Pflichten ist eine Begrenzung auf vorhersehbare, vertragstypische Schäden möglich, wenn die Klausel die Pflichten verständlich beschreibt (BGH VIII ZR 337/11). Das Schlagwort „Kardinalpflichten“ allein ist intransparent.
- Gegenüber Verbrauchern bleiben die §§ 327 ff. BGB zwingend. Die Begrenzung von Schadensersatz richtet sich dort nach AGB-Recht.

**Was das Risiko praktisch senkt:**
- Verschlüsselte Sicherungen an mehreren Standorten, regelmäßige Wiederherstellungstests.
- Rechenzentrum mit ISO 27001 oder BSI-C5-Testat, Vertrag zur Auftragsverarbeitung.
- IT-Vermögensschadenhaftpflicht und Cyberversicherung.
- Die Person behält immer eine lokale Kopie. Das sieht `akte.py sichern` schon vor, der Dienst ist nur ein weiteres Ziel.

**Steuerlich** ist der Dienst ein wirtschaftlicher Geschäftsbetrieb, kaum ein Zweckbetrieb (§§ 64, 65 AO). Bis 50.000 € Bruttoeinnahmen im Jahr fallen keine Körperschaft- und Gewerbesteuer an. Prägt der Dienst den Träger, ist die Gemeinnützigkeit gefährdet. Dann wäre eine eigene Betriebsgesellschaft zu prüfen. Laut Anwendungserlass zu § 52 AO tragen Internetvereine über die Volksbildung, nicht aber die Bereitstellung von Infrastruktur als Zweck.

## Träger und Rechtsform

**Heute:** Arbeiten mehrere Leute nach gemeinsamem Willen am Projekt und treten nach außen auf, kann eine GbR entstehen (§ 705 BGB). Ihre Gesellschafter haften persönlich als Gesamtschuldner (§ 721). Einzelne Pull Requests begründen das wohl nicht. Ab einem festen Kernteam wird es wahrscheinlicher.

| Form | Abschirmung | Gründung | Bemerkung |
|---|---|---|---|
| e.V. | Vereinsvermögen haftet, Ehrenamtsprivileg | 7 Mitglieder, Satzung, Register, kein Kapital | naheliegend für Stufe 1 und 2 |
| gGmbH | nur Gesellschaftsvermögen | 25.000 € Stammkapital, Notar | passt, wenn der Speicherdienst ausgegliedert wird |
| gUG | wie GmbH | ab 1 €, Rücklagenpflicht | günstiger Einstieg, gleiche Pflichten wie GmbH |
| Stiftung | Stiftungsvermögen haftet | Anerkennung, gesichertes Vermögen | für uns zu schwer |

Am Steuerberatungsgesetz ändert keine dieser Formen etwas. Befugt ist nur eine anerkannte Steuerberatungsgesellschaft, und ein Verein darf Mitgliedern nur helfen, wenn das nicht seine Hauptaufgabe ist (§ 4b StBerG). Auch bei der Produkthaftung stehen e.V. und gGmbH praktisch gleich. Einzelheiten und der Vergleich mit kommerziellen Anbietern: [Steuersoftware und StBerG](steuersoftware-und-stberg.md).

Ehrenamtliche Vorstände eines Vereins haften dem Verein nur bei Vorsatz oder grober Fahrlässigkeit, wenn sie höchstens 3.300 € im Jahr bekommen (§ 31a BGB). Gegenüber Dritten können sie Freistellung verlangen, was nur hilft, wenn der Verein Vermögen hat. Für Geschäftsführer einer GmbH gilt das nicht. Eigenes deliktisches Verschulden bleibt in jeder Form.

**Zweck:** Volks- und Berufsbildung (§ 52 Abs. 2 Nr. 7 AO) als Hauptzweck, Verbraucherberatung und Verbraucherschutz (Nr. 16) ergänzend. Nr. 16 deckt die Hilfe für Firmen nicht. Bürgerschaftliches Engagement (Nr. 25) trägt nicht allein. Vorbilder: OKF Deutschland und FSFE fördern freie Software und Wissen über Volksbildung, Wissenschaft und bürgerschaftliches Engagement. Die Satzung sollte vorab mit dem Finanzamt abgestimmt werden (§ 60a AO).

**Gründer mit eigener Gesellschaft:** Der Träger darf Mitgliedern und Gesellschaftern nichts zuwenden und niemanden durch zweckfremde Ausgaben begünstigen (§ 55 AO). Praktisch heißt das:
- Die Gesellschaft des Gründers nutzt nur, was alle zu denselben Bedingungen nutzen.
- Leistungen zwischen Träger und Gesellschaft sind schriftlich vereinbart und fremdüblich.
- Die Entwicklung folgt den Vorgängen der Mitwirkenden, nicht dem Bedarf einer Gesellschaft.

## Offen, mit Fachpersonen zu klären

1. StBerG für einen gehosteten Agenten und für begleitete Vorgänge. Das zuerst.
2. Ob Python-Quelltext „reiner Quellcode“ im Sinne der Erwägungsgründe ist.
3. Datenspende für Training oder Produktverbesserung, mit DSGVO und §§ 327 ff. BGB.
4. Ob schon heute eine GbR oder ein nicht eingetragener Verein besteht, und ab wann ein Träger nötig ist.
5. Satzungszweck, vorab mit dem Finanzamt.
6. AGB, Vertragstyp, Versicherung und GoBD-Anforderungen des Speicherdienstes. Zur GoBD-Seite siehe das Konzept zur Aktenspeicherung.
7. Steuerliche Gestaltung zwischen Träger und Gesellschaften von Mitwirkenden.
8. Pflichten und Haftung als Hersteller von ELSTER-Software (§§ 72a, 87c AO), bevor ein Werkzeug selbst über ERiC übermittelt.

## Belege

| Aussage | Quelle |
|---|---|
| Schadensarten, natürliche Person | § 1 Abs. 1 ProdHaftG, BGBl. 2026 I Nr. 321, https://www.recht.bund.de/bgbl/1/2026/321/regelungstext.pdf. Art. 6 RL (EU) 2024/2853, https://eur-lex.europa.eu/eli/dir/2024/2853/oj/deu |
| Daten auch teilweise beruflich genutzt | BT-Drs. 21/4297, S. 25, https://dserver.bundestag.de/btd/21/042/2104297.pdf. ErwG 22 RL |
| Reine Vermögensschäden nicht erfasst | BT-Drs. 21/4297, S. 43 |
| Kein Selbstbehalt, keine Höchstgrenze | BT-Drs. 21/4297, S. 19. § 18 ProdHaftG (keine Abbedingung) |
| Freie Software außerhalb Geschäftstätigkeit | § 2 Abs. 1 Nr. 3 ProdHaftG. Art. 2 Abs. 2, ErwG 14, 15 RL. BT-Drs. 21/4297, S. 26 |
| Unentgeltliche Geschäftstätigkeit | ErwG 26 RL. EuGH C-203/99 (Veedfald) |
| Informationen und reiner Quellcode, SaaS | ErwG 13 RL |
| Spenden, Bedingung für die Nutzung | ErwG 15, 18 VO (EU) 2024/2847 (CRA), https://eur-lex.europa.eu/eli/reg/2024/2847/oj |
| Bezahlen mit Daten ohne Gegenleistung | BT-Drs. 19/27653, S. 35 f., https://dserver.bundestag.de/btd/19/276/1927653.pdf |
| Kopplungsverbot | Art. 7 Abs. 3 und 4, ErwG 42, 43 DSGVO |
| AGB-Grenzen | §§ 276 Abs. 3, 307 Abs. 2 Nr. 2, 309 Nr. 7 BGB. BGH, 18.07.2012, VIII ZR 337/11 |
| GbR und Haftung | §§ 705, 721 BGB, https://www.gesetze-im-internet.de/bgb/ |
| Ehrenamtsprivileg | § 31a BGB |
| Gemeinnützige Zwecke, Internetvereine | § 52 AO, AEAO zu § 52, https://ao.bundesfinanzministerium.de/ao/2026/Abgabenordnung/Zweiter-Teil/Dritter-Abschnitt/Paragraf-52/inhalt.html |
| Selbstlosigkeit | § 55 AO, AEAO zu § 55 |
| Geschäftsbetrieb, Zweckbetrieb, Besteuerungsgrenze | §§ 14, 64, 65 AO |
| Vorbilder | Satzung OKF Deutschland § 2, https://okfn.de/files/documents/01_OKF-Satzung_neu.pdf. Satzung FSFE § 2, https://fsfe.org/about/legal/Constitution.de.pdf |
