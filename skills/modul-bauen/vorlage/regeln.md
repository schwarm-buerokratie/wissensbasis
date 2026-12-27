# Regeln

Jede Regel ergibt ja oder nein. Format und Operatoren: [Entscheidung 0001](../../entscheidungen/0001-modulformat-erster-entwurf.md). Beträge ermittelt keine Regel, sondern ein Rechner im Kern ([Entscheidung 0002](../../entscheidungen/0002-rechner-im-kern.md)).

Jede Regel trägt einen Status ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)): `belegt` mit `belege` (Quelle, Fundstelle, Zitat aus dem abgelegten Wortlaut), `ausgelegt` mit einer `begruendung` aus [begruendungen.md](begruendungen.md), `vermutet` mit einer Begründung, die unter `offen` sagt, was fehlt.

`rolle: weiche` steht bei Regeln, die über den Zweig entscheiden: Ergibt eine nein, endet das Modul ([Entscheidung 0008](../../entscheidungen/0008-relevante-regeln-finden.md)). Eine Weiche braucht `wenn_nein` und Testfälle mit ja und mit nein.

## Passt das Modul?

```yaml schwarm:regel
id: modul_passt
rolle: weiche
wenn:
  alle:
    - beispiel_voraussetzung == ja
status: belegt
belege:
  - {quelle: beispiel-gesetz, fundstelle: "Abs. 1 Satz 1", zitat: "<Satz genau so, wie er im Wortlaut unter quellen/ steht>"}
wenn_ja: <was das für die Person heißt>
wenn_nein: <warum das Modul hier endet und wohin sie sich wenden kann>
```
