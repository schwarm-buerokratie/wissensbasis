# Regeln

Jede Regel ergibt ja oder nein. Format und Operatoren: [Entscheidung 0001](../../entscheidungen/0001-modulformat-erster-entwurf.md). Beträge ermittelt keine Regel, sondern ein Rechner im Kern ([Entscheidung 0002](../../entscheidungen/0002-rechner-im-kern.md)).

## Passt das Modul?

```yaml schwarm:regel
id: modul_passt
wenn:
  alle:
    - beispiel_voraussetzung == ja
quellen: [beispiel-gesetz]
wenn_ja: <was das für die Person heißt>
wenn_nein: <warum das Modul hier endet und wohin sie sich wenden kann>
```
