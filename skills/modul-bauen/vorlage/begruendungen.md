# Begründungen

Warum eine Regel gilt, wenn sie nicht wörtlich in einer Quelle steht ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md), Abschnitt 1). Jeder Schritt hat genau eines: `beleg` (Quelle, Fundstelle, möglichst Zitat), `verweis` auf eine andere Begründung oder `schluss: true`. Was nicht belegt ist, steht unter `offen`. Eine Begründung nur aus Fachliteratur trägt höchstens `ausgelegt`.

```yaml schwarm:begruendung
id: <kurzer-name>
these: <Was die Regel sagt, als ein Satz.>
schritte:
  - aussage: <Erster Schritt.>
    beleg: {quelle: beispiel-gesetz, fundstelle: "Abs. 2", zitat: "<Wortlaut>"}
  - aussage: <Daraus folgt die Regel.>
    schluss: true
offen: <Was nicht an einer Quelle geprüft ist.>
```
