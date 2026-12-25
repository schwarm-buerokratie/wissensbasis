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
was: Dienstwagen, Sachbezüge über den steuerfreien Betrag von 50 € im Monat hinaus, Tantiemen, Einmalzahlungen, betriebliche Altersversorgung und Pensionszusagen rechnet das Modul nicht. Tantiemen und Einmalzahlungen sind sonstige Bezüge und werden nach einem eigenen Verfahren besteuert.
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

## Noch nicht an einem Fall geprüft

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
