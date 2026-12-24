# Fristen und Nachweise

## Fristen

```yaml schwarm:frist
id: anmeldung_abgeben
was: Lohnsteuer-Anmeldung elektronisch an das Finanzamt übermitteln
stichtag: 10. Tag nach Ende des Anmeldezeitraums
quellen: [estg-41a]
folge: Wer zu spät anmeldet, riskiert einen Verspätungszuschlag (§ 152 AO). Wer gar nicht anmeldet, bekommt eine Schätzung.
```

```yaml schwarm:frist
id: lohnsteuer_zahlen
was: Lohnsteuer, Solidaritätszuschlag und Kirchensteuer an das Finanzamt zahlen
stichtag: 10. Tag nach Ende des Anmeldezeitraums
quellen: [estg-41a, ao-240]
folge: Für die Zahlung per Überweisung gilt eine Schonfrist von drei Tagen, maßgeblich ist der Eingang beim Finanzamt (§ 240 Abs. 3 AO). Für die Abgabe der Anmeldung gibt es keine Schonfrist. Danach 1 % Säumniszuschlag je angefangenem Monat, gerechnet auf den auf volle 50 € abgerundeten Betrag. Mit einem SEPA-Lastschriftmandat zieht das Finanzamt pünktlich selbst ein.
```

```yaml schwarm:frist
id: lohnsteuerbescheinigung
was: Elektronische Lohnsteuerbescheinigung für das abgelaufene Jahr übermitteln
stichtag: 28.02. des Folgejahres
quellen: [estg-41b]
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
erklaerung: Je Monat Bruttolohn, steuerpflichtiger Zuschuss, Lohnsteuer, Soli, Kirchensteuer und die verwendeten ELStAM. Eine Tabelle reicht, sie muss bis zum Ende des sechsten Folgejahres aufbewahrt werden (§ 41 Abs. 1 Satz 9 EStG). Was hineingehört, regelt § 4 LStDV.
```

```yaml schwarm:nachweis
id: geschaeftsfuehrervertrag
was: Geschäftsführervertrag mit Gehalt und etwaigem Zuschuss zur Krankenversicherung
erklaerung: Belegt, dass Gehalt und Zuschuss vorher klar vereinbart sind. Ohne Vereinbarung droht eine verdeckte Gewinnausschüttung.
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
