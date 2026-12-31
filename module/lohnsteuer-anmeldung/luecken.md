# Lücken

Was dieses Modul bekanntermaßen nicht abdeckt (`art: bekannt`) und wo wir eine Lücke vermuten, weil ein Weg noch an keinem Fall geprüft ist (`art: vermutet`). Format nach [Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md), Abschnitt 4.

`wann` ist eine Bedingung über die Angaben aus [fragen.md](fragen.md), in derselben Schreibweise wie `wenn` in den Regeln. Der Agent spricht eine Lücke nur an, wenn sie auf den Fall zutrifft. `wann: immer` steht bei Lücken, die nicht an einer Angabe hängen. Der Agent nennt sie, sobald er den betroffenen Teil benutzt. Die Vorjahresprobe (`werkzeuge/vorjahresprobe.py`) liest diese Datei und meldet einen Monat, der unter eine Lücke fällt, als „nicht abgedeckt“ statt als offene Abweichung.

Wer einen dieser Fälle hat, kann die Lücke schließen: Regel, Quelle und Rechenfall ergänzen, dann den Block entfernen oder `wann` enger fassen.

## Außerhalb des Zuschnitts

```yaml schwarm:luecke
id: weitere-beschaeftigte
art: bekannt
wann: weitere_beschaeftigte == ja
was: Sobald außer dem Geschäftsführer jemand Lohn bekommt, auch im Minijob, braucht die Gesellschaft Meldungen und Beiträge zur Sozialversicherung, eine Betriebsnummer und ein zertifiziertes Meldeverfahren. Das Modul deckt nur die Lohnsteuer des Geschäftsführers ab.
folge: Für die weiteren Beschäftigten an ein Lohnprogramm oder ein Steuerbüro verweisen. Die Lohnsteuer-Anmeldung muss dann alle Beschäftigten enthalten, das Modul rechnet sie nicht allein.
```

```yaml schwarm:luecke
id: andere-rechtsform
art: bekannt
wann: rechtsform == andere
was: Das Modul ist für GmbH und UG gebaut. Bei anderen Rechtsformen, etwa AG oder GmbH & Co. KG, hängen Arbeitnehmereigenschaft und Sozialversicherung von anderen Regeln ab.
folge: An ein Steuerbüro verweisen. Der Rechner rechnet die Lohnsteuer zwar gleich, ob überhaupt Arbeitslohn vorliegt, klärt das Modul aber nicht.
```

```yaml schwarm:luecke
id: sonderverguetungen
art: bekannt
wann: sonderverguetungen == ja
was: Dienstwagen, Sachbezüge über den steuerfreien Betrag von 50 € im Monat hinaus, Einmalzahlungen wie Weihnachts- oder Urlaubsgeld, betriebliche Altersversorgung und Pensionszusagen rechnet das Modul nicht. Einmalzahlungen sind wie die Tantieme sonstige Bezüge; der Rechner könnte sie rechnen, die Regeln zu ihrem Zufluss stehen aber nicht im Modul.
folge: An ein Lohnprogramm oder ein Steuerbüro verweisen. Selbst recherchierte Ergebnisse als nicht im Modul und nicht geprüft kennzeichnen.
```

```yaml schwarm:luecke
id: sozialversicherungsstatus
art: bekannt
wann:
  eine:
    - rentenversicherungspflichtig == ja
    - alle:
        - beteiligung_prozent < 50
        - sperrminoritaet != ja
was: Das Modul prüft den sozialversicherungsrechtlichen Status nur an den üblichen Merkmalen (Beteiligung, Sperrminorität). Ist der Geschäftsführer möglicherweise abhängig beschäftigt oder zahlt die Gesellschaft schon Rentenversicherungsbeiträge, fallen Sozialversicherungsbeiträge und Meldungen an, die das Modul nicht rechnet.
folge: Auf das Statusfeststellungsverfahren der Deutschen Rentenversicherung (§ 7a SGB IV) hinweisen und für Beiträge und Meldungen an ein Steuerbüro verweisen.
```

```yaml schwarm:luecke
id: faktorverfahren
art: vermutet
wann: steuerklasse == 4
was: Die Fragen erfassen keinen Faktor. Bei Steuerklasse IV mit Faktor rechnet das Modul ohne ihn und kommt zu einer zu hohen Lohnsteuer.
folge: Nachfragen, ob in den ELStAM ein Faktor steht. Wenn ja, an ein Lohnprogramm oder ein Steuerbüro verweisen.
```

```yaml schwarm:luecke
id: tantieme-koerperschaftsteuer
art: bekannt
wann: tantieme == ja
was: Wie hoch die Tantieme ist und ob die Gesellschaft sie als Betriebsausgabe abziehen darf, prüft das Modul nicht. Dafür muss die Vereinbarung zivilrechtlich wirksam, klar und im Voraus geschlossen sein und tatsächlich durchgeführt werden. Die Finanzverwaltung sieht Gewinntantiemen über 50 % des Jahresüberschusses vor Tantieme und Ertragsteuern und einen Anteil über 25 % der Gesamtbezüge kritisch, Verlustvorträge sind mitzurechnen. Sonst droht eine verdeckte Gewinnausschüttung.
folge: Den Betrag aus dem festgestellten Jahresabschluss übernehmen. Berechnung und Grenzen beim Jahresabschluss prüfen oder prüfen lassen. Lässt die Vertragsklausel zwei Lesarten zu, etwa ob die Tantieme selbst zu den Gesamtbezügen zählt, sie für künftige Jahre klarstellen.
```

## Noch nicht an einem Fall geprüft

```yaml schwarm:luecke
id: tantieme-verzicht
art: vermutet
wann: tantieme == ja
was: Ob ein Verzicht auf die Tantieme vor dem Entstehen des Anspruchs, also vor Ende des Geschäftsjahres, keinen Zufluss auslöst, ist im Modul nicht belegt. Die Rechtsprechung behandelt nur den Verzicht auf einen schon entstandenen Anspruch als verdeckte Einlage mit Zufluss (BFH VI R 20/22). Daraus folgt der Umkehrschluss, eine abgelegte Quelle dafür fehlt aber. Hinweise in der Literatur stützen sich auf BFH I R 34/92 und GrS 1/94.
folge: Einen Verzicht nur vor Ende des Geschäftsjahres erklären, schriftlich per Gesellschafterbeschluss, und vorher mit einer Beratung klären. Nach Ende des Geschäftsjahres gilt ein Verzicht als Zufluss, die Lohnsteuer fällt dann trotzdem an.
```

```yaml schwarm:luecke
id: tantieme-zahlungsunfaehig
art: vermutet
wann: tantieme == ja
was: Ist die Gesellschaft bei Fälligkeit zahlungsunfähig, fließt die Tantieme nach BFH VI R 3/19 erst mit der Zahlung zu. Der Wortlaut des Urteils ist noch nicht abgelegt, es ist nicht amtlich veröffentlicht, und ob die Gesellschaft zahlungsunfähig ist, beurteilt das Modul nicht. Das Belegwerkzeug bleibt beim Regelfall und verlangt die Tantieme im Fälligkeitsmonat (Entscheidung der Patin vom 29.12.2026).
folge: Kann die Gesellschaft bei Fälligkeit nicht zahlen, nicht buchen und an eine Beratung verweisen.
```

```yaml schwarm:luecke
id: uebernahme-im-jahr
art: bekannt
wann: immer
was: Hat in einem Kalenderjahr schon ein Steuerbüro oder ein Lohnprogramm den Lohn bei derselben Gesellschaft abgerechnet, etwa weil der Geschäftsführer erst im Jahr beherrschend wurde und vorher sozialversicherungspflichtig war, fehlen dem Werkzeug Vorlohn und bisherige Steuer für Jahresarbeitslohn, Jahreskorrektur und Lohnsteuerbescheinigung. Die Abmeldung bei der Sozialversicherung deckt das Modul ohnehin nicht ab.
folge: Das Jahr des Wechsels bleibt beim Steuerbüro oder Lohnprogramm, das Modul übernimmt zum 1. Januar (Entscheidung der Patin vom 29.12.2026). Eine neue Gesellschaft, die mitten im Jahr den ersten Lohn zahlt, ist davon nicht betroffen.
```

```yaml schwarm:luecke
id: sonstiger-bezug-ungeprueft
art: vermutet
wann: tantieme == ja
was: Den sonstigen Bezug rechnet der Rechner nach dem amtlichen Programmablaufplan. Geprüft ist er an zwei erfundenen Rechenfällen gegen die BMF-Testschnittstelle. Ein echter Fall, eine Tantieme als sonstiger Bezug in der Januarabrechnung, stimmt mit den Regeln des Moduls überein. Dort fiel aber keine Lohnsteuer an, weil der Jahresarbeitslohn unter dem Grundfreibetrag blieb. Eine echte Abrechnung mit Steuer auf die Tantieme fehlt noch. Ohne Angabe nimmt er als voraussichtlichen Jahresarbeitslohn das Zwölffache des Monatslohns. Die Vorjahresprobe berücksichtigt sonstige Bezüge nicht.
folge: Ändert sich das Gehalt im Jahr oder begann die Beschäftigung im Lauf des Jahres, `jahresarbeitslohn` angeben. Die erste Abrechnung mit Tantieme als nicht an einem echten Fall geprüft kennzeichnen.
```

```yaml schwarm:luecke
id: freiwillig-gesetzlich-versichert
art: vermutet
wann: krankenversicherung == gesetzlich
was: Der Rechner kennt die Vorsorgepauschale für freiwillig gesetzlich versicherte Geschäftsführer, sie ist aber an keinem amtlichen Rechenfall und an keinem echten Vorjahr geprüft. Unsicher sind vor allem der Zusatzbeitrag und der Beitrag zur Pflegeversicherung mit oder ohne Kinder.
folge: Das Ergebnis als ungeprüft kennzeichnen und eine Vorjahresprobe oder den Abgleich mit der BMF-Schnittstelle (mit erfundenen Werten) empfehlen, bevor die erste Anmeldung abgegeben wird.
```

```yaml schwarm:luecke
id: dls-export-ungeprueft
art: vermutet
wann: immer
was: Der Export für die Digitale LohnSchnittstelle (werkzeuge/lohn_dls.py) folgt der Datensatzbeschreibung, ist aber noch von keiner Prüferin und keinem Prüfer eingelesen worden. Die Finanzverwaltung bietet keinen Test an.
folge: Bei einer Lohnsteuer-Außenprüfung zusätzlich Lohnkonto und Verdienstabrechnungen als PDF bereithalten.
```

```yaml schwarm:luecke
id: kirchensteuer-kappung
art: bekannt
wann: kirchensteuer in [ev, rk]
was: Der Rechner nimmt die Bemessungsgrundlage aus dem Programmablaufplan mal Landessatz. Kappung der Kirchensteuer und Mindestbeträge einzelner Länder berücksichtigt er nicht.
folge: Bei hohem Gehalt oder einer Tantieme darauf hinweisen, dass eine Kappung möglich ist und meist auf Antrag bei der Kirche erfolgt. Den Lohnsteuerabzug ohne Kappung rechnen und das sagen.
```

```yaml schwarm:luecke
id: elstam-freibetrag
art: vermutet
wann: immer
was: Der Rechner kennt Freibetrag und Hinzurechnungsbetrag aus den ELStAM (freibetrag_monat, hinzurechnung_monat). Das Modul fragt nicht danach, und kein Rechenfall prüft sie.
folge: Beim ELStAM-Abruf nachsehen, ob ein Freibetrag oder Hinzurechnungsbetrag eingetragen ist. Wenn ja, das Ergebnis als ungeprüft kennzeichnen und mit der BMF-Schnittstelle (erfundene Werte) gegenprüfen.
```

```yaml schwarm:luecke
id: korrektur-nach-jahresende
art: bekannt
wann: immer
was: 'Nach Ablauf des Kalenderjahres ist nachträglich einzubehaltende Lohnsteuer nach dem Jahresarbeitslohn zu ermitteln, und Lohnsteuer darf nur noch im Lohnsteuer-Jahresausgleich nach § 42b EStG erstattet werden (§ 41c Abs. 3 Satz 2 und 3 EStG, R 41c.1 Abs. 6 LStR). Das Belegwerkzeug rechnet die Jahreslohnsteuer mit dem Jahrestarif des Programmablaufplans und bucht eine Nachforderung als Jahreskorrektur auf Dezember, angemeldet im Zeitraum der nächsten Lohnzahlung und in der Ausfüllhilfe getrennt nach Jahren. Wechseln Steuerklasse oder Kinderfreibeträge im Jahr, nimmt es die Werte des letzten Monats (Regel jahreslohnsteuer_letzter_monat, ausgelegt). Wechseln Kirche, Versicherungsart, Zusatzbeitrag, Pflegemerkmale oder die Rentenversicherung, hält es an.'
folge: 'Bei einem Wechsel von Kirche oder Versicherung im Vorjahr die Jahreslohnsteuer von einer Beratung rechnen lassen. Eine Erstattung nie über eine Anmeldung des neuen Jahres buchen.'
```

```yaml schwarm:luecke
id: korrektur-nach-bescheinigung
art: bekannt
wann: immer
was: 'Ist die Lohnsteuerbescheinigung für ein Jahr übermittelt, darf der Lohnsteuerabzug für dieses Jahr nicht mehr geändert werden (§ 41c Abs. 3 Satz 1 EStG). Zu wenig einbehaltene Lohnsteuer ist dem Finanzamt dann anzuzeigen (§ 41c Abs. 4 EStG). Das Belegwerkzeug weiß das nur, wenn neben dem Lohnjournal des Jahres die Datei `lohnsteuerbescheinigung-JJJJ.yaml` mit `uebermittelt: JJJJ-MM-TT` liegt. Dann lehnt es die Jahreskorrektur ab und nennt die Anzeige, wenn zu wenig einbehalten wurde. Die Anzeige selbst bereitet es nicht vor.'
folge: 'Nach dem Übermitteln der Lohnsteuerbescheinigung die Datei `lohnsteuerbescheinigung-JJJJ.yaml` mit dem Datum anlegen. Vor jeder Korrektur eines Vorjahresmonats fragen, ob die Bescheinigung schon übermittelt ist. Wenn ja und zu wenig einbehalten wurde, die Anzeige an das Betriebsstättenfinanzamt mit der Person vorbereiten.'
```

```yaml schwarm:luecke
id: lohnsteuer-jahresausgleich
art: bekannt
wann: immer
was: 'Zu viel einbehaltene Lohnsteuer eines abgelaufenen Jahres darf der Arbeitgeber nur im Lohnsteuer-Jahresausgleich erstatten (§ 41c Abs. 3 Satz 3 EStG). Berechtigt ist auch eine Gesellschaft mit einer Person, verpflichtet erst ab zehn Beschäftigten (§ 42b Abs. 1 Satz 1 und 2). Er setzt voraus, dass die Person das ganze Jahr beschäftigt war und keiner der Ausschlüsse nach § 42b Abs. 1 Satz 3 greift, etwa Steuerklasse V oder VI, ein Freibetrag oder ein Wechsel beim Zusatzbeitrag. Er ist spätestens mit der Abrechnung für Februar des Folgejahres durchzuführen (Abs. 3). Das Belegwerkzeug macht ihn nicht: Es bucht keine Erstattung und verweist auf die Einkommensteuerveranlagung.'
folge: 'Ergibt die Jahreskorrektur eine Erstattung, die Person auf ihre Einkommensteuererklärung verweisen oder mit einer Beratung den Jahresausgleich bis zur Februarabrechnung prüfen.'
```

```yaml schwarm:luecke
id: korrektur-nach-austritt
art: bekannt
wann: immer
was: Nach dem Ende des Dienstverhältnisses darf der Lohnsteuerabzug nur bis zur Lohnsteuerbescheinigung geändert werden (§ 41c Abs. 3 Satz 1 EStG). Fließt kein Lohn mehr, aus dem nachträglich einbehalten werden kann, ist das Finanzamt zu benachrichtigen (§ 41c Abs. 4 Satz 1 Nr. 1 EStG). Das Belegwerkzeug kennt kein Austrittsdatum und prüft beides nicht.
folge: Bei einer Korrektur nach dem Austritt nicht buchen, sondern die Anzeige an das Finanzamt vorbereiten.
```

```yaml schwarm:luecke
id: lohn-nach-jahreswechsel
art: bekannt
wann: immer
was: Lohn für Zeiträume des Vorjahres, der in den ersten drei Wochen des neuen Jahres zufließt, ist laufender Arbeitslohn des Vorjahres. Fließt er später zu, ist er ein sonstiger Bezug des neuen Jahres (R 39b.2 Abs. 1 Nr. 7 und Abs. 2 LStR). Das Belegwerkzeug warnt, wenn der Zahltag für Dezember nach dem 21. Januar liegt, und bucht dann nur mit `--trotz-warnung`. Als sonstigen Bezug des neuen Jahres rechnet es den Lohn nicht.
folge: Wird Lohn für Dezember nach dem 21. Januar gezahlt, nicht als Dezember buchen, sondern an eine Beratung verweisen oder als sonstigen Bezug des neuen Jahres prüfen.
```

## Außerhalb der Lohnsteuer

```yaml schwarm:luecke
id: angemessenheit-gehalt
art: bekannt
wann: immer
was: Ob das Geschäftsführergehalt angemessen ist, prüft das Modul nicht. Ein unangemessen hohes Gehalt kann als verdeckte Gewinnausschüttung gelten. Das ist eine Frage der Körperschaftsteuer.
folge: Bei einer Gehaltserhöhung oder einem neuen Geschäftsführervertrag darauf hinweisen und an eine Beratung verweisen.
```

```yaml schwarm:luecke
id: rueckwirkende-verguetung
art: bekannt
wann: immer
was: Beim beherrschenden Gesellschafter-Geschäftsführer erkennt die Finanzverwaltung Vergütungen nur an, wenn sie im Voraus klar und eindeutig vereinbart sind. Eine rückwirkend beschlossene Gehaltserhöhung kann für die Zeit vor dem Beschluss eine verdeckte Gewinnausschüttung sein. Lohnsteuerlich rechnet das Werkzeug eine rückwirkende Erhöhung als Korrektur, ob sie körperschaftsteuerlich trägt, prüft es nicht.
folge: Gilt eine Gehaltsänderung ab einem Monat vor dem Beschluss, darauf hinweisen und an eine Beratung verweisen, bevor korrigiert wird.
```
