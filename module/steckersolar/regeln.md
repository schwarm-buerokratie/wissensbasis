# Regeln

Jede Regel ergibt ja oder nein. Eine Bedingung über ein Feld, das nicht gefragt wurde (etwa `leipzig_pass` außerhalb Leipzigs), gilt als nicht erfüllt. Format und Operatoren: [Entscheidung 0001](../../entscheidungen/0001-modulformat-erster-entwurf.md).

## Liegt ein Steckersolargerät vor?

```yaml schwarm:regel
id: ist_steckersolargeraet
wenn:
  alle:
    - modulleistung_wp <= 2000
    - wechselrichter_va <= 800
quellen: [eeg-8-5a, bnetza-solar]
wenn_nein: Kein Steckersolargerät im Sinne des EEG. Das Modul endet hier. Für die Anlage gilt das normale Anschlussverfahren beim Netzbetreiber.
```

## Anschluss

```yaml schwarm:regel
id: schuko_moeglich
wenn:
  alle:
    - ist_steckersolargeraet == ja
    - modulleistung_wp <= 960
    - speicher == nein
quellen: [din-vde-0126-95]
wenn_ja: Nach der Produktnorm darf das Gerät über eine normale Schutzkontakt-Steckdose angeschlossen werden, wenn es nach DIN VDE V 0126-95 gebaut ist. Keine Mehrfachsteckdose.
wenn_nein: Über 960 Wp braucht es eine Energiesteckvorrichtung, die eine Elektrofachkraft setzt. Für Geräte mit Speicher gilt die Produktnorm nicht; auch dann vorher eine Elektrofachkraft fragen.
```

## Erlaubnis

```yaml schwarm:regel
id: erlaubnis_noetig
wenn:
  alle:
    - ist_steckersolargeraet == ja
    - wohnverhaeltnis in [mieter, eigentuemer_weg]
quellen: [bgb-554, weg-20]
wenn_ja: Mieter brauchen die Erlaubnis des Vermieters, Wohnungseigentümer einen Beschluss der Gemeinschaft. Beide haben seit 17.10.2024 einen Anspruch darauf. Abgelehnt werden darf nur, wenn es unzumutbar ist; optische Gründe allein reichen nach Auffassung der Verbraucherzentrale nicht.
```

```yaml schwarm:regel
id: denkmal_klaeren
wenn:
  alle:
    - ist_steckersolargeraet == ja
    - denkmalschutz in [ja, unbekannt]
quellen: [leipzig-richtlinie]
wenn_ja: Vor der Montage klären, ob eine denkmalrechtliche Genehmigung nötig ist. Zuständig ist die untere Denkmalschutzbehörde der Stadt.
```

## Meldungen

```yaml schwarm:regel
id: mastr_pflicht
wenn:
  alle:
    - ist_steckersolargeraet == ja
quellen: [mastrv-5]
wenn_ja: Innerhalb eines Monats nach Inbetriebnahme im Marktstammdatenregister eintragen.
```

```yaml schwarm:regel
id: netzbetreiber_melden
wenn:
  alle:
    - ist_steckersolargeraet == ja
    - eine:
        - speicher == ja
        - verguetung_gewuenscht == ja
quellen: [eeg-8-5a, vz-normen, bt-drs-21-9691]
wenn_ja: Zusätzlich beim Netzbetreiber melden. Mit Speicher nach VDE-AR-N 4105 (vereinfachtes Formular F.1.2), für eine Vergütung ohnehin. Ab 01.01.2027 sollen neue Steckersolargeräte keine Vergütung mehr bekommen, und ein Speicher hinter demselben Wechselrichter zählt dann zum Gerät. Den Stand vor der Auskunft prüfen.
wenn_nein: Der Netzbetreiber darf keine eigene Meldung verlangen. Den Zähler tauscht der Messstellenbetreiber nach dem Eintrag im Marktstammdatenregister von sich aus.
```

## Förderung

```yaml schwarm:regel
id: leipzig_voraussetzungen
wenn:
  alle:
    - ist_steckersolargeraet == ja
    - gemeinde == leipzig
    - leipzig_pass == ja
    - bereits_gekauft == nein
    - modulleistung_wp >= 300
    - verguetung_gewuenscht == nein
    - frueher_gefoerdert == nein
quellen: [leipzig-richtlinie, leipzig-programmseite]
wenn_ja: Die Voraussetzungen der Leipziger Förderung sind erfüllt. Ob Anträge gerade angenommen werden, steht in varianten/leipzig.md. Erst nach dem Bescheid kaufen.
wenn_nein: Die Leipziger Förderung kommt nicht in Frage. Häufigster Grund ist ein Kauf vor dem Antrag.
```
