# Lücken

Was dieses Modul bekanntermaßen nicht abdeckt (`art: bekannt`) und wo eine Lücke vermutet wird, weil ein Weg noch an keinem Fall geprüft ist (`art: vermutet`). Format nach [Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md), Abschnitt 4. `wann` ist eine Bedingung über die Felder aus [fragen.md](fragen.md), in derselben Schreibweise wie `wenn` in den Regeln, oder `immer`.

```yaml schwarm:luecke
id: <kurzer-name>
art: bekannt
wann: <feld> == ja
was: <Was das Modul nicht abdeckt und warum.>
folge: <Was der Agent stattdessen tut, etwa an eine Beratung verweisen.>
```
