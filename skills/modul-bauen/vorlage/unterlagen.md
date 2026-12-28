# Unterlagen

Welche Unterlagen der Agent für den Vorgang braucht, woher sie kommen und wann sie fällig sind ([Entscheidung 0011](../../entscheidungen/0011-unterlagen.md)). Nachweise zum Aufbewahren stehen in `fristen-nachweise.md`.

```yaml schwarm:unterlage
id: beispiel_bescheid
was: <Unterlage, so wie die Person sie kennt>
gilt_fuer: alle              # alle oder eine Teilgruppe, die das Modul unterscheidet
wofuer: [beispiel_betrag]    # Felder aus fragen.md oder rechner.md, die daraus kommen
zufuehrung: person           # person, abruf_persoenlich (eigener Zugang), abruf_offen (frei zugänglich)
wege: [<wie die Unterlage kommt, etwa Brief, Portal, Download>]
takt: jaehrlich              # einmalig, monatlich, jaehrlich, anlass
wann: <woran die Person merkt, dass sie fällig ist>
herkunft: recherche          # erfahrung (aus einem echten Fall, verallgemeinert) oder recherche
erfahrung: <was in einem echten Fall auffiel, ohne Daten der Person>
```
