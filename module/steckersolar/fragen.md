# Fragen

Der Agent stellt die Fragen in dieser Reihenfolge. Fragen mit `nur_wenn` entfallen, wenn die Bedingung nicht zutrifft. Was die Person schon in ihrem Profil hat, übernimmt der Agent und lässt es nur bestätigen.

## Passt der Fall?

Die ersten beiden Fragen entscheiden, ob überhaupt ein Steckersolargerät vorliegt. Liegen die Werte darüber, endet das Modul mit dem Hinweis auf das Verfahren beim Netzbetreiber.

```yaml schwarm:frage
id: modulleistung_wp
typ: zahl
einheit: Wp
frage: Wie viel Leistung haben alle Solarmodule zusammen?
erklaerung: Steht auf dem Datenblatt oder Typenschild jedes Moduls als „Pmax“ oder „Nennleistung“, in Watt-Peak (Wp). Bei zwei Modulen mit je 450 Wp sind es 900 Wp. Hängen schon andere Steckersolargeräte am selben Stromzähler, zählen sie mit.
```

```yaml schwarm:frage
id: wechselrichter_va
typ: zahl
einheit: VA
frage: Welche Leistung hat der Wechselrichter?
erklaerung: Steht auf dem Typenschild als maximale Ausgangsleistung, oft in Watt (W) oder Voltampere (VA), beides gilt hier als gleich. Lässt sich der Wechselrichter umstellen, zählt die höchste einstellbare Leistung, auch wenn er gedrosselt ist.
```

## Wohnung und Erlaubnis

```yaml schwarm:frage
id: wohnverhaeltnis
typ: auswahl
optionen: [mieter, eigentuemer_weg, eigentuemer_haus]
frage: Wohnst du zur Miete, in einer Eigentumswohnung oder im eigenen Haus?
erklaerung: Eigentumswohnung heißt, es gibt eine Eigentümergemeinschaft (WEG) mit Verwaltung und Versammlung.
```

```yaml schwarm:frage
id: denkmalschutz
typ: auswahl
optionen: [ja, nein, unbekannt]
frage: Steht das Haus unter Denkmalschutz oder in einem Gebiet mit Erhaltungssatzung?
erklaerung: Wer unsicher ist, fragt Vermieter, Hausverwaltung oder die untere Denkmalschutzbehörde der Stadt.
```

## Technik

```yaml schwarm:frage
id: speicher
typ: ja_nein
frage: Gehört ein Batteriespeicher zur Anlage?
```

```yaml schwarm:frage
id: verguetung_gewuenscht
typ: ja_nein
frage: Möchtest du für Strom, den du ins Netz abgibst, eine Vergütung bekommen?
erklaerung: Bei Steckersolargeräten lohnt sich das fast nie. Wer sie will, muss sich beim Netzbetreiber melden und verliert die meisten Vereinfachungen.
```

## Stand und Förderung

```yaml schwarm:frage
id: bereits_gekauft
typ: ja_nein
frage: Hast du die Anlage schon gekauft oder bestellt?
erklaerung: Wichtig für Förderprogramme, die einen Antrag vor dem Kauf verlangen.
```

```yaml schwarm:frage
id: in_betrieb
typ: ja_nein
frage: Ist die Anlage schon angeschlossen?
```

```yaml schwarm:frage
id: inbetriebnahme_datum
typ: datum
nur_wenn: in_betrieb == ja
frage: Seit wann ist sie angeschlossen?
erklaerung: Ab diesem Tag läuft die Monatsfrist für das Marktstammdatenregister.
```

```yaml schwarm:frage
id: bundesland
typ: auswahl
optionen: [sachsen, anderes]
frage: In welchem Bundesland steht die Anlage?
```

```yaml schwarm:frage
id: gemeinde
typ: auswahl
optionen: [leipzig, andere]
nur_wenn: bundesland == sachsen
frage: In welcher Stadt oder Gemeinde?
erklaerung: Bisher ist nur für Leipzig ein Programm erfasst. Für andere Orte sucht der Agent selbst und sagt, dass das Modul dazu nichts Geprüftes enthält.
```

```yaml schwarm:frage
id: leipzig_pass
typ: ja_nein
nur_wenn: gemeinde == leipzig
frage: Hast du einen gültigen Leipzig-Pass?
```

```yaml schwarm:frage
id: frueher_gefoerdert
typ: ja_nein
nur_wenn: gemeinde == leipzig
frage: Hast du für ein Steckersolargerät schon einmal Förderung bekommen, etwa von der SAB?
```
