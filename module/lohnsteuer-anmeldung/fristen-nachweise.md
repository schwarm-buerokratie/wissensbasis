# Fristen und Nachweise

## Fristen

Fällt der letzte Tag auf einen Samstag, Sonntag oder gesetzlichen Feiertag, endet die Frist erst am nächsten Werktag (§ 108 Abs. 3 AO). Beispiel: Der 10.01.2027 ist ein Sonntag, die Frist endet am Montag, dem 11.01.2027.

```yaml schwarm:frist
id: anmeldung_abgeben
was: Lohnsteuer-Anmeldung elektronisch an das Finanzamt übermitteln
stichtag: 10. Tag nach Ende des Anmeldezeitraums, am Wochenende oder Feiertag der nächste Werktag
quellen: [estg-41a, ao-108]
folge: Wer zu spät anmeldet, riskiert einen Verspätungszuschlag (§ 152 AO). Wer gar nicht anmeldet, bekommt eine Schätzung.
```

```yaml schwarm:frist
id: lohnsteuer_zahlen
was: Lohnsteuer, Solidaritätszuschlag und Kirchensteuer an das Finanzamt zahlen
stichtag: 10. Tag nach Ende des Anmeldezeitraums, am Wochenende oder Feiertag der nächste Werktag
quellen: [estg-41a, ao-108, ao-240]
folge: Für die Zahlung per Überweisung gilt eine Schonfrist von drei Tagen, maßgeblich ist der Eingang beim Finanzamt (§ 240 Abs. 3 AO). Für die Abgabe der Anmeldung gibt es keine Schonfrist. Danach 1 % Säumniszuschlag je angefangenem Monat, gerechnet auf den auf volle 50 € abgerundeten Betrag. Mit einem SEPA-Lastschriftmandat zieht das Finanzamt pünktlich selbst ein.
```

```yaml schwarm:frist
id: lohnsteuerbescheinigung
was: Elektronische Lohnsteuerbescheinigung für das abgelaufene Jahr übermitteln
stichtag: 28.02. des Folgejahres, am Wochenende der nächste Werktag
quellen: [estg-41b, ao-108]
folge: Ohne Bescheinigung fehlen dem Finanzamt die Lohndaten für deine Einkommensteuererklärung. Verspätung kann ein Zwangs- oder Bußgeld nach sich ziehen.
```

```yaml schwarm:frist
id: elstam_anmeldung
was: Anmeldung für den ELStAM-Abruf
stichtag: vor der ersten eigenen Lohnabrechnung
quellen: [estg-39e]
folge: Ohne Abruf fehlen Steuerklasse und PKV-Beiträge. Ohne ELStAM muss nach Steuerklasse VI gerechnet werden, das kostet bis zur Korrektur deutlich mehr Lohnsteuer.
```

## Nachweise

Die Nachweise reicht niemand ein. Sie gehören zum Lohnkonto und müssen bei einer Lohnsteuer-Außenprüfung vorliegen.

```yaml schwarm:nachweis
id: lohnkonto
was: Lohnkonto für jedes Kalenderjahr
erklaerung: Kopf mit Vorname, Familienname, Geburtstag, Wohnort und Wohnung sowie den ELStAM mit dem Datum jeder Änderung. Je Abrechnung Zahltag und Lohnzahlungszeitraum, Barlohn und Sachbezüge getrennt, Lohnsteuer, steuerfreie Bezüge, dazu Soli und Kirchensteuer für die Lohnsteuerbescheinigung. Einen steuerfreien Sachbezug bis 50 € einzeln bezeichnen, mit Abgabezeitraum, Abgabeort und Entgelt, solange das Finanzamt nichts anderes zulässt (§ 4 Abs. 3 Satz 2 LStDV). Wird das Lohnkonto elektronisch geführt, muss die Gesellschaft es im Format der Digitalen LohnSchnittstelle bereitstellen können (siehe Aufbewahrung).
quellen: [estg-41, lstdv-4]
```

```yaml schwarm:nachweis
id: geschaeftsfuehrervertrag
was: Geschäftsführervertrag mit Gehalt und etwaigem Zuschuss zur Krankenversicherung
erklaerung: Belegt, dass Gehalt und Zuschuss im Voraus klar vereinbart sind und so durchgeführt werden. Dazu gehört bei einer Einpersonen-Gesellschaft eine Niederschrift des Gesellschafterbeschlusses und die Befreiung vom Verbot des Selbstkontrahierens (§ 35 Abs. 3, § 48 Abs. 3 GmbHG, § 181 BGB). Ohne solche Vereinbarung droht eine verdeckte Gewinnausschüttung (R 8.5 KStR).
```

```yaml schwarm:nachweis
id: elstam_ausdruck
was: Abgerufene ELStAM für jeden Monat, in dem sie sich ändern
erklaerung: Steuerklasse, Kinderfreibeträge, Kirchensteuermerkmal und PKV-Beiträge. In Mein ELSTER als Liste abrufbar.
```

```yaml schwarm:nachweis
id: uebertragungsprotokoll
was: Übertragungsprotokoll jeder Lohnsteuer-Anmeldung aus Mein ELSTER
erklaerung: Belegt Zeitpunkt und Inhalt der Anmeldung.
```

```yaml schwarm:nachweis
id: gesellschafterliste
was: Aktuelle Gesellschafterliste und Gesellschaftsvertrag
erklaerung: Belegt die Beteiligung und damit den Status als beherrschender Gesellschafter-Geschäftsführer.
```

```yaml schwarm:nachweis
id: verdienstabrechnung
was: Monatliche Verdienstabrechnung
erklaerung: Für den beherrschenden Gesellschafter-Geschäftsführer gibt es arbeitsrechtlich wohl keine Pflicht (§ 108 GewO gilt für Arbeitnehmer). Steuerlich sollen die ELStAM aber in der üblichen Lohnabrechnung stehen (§ 39e Abs. 5 Satz 2 EStG), und die Abrechnung ist der Buchungsbeleg für die Gehaltsbuchung. Deshalb jeden Monat erstellen und aufbewahren.
quellen: [estg-39e]
```

```yaml schwarm:nachweis
id: lohnsteuerbescheinigung
was: Elektronische Lohnsteuerbescheinigung je Jahr mit Übertragungsprotokoll, Ausdruck für den Geschäftsführer
erklaerung: Bis Ende Februar des Folgejahres über Mein ELSTER. Die Unterlagen dazu gehören zum Lohnkonto (§ 41 Abs. 1 Satz 10 EStG).
quellen: [estg-41b, estg-41]
```

## Aufbewahrung

Alle Fristen beginnen mit dem Ende des Kalenderjahres, in dem die letzte Eintragung gemacht oder der Beleg entstanden ist. Sie laufen nicht ab, solange die Festsetzungsfrist für die Steuer noch offen ist, etwa wegen einer Außenprüfung (§ 147 Abs. 3 Satz 5 AO). Am einfachsten bewahrt man alles zum Lohn zehn Jahre auf.

| Unterlage | Frist | Grundlage |
|---|---|---|
| Lohnkonto, Unterlagen zur Lohnsteuerbescheinigung | bis Ende des sechsten Folgejahres | § 41 Abs. 1 Satz 9 und 10 EStG |
| Verdienstabrechnungen und andere Buchungsbelege | 8 Jahre (seit 2025) | § 147 Abs. 1 Nr. 4, Abs. 3 AO |
| Verfahrensdokumentation, Bücher | 10 Jahre | § 147 Abs. 1 Nr. 1, Abs. 3 AO |
| ELStAM-Listen, Übertragungsprotokolle, Schriftverkehr | 6 Jahre | § 147 Abs. 1 Nr. 2 bis 5, Abs. 3 AO |
| Geschäftsführervertrag, Gehaltsbeschlüsse | Vertragsdauer plus 10 Jahre (Empfehlung) | |

```yaml schwarm:frist
id: aufbewahrung
was: Lohnunterlagen aufbewahren, elektronisch erzeugte im Ursprungsformat, maschinell auswertbar und gegen unbemerkte Änderung geschützt
stichtag: siehe Tabelle, gerechnet ab Ende des Kalenderjahres
quellen: [estg-41, ao-147, ao-146, gobd]
folge: Fehlen Unterlagen oder sind sie nachträglich änderbar, kann das Finanzamt die Buchführung verwerfen und schätzen (§ 158 AO, § 162 AO). Die Gesellschaft haftet für zu wenig abgeführte Lohnsteuer (§ 42d EStG).
```

```yaml schwarm:nachweis
id: dls_export
was: Lohnkonto im Format der Digitalen LohnSchnittstelle (DLS)
erklaerung: Pflicht für jedes elektronisch geführte Lohnkonto, unabhängig vom Programm, also auch für eine Tabelle oder ein eigenes Skript (§ 4 Abs. 2a LStDV, BMF-Schreiben vom 26.05.2017). Ein Datenbestand je Jahr aus index.xml und CSV-Dateien nach der Datensatzbeschreibung des BZSt. Ohne DLS entfällt die Vermutung, dass die Buchführung richtig ist (§ 158 Abs. 2 Nr. 2 AO). Auf Antrag kann das Betriebsstättenfinanzamt zur Vermeidung unbilliger Härten eine andere auswertbare Form zulassen. Im Modul erzeugt ihn `werkzeuge/lohn_dls.py` (rechner.md).
quellen: [lstdv-4, bmf-dls-2017, bzst-dls]
```

```yaml schwarm:nachweis
id: verfahrensdokumentation
was: Kurze Verfahrensdokumentation zur Lohnabrechnung
erklaerung: Beschreibt, wer wann womit abrechnet, wo die Dateien liegen, wie sie gegen Änderung geschützt und gesichert werden und welche Programmversion in welchem Jahr gerechnet hat. Bei einer Person und einem festen Gehalt reichen wenige Seiten (GoBD Rz. 151 bis 155). Die Vorlage `vorlagen/lohnakte/verfahrensdokumentation.md` legt `akte.py neu lohn` mit an.
quellen: [gobd]
```
