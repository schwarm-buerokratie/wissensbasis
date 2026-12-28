# Regeln

Jede Regel ergibt ja oder nein. Eine Bedingung über ein Feld, das nicht gefragt wurde (etwa `sperrminoritaet` bei mindestens 50 %), gilt als nicht erfüllt. Format und Operatoren: [Entscheidung 0001](../../entscheidungen/0001-modulformat-erster-entwurf.md).

Die Beträge selbst ermittelt keine Regel, sondern der Rechner nach dem amtlichen Programmablaufplan ([rechner.md](rechner.md)).

Jede Regel trägt einen Status ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)): `belegt` heißt, sie steht so in der Quelle, die Belege nennen Fundstelle und Zitat. `ausgelegt` heißt, sie ist aus Quellen abgeleitet, der Weg steht in [begruendungen.md](begruendungen.md). `vermutet` heißt, sie ist plausibel, aber nicht belegt. Wendest du eine Regel an, die nicht `belegt` ist, sag das der Person.

`rolle: weiche` steht bei Regeln, die über den Zweig entscheiden ([Entscheidung 0008](../../entscheidungen/0008-relevante-regeln-finden.md)). Hier sind es `beherrschend` und `modul_passt`: Ergibt eine nein, endet das Modul. Werte sie vor allen anderen Regeln aus.

## Ist der Geschäftsführer beherrschend?

```yaml schwarm:regel
id: beherrschend
rolle: weiche
wenn:
  eine:
    - beteiligung_prozent >= 50
    - sperrminoritaet == ja
status: ausgelegt
begruendung: ggf-status
quellen: [bsg-2018-ggf, bmf-vorsorgepauschale-2025]
wenn_ja: Du kannst als Gesellschafter alle Beschlüsse verhindern, die dir nicht passen. Nach der Rechtsprechung des Bundessozialgerichts bist du damit selbständig und nicht über die Gesellschaft sozialversichert.
wenn_nein: Mit weniger als 50 % und ohne echte Sperrminorität bist du in der Regel abhängig beschäftigt und sozialversicherungspflichtig. Das Modul endet hier. Dafür braucht es Meldungen an die Krankenkasse und ein systemgeprüftes Programm.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: bsg-2018-ggf, schnappschuss: '5f984e17faf9'}
  - {von: jakobwowy, am: 2026-12-26, gegen: bmf-vorsorgepauschale-2025, schnappschuss: 'fa23a3cf264d'}
```

## Passt das Modul?

```yaml schwarm:regel
id: modul_passt
rolle: weiche
wenn:
  alle:
    - rechtsform in [gmbh, ug]
    - beherrschend == ja
    - weitere_beschaeftigte == nein
    - rentenversicherungspflichtig == nein
    - sonderverguetungen == nein
status: ausgelegt
begruendung: fall-a-umfang
quellen: [stberg-2, lstdv-1]
wenn_ja: Fall A. Die Gesellschaft meldet nur Lohnsteuer an, alles geht kostenlos über Mein ELSTER. Du darfst das als Geschäftsführer in eigener Sache selbst machen.
wenn_nein: Dieser Fall geht über das Modul hinaus. Weitere Beschäftigte brauchen Meldungen an die Sozialversicherung, Sonderbestandteile wie Dienstwagen oder Pensionszusage brauchen eigene Regeln. Bis es dafür Module gibt, ein Steuerbüro oder ein Lohnprogramm nutzen.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: lstdv-1, schnappschuss: 'c2358ac715ae'}
  - {von: jakobwowy, am: 2026-12-26, gegen: stberg-2, schnappschuss: '8274986141c1'}
```

## Wie oft wird angemeldet?

```yaml schwarm:regel
id: anmeldung_monatlich
titel: Monatlich anmelden
wenn:
  alle:
    - lohnsteuer_vorjahr > 5000
status: belegt
belege:
  - {quelle: estg-41a, fundstelle: "Abs. 2 Satz 1", zitat: "Lohnsteuer-Anmeldungszeitraum ist grundsätzlich der Kalendermonat."}
  - {quelle: estg-41a, fundstelle: "Abs. 1 Satz 1", zitat: "spätestens am zehnten Tag nach Ablauf eines jeden Lohnsteuer-Anmeldungszeitraums"}
quellen: [estg-41a]
wenn_ja: Anmeldung jeden Monat bis zum 10. des Folgemonats.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-41a, schnappschuss: 'eb874ab7cb71'}
```

```yaml schwarm:regel
id: anmeldung_vierteljaehrlich
titel: Vierteljährlich anmelden
wenn:
  alle:
    - lohnsteuer_vorjahr > 1080
    - lohnsteuer_vorjahr <= 5000
status: belegt
belege:
  - {quelle: estg-41a, fundstelle: "Abs. 2 Satz 2 Halbsatz 1", zitat: "Lohnsteuer-Anmeldungszeitraum ist das Kalendervierteljahr, wenn die abzuführende Lohnsteuer für das vorangegangene Kalenderjahr mehr als 1 080 Euro, aber nicht mehr als 5 000 Euro betragen hat"}
quellen: [estg-41a]
wenn_ja: Anmeldung einmal im Quartal, bis 10. April, 10. Juli, 10. Oktober und 10. Januar. Der Rechner rechnet trotzdem jeden Monat einzeln, die Anmeldung enthält die Summe der drei Monate.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-41a, schnappschuss: 'eb874ab7cb71'}
```

```yaml schwarm:regel
id: anmeldung_jaehrlich
titel: Jährlich anmelden
wenn:
  alle:
    - lohnsteuer_vorjahr <= 1080
status: belegt
belege:
  - {quelle: estg-41a, fundstelle: "Abs. 2 Satz 2 Halbsatz 2", zitat: "Lohnsteuer-Anmeldungszeitraum ist das Kalenderjahr, wenn die abzuführende Lohnsteuer für das vorangegangene Kalenderjahr nicht mehr als 1 080 Euro betragen hat."}
  - {quelle: estg-41a, fundstelle: "Abs. 2 Satz 3", zitat: "auf einen Jahresbetrag umzurechnen"}
quellen: [estg-41a]
wenn_ja: Anmeldung einmal im Jahr bis zum 10. Januar des Folgejahres. Hat die Gesellschaft im Vorjahr erst angefangen, rechnet das Finanzamt die Lohnsteuer auf ein volles Jahr hoch.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-41a, schnappschuss: 'eb874ab7cb71'}
```

## Vorbereitung in ELSTER

```yaml schwarm:regel
id: zertifikat_beantragen
titel: Organisationszertifikat beantragen
wenn:
  alle:
    - elster_zertifikat == nein
status: ausgelegt
begruendung: elster-zugang
quellen: [elster-registrierung]
wenn_ja: Zuerst das Organisationszertifikat für die Gesellschaft beantragen. Der Aktivierungscode kommt per Post, rechne mit etwa zwei Wochen. Bis dahin rechnet weiter das Steuerbüro ab.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-41a, schnappschuss: 'eb874ab7cb71'}
  - {von: jakobwowy, am: 2026-12-26, gegen: elster-registrierung, schnappschuss: '062f49586ab4'}
```

```yaml schwarm:regel
id: elstam_anmelden
titel: Für den ELStAM-Abruf anmelden
wenn:
  eine:
    - elstam_angemeldet == nein
    - elstam_angemeldet == unbekannt
status: ausgelegt
begruendung: elstam-wechsel
quellen: [estg-39e, elster-elstam]
wenn_ja: Die Gesellschaft meldet sich in Mein ELSTER für deinen ELStAM-Abruf an (Formular „Anmeldung von Arbeitnehmern“, mit Steuer-ID und Geburtsdatum, Hauptarbeitgeber). Hat bisher das Steuerbüro abgerufen, übernimmt die neue Anmeldung ab dem angegebenen Monat. Mit dem Steuerbüro absprechen, ab wann.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-39e, schnappschuss: '70c7220caa76'}
  - {von: jakobwowy, am: 2026-12-26, gegen: elster-elstam, schnappschuss: '18369b06bcdc'}
```

## Krankenversicherung

```yaml schwarm:regel
id: zuschuss_steuerpflichtig
titel: Zuschuss zur Krankenversicherung ist steuerpflichtig
wenn:
  alle:
    - beherrschend == ja
    - steuerpflichtiger_kv_zuschuss_monat > 0
status: ausgelegt
begruendung: kv-zuschuss-ggf
quellen: [estg-3-62, sgb5-257, bmf-vorsorgepauschale-2025]
wenn_ja: Der Zuschuss zur Kranken- oder Pflegeversicherung ist bei dir steuerpflichtiger Arbeitslohn, weil die Gesellschaft ihn nicht gesetzlich zahlen muss. Er gehört in den steuerpflichtigen Arbeitslohn, der Rechner zählt ihn dazu. Ist der Zuschuss nicht im Geschäftsführervertrag vereinbart, kann er eine verdeckte Gewinnausschüttung sein. Das mit dem Steuerbüro klären.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-3-62, schnappschuss: '94e9d12fcd91'}
  - {von: jakobwowy, am: 2026-12-26, gegen: sgb5-257, schnappschuss: '11f6f0f9dd16'}
```

```yaml schwarm:regel
id: pkv_aus_elstam
titel: PKV-Beiträge kommen aus den ELStAM
wenn:
  alle:
    - krankenversicherung == privat
status: belegt
belege:
  - {quelle: estg-39, fundstelle: "Abs. 4 Nr. 4 Buchst. b", zitat: "für eine private Krankenversicherung und für eine private Pflege-Pflichtversicherung im Sinne des § 10 Absatz 1 Nummer 3 Satz 1"}
  - {quelle: estg-39, fundstelle: "Abs. 4a Satz 1", zitat: "Das Versicherungsunternehmen als mitteilungspflichtige Stelle hat dem Bundeszentralamt für Steuern nach Maßgabe des § 93c der Abgabenordnung die in Absatz 4 Nummer 4 genannten Beiträge"}
  - {quelle: bmf-pkv-datenaustausch, fundstelle: "Rn. 107", zitat: "aus technischen Gründen nicht bzw. nur fehlerhaft als Lohnsteuerabzugsmerkmale gebildet werden"}
quellen: [estg-39, bmf-pkv-datenaustausch]
wenn_ja: Seit 2026 kommen die PKV-Beiträge für die Vorsorgepauschale aus den ELStAM, die Versicherung meldet sie selbst. Fehlt der Wert dort, rechnet der Programmablaufplan ohne Beiträge und die Lohnsteuer fällt zu hoch aus. Dann bei der Versicherung nachfragen. Eine Papierbescheinigung ist nur noch als Ersatz in technischen Ausnahmefällen zulässig.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-39, schnappschuss: 'dabb4a6fed36'}
  - {von: jakobwowy, am: 2026-12-26, gegen: bmf-pkv-datenaustausch, schnappschuss: '2d26f7876691'}
```

## Tantieme

Die Tantieme rechnet das Modul als sonstigen Bezug ab. Ihre Höhe kommt aus dem festgestellten Jahresabschluss, ob sie bei der Körperschaftsteuer anerkannt wird, prüft das Modul nicht (Lücke `tantieme-koerperschaftsteuer`).

```yaml schwarm:regel
id: tantieme_zufluss
titel: Wann die Tantieme als zugeflossen gilt
wenn:
  alle:
    - modul_passt == ja
    - tantieme == ja
status: ausgelegt
begruendung: tantieme-zufluss
quellen: [estg-38, bfh-vi-r-20-22, bfh-vi-r-44-17, bfh-vi-r-3-19, bmf-2026-05-11]
wenn_ja: Als beherrschender Gesellschafter bekommst du die Tantieme steuerlich an dem Tag, an dem sie fällig wird, auch wenn noch nichts überwiesen ist. Fällig ist sie, wann der Vertrag es sagt, meist einen festen Zeitraum nach der Feststellung des Jahresabschlusses, ohne solche Regel mit der Feststellung. Verzögert sich die Feststellung, verschiebt sich auch die Fälligkeit. Wird schon vorher gezahlt, zählt der Tag der Zahlung. Kann die Gesellschaft bei Fälligkeit nicht zahlen, fließt erst mit der Zahlung etwas zu. Das alles gilt nur, wenn die Tantieme im festgestellten Abschluss als Rückstellung oder Verbindlichkeit steht. Fehlt sie dort, fällt Lohnsteuer erst bei Zahlung an, ein Verzicht auf den schon entstandenen Anspruch zählt aber als Zufluss. Eine vereinbarte Tantieme, die weder gebucht noch gezahlt wird, gefährdet außerdem die Anerkennung der Vereinbarung bei der Körperschaftsteuer. Das mit einer Beratung klären, bevor du etwas anmeldest. Ob ein Verzicht vor Ende des Geschäftsjahres ohne Zufluss bleibt, ist nicht belegt (Lücke `tantieme-verzicht`).
geprueft:
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-38, schnappschuss: '1adfccd9935c'}
  - {von: jakobwowy, am: 2026-12-28, gegen: bmf-2026-05-11, schnappschuss: '8b362095c056'}
```

```yaml schwarm:regel
id: tantieme_sonstiger_bezug
titel: Tantieme als sonstigen Bezug im Monat des Zuflusses abrechnen
wenn:
  alle:
    - modul_passt == ja
    - tantieme == ja
status: belegt
belege:
  - {quelle: estg-38a, fundstelle: "Abs. 1 Satz 3", zitat: "Arbeitslohn, der nicht als laufender Arbeitslohn gezahlt wird (sonstige Bezüge), wird in dem Kalenderjahr bezogen, in dem er dem Arbeitnehmer zufließt."}
  - {quelle: estg-39b, fundstelle: "Abs. 3 Satz 1", zitat: "Für die Einbehaltung der Lohnsteuer von einem sonstigen Bezug hat der Arbeitgeber den voraussichtlichen Jahresarbeitslohn ohne den sonstigen Bezug festzustellen."}
  - {quelle: estg-39b, fundstelle: "Abs. 3 Satz 5", zitat: "Außerdem ist die Jahreslohnsteuer für den maßgebenden Jahresarbeitslohn unter Einbeziehung des sonstigen Bezugs zu ermitteln."}
  - {quelle: estg-38, fundstelle: "Abs. 2 Satz 2", zitat: "Die Lohnsteuer entsteht in dem Zeitpunkt, in dem der Arbeitslohn dem Arbeitnehmer zufließt."}
quellen: [estg-38a, estg-39b, estg-38]
wenn_ja: Die Tantieme ist ein sonstiger Bezug. Sie gehört in die Lohnabrechnung und die Lohnsteuer-Anmeldung des Monats, in dem sie zufließt, auch wenn sie für ein früheres Jahr gezahlt wird und auch im Januar oder Februar. Die Lohnsteuer darauf ist der Unterschied zwischen der Jahreslohnsteuer mit und ohne Tantieme. Das rechnet der Rechner, wenn du sie unter `sonstiger_bezug` in die Eingabedatei des Monats schreibst. Im Lohnkonto steht sie als eigene Lohnart, auf der Lohnsteuerbescheinigung des Zuflussjahres im Bruttoarbeitslohn. Die Buchung im Jahresabschluss ersetzt diese Abrechnung nicht.
geprueft:
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-38a, schnappschuss: 'a4ee1febe4d0'}
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-39b, schnappschuss: 'bf01bc502fba'}
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-38, schnappschuss: '1adfccd9935c'}
```

```yaml schwarm:regel
id: tantieme_jahresablauf
titel: Ablauf einer Tantieme über zwei Jahre
wenn:
  alle:
    - modul_passt == ja
    - tantieme == ja
status: ausgelegt
begruendung: tantieme-jahresablauf
quellen: [gmbhg-42a, estg-41a, bfh-vi-r-44-17]
wenn_ja: Die Tantieme für ein Jahr steht im Jahresabschluss dieses Jahres als Rückstellung. Die Gesellschafter stellen den Abschluss fest, bei einer kleinen GmbH oder UG spätestens elf Monate nach Ende des Geschäftsjahres. Ab dann läuft die Frist bis zur Fälligkeit laut Vertrag. Im Monat der Fälligkeit rechnest du die Tantieme mit dem laufenden Gehalt ab, meldest sie bis zum 10. des Folgemonats an und zahlst sie netto aus. Errechnet sich keine Tantieme, fällt in der Lohnabrechnung nichts an. Das Datum der Feststellung hältst du schriftlich fest, weil davon der Monat der Abrechnung abhängt.
geprueft:
  - {von: jakobwowy, am: 2026-12-28, gegen: gmbhg-42a, schnappschuss: '689d34ae7c90'}
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-41a, schnappschuss: 'eb874ab7cb71'}
```

## Korrekturen

Was gilt, wenn sich nachträglich zeigt, dass die Lohnsteuer eines schon abgerechneten Monats nicht stimmt. Entschieden von der Patin am 28.12.2026 nach dem Abgleich mit dem Szenario-Katalog ([Entscheidung 0012](../../entscheidungen/0012-szenarien.md)). Grenzen: nach Jahresende `korrektur-nach-jahresende`, nach der Lohnsteuerbescheinigung `korrektur-nach-bescheinigung`, nach dem Austritt `korrektur-nach-austritt`.

```yaml schwarm:regel
id: korrektur_naechste_lohnzahlung
titel: Korrektur bei der nächsten Lohnzahlung, nicht verteilt
wenn:
  alle:
    - modul_passt == ja
status: belegt
belege:
  - {quelle: estg-41c, fundstelle: "Abs. 1 Satz 1", zitat: "Der Arbeitgeber ist berechtigt, bei der jeweils nächstfolgenden Lohnzahlung bisher erhobene Lohnsteuer zu erstatten oder noch nicht erhobene Lohnsteuer nachträglich einzubehalten"}
  - {quelle: lstr-41c-1, fundstelle: "Abs. 4 Satz 1", zitat: "bei der nächsten Lohnzahlung vorzunehmen"}
  - {quelle: lstr-41c-1, fundstelle: "Abs. 4 Satz 2", zitat: "Der Arbeitgeber darf in Fällen nachträglicher Einbehaltung von Lohnsteuer die Einbehaltung nicht auf mehrere Lohnzahlungen verteilen."}
  - {quelle: lstr-41c-1, fundstelle: "Abs. 6 Satz 5", zitat: "für den Anmeldungszeitraum anzugeben und abzuführen, in dem sie einbehalten wurde"}
quellen: [estg-41c, lstr-41c-1]
wenn_ja: Stimmt die Lohnsteuer eines früheren Monats nicht, wird der Unterschied mit dem nächsten Gehalt nachgeholt oder erstattet, auf einmal und nicht verteilt. Er erscheint in der Lohnsteuer-Anmeldung des Monats dieser Zahlung. Die Anmeldungen der früheren Monate bleiben stehen. Eine berichtigte Anmeldung für den alten Monat gibt es nur, wenn die Steuer richtig einbehalten, aber falsch in ELSTER übertragen wurde.
```

```yaml schwarm:regel
id: korrektur_immer
titel: Rückwirkende Änderungen immer korrigieren, auch wo es nur erlaubt ist
wenn:
  alle:
    - modul_passt == ja
status: belegt
belege:
  - {quelle: estg-41c, fundstelle: "Abs. 1 Satz 2", zitat: "ist der Arbeitgeber jedoch verpflichtet, wenn ihm dies wirtschaftlich zumutbar ist"}
  - {quelle: estg-41c, fundstelle: "Abs. 4 Satz 1", zitat: "Der Arbeitgeber hat die Fälle, in denen er die Lohnsteuer nach Absatz 1 nicht nachträglich einbehält"}
quellen: [estg-41c, lstr-41c-1]
wenn_ja: Pflicht ist die Korrektur bei einem eigenen Fehler, bei rückwirkend geänderten Beiträgen zur privaten Kranken- und Pflegeversicherung und bei einer rückwirkenden Gesetzesänderung. Bei anderen rückwirkenden ELStAM, etwa einem Kind oder einer neuen Steuerklasse, ist sie nur erlaubt. Das Modul korrigiert trotzdem immer. Ohne Korrektur müsste die Gesellschaft eine Nachforderung dem Finanzamt anzeigen, und eine Erstattung bekämst du erst mit der Einkommensteuererklärung.
```

```yaml schwarm:regel
id: jahreslohnsteuer_letzter_monat
titel: Korrektur nach Jahresende mit den Merkmalen des letzten Monats
wenn:
  alle:
    - modul_passt == ja
status: ausgelegt
begruendung: jahreslohnsteuer-merkmale
quellen: [estg-41c, lstr-41c-1, estg-42b, estg-51a]
wenn_ja: Betrifft eine Korrektur ein abgelaufenes Jahr, rechnet das Modul die Lohnsteuer für das ganze Jahr neu. Hat sich im Lauf des Jahres die Steuerklasse oder die Zahl der Kinderfreibeträge geändert, gelten die Werte aus dem letzten Monat des Jahres, wie beim Lohnsteuer-Jahresausgleich. Wechselte die Kirche, die Krankenversicherung oder der Zusatzbeitrag, rechnet es nicht und verweist an eine Beratung.
geprueft:
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-41c, schnappschuss: 'be8c7cf5b395'}
  - {von: jakobwowy, am: 2026-12-28, gegen: lstr-41c-1, schnappschuss: '05a592c99fa3'}
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-42b, schnappschuss: 'bed2d8ef4095'}
  - {von: jakobwowy, am: 2026-12-28, gegen: estg-51a, schnappschuss: '5b5a8dfafadb'}
```

```yaml schwarm:regel
id: nachzahlung_im_jahr
titel: Nachzahlung für Monate desselben Jahres den Monaten zurechnen
wenn:
  alle:
    - modul_passt == ja
status: belegt
belege:
  - {quelle: lstr-39b-2, fundstelle: "Abs. 1", zitat: "Nachzahlungen und Vorauszahlungen, wenn sich diese ausschl. auf Lohnzahlungszeiträume beziehen, die im Kj. der Zahlung enden"}
  - {quelle: lstr-39b-5, fundstelle: "Abs. 4 Satz 1", zitat: "ist die Nachzahlung oder Vorauszahlung für die Berechnung der Lohnsteuer den Lohnzahlungszeiträumen zuzurechnen, für die sie geleistet werden"}
quellen: [lstr-39b-2, lstr-39b-5]
wenn_ja: Wird Gehalt für frühere Monate desselben Jahres nachgezahlt, etwa eine rechtzeitig beschlossene Erhöhung, die erst später ausgezahlt wird, werden diese Monate mit dem höheren Gehalt neu gerechnet. Dafür einen neuen Stand ab dem ersten betroffenen Monat eintragen. Der Unterschied kommt in die Anmeldung des Monats der Zahlung. Die Behandlung als Einmalzahlung, die R 39b.5 Abs. 4 Satz 2 LStR auch zulässt, nutzt das Modul nicht. Ist die Erhöhung erst nachträglich beschlossen, gilt zusätzlich die Lücke `rueckwirkende-verguetung`.
```

```yaml schwarm:regel
id: nachzahlung_vorjahr
titel: Nachzahlung für das Vorjahr ist eine Einmalzahlung
wenn:
  alle:
    - modul_passt == ja
status: belegt
belege:
  - {quelle: lstr-39b-2, fundstelle: "Abs. 2", zitat: "wenn sich der Gesamtbetrag oder ein Teilbetrag der Nachzahlung oder Vorauszahlung auf Lohnzahlungszeiträume bezieht, die in einem anderen Jahr als dem der Zahlung enden"}
quellen: [lstr-39b-2]
wenn_ja: Betrifft eine Nachzahlung auch nur teilweise Monate des Vorjahres, ist sie ein sonstiger Bezug im Monat der Zahlung, wie die Tantieme. Das gilt nicht für das Dezembergehalt, das in den ersten drei Wochen des neuen Jahres gezahlt wird. Das Modul rechnet solche Nachzahlungen nicht von sich aus, das Werkzeug warnt (Lücke `sonderverguetungen`).
```

## Jahreswechsel 2027

```yaml schwarm:regel
id: korrektur_2027
wenn:
  alle:
    - modul_passt == ja
status: belegt
belege:
  - {quelle: bmf-2026-12-04, fundstelle: "Abs. 2", zitat: "Arbeitgeber haben bis zu einem noch zu bestimmenden Zeitpunkt nach der Bekanntmachung der Programmablaufpläne 2027 die Lohnsteuer entsprechend der Programmablaufpläne 2026"}
  - {quelle: bmf-2026-12-04, fundstelle: "Abs. 3", zitat: "Nach Ablauf der Übergangsregelungen ist der Lohnsteuerabzug in der Regel zu korrigieren"}
quellen: [bmf-2026-12-04]
wenn_ja: Ab Januar 2027 wird vorläufig nach dem Programmablaufplan 2026 gerechnet, weil das Einkommensteuerreformgesetz 2027 noch im Verfahren ist. Sobald das BMF die Pläne für 2027 bekannt gibt, rechnest du die Monate ab Januar neu und korrigierst den Lohnsteuerabzug. Den Termin gibt das BMF dann bekannt.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: bmf-2026-12-04, schnappschuss: '7babc59c2abe'}
```
