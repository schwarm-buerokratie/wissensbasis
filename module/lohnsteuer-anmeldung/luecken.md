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
id: sonstiger-bezug-ungeprueft
art: vermutet
wann: tantieme == ja
was: Den sonstigen Bezug rechnet der Rechner nach dem amtlichen Programmablaufplan. Geprüft ist er an zwei erfundenen Rechenfällen gegen die BMF-Testschnittstelle, noch nicht an einer echten Abrechnung. Ohne Angabe nimmt er als voraussichtlichen Jahresarbeitslohn das Zwölffache des Monatslohns. Die Vorjahresprobe berücksichtigt sonstige Bezüge nicht.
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

## Außerhalb der Lohnsteuer

```yaml schwarm:luecke
id: angemessenheit-gehalt
art: bekannt
wann: immer
was: Ob das Geschäftsführergehalt angemessen ist, prüft das Modul nicht. Ein unangemessen hohes Gehalt kann als verdeckte Gewinnausschüttung gelten. Das ist eine Frage der Körperschaftsteuer.
folge: Bei einer Gehaltserhöhung oder einem neuen Geschäftsführervertrag darauf hinweisen und an eine Beratung verweisen.
```
