# Fragen

Der Agent stellt die Fragen in dieser Reihenfolge. Fragen mit `nur_wenn` entfallen, wenn die Bedingung nicht zutrifft.

## Passt der Fall?

```yaml schwarm:frage
id: beispiel_voraussetzung
typ: auswahl
ebene: stamm          # stamm: gilt ab einem Zeitpunkt; monat: nur für einen Zeitraum (Entscheidung 0010)
optionen: [ja, nein]
frage: <Ausschlussfrage>
erklaerung: <in einfacher Sprache, und wo die Person die Antwort findet>
```

## Angaben

```yaml schwarm:frage
id: beispiel_betrag
typ: zahl
ebene: stamm
einheit: Euro
frage: <Frage nach einem Wert>
erklaerung: <wo der Wert steht, etwa auf welchem Bescheid in welcher Zeile>
```
