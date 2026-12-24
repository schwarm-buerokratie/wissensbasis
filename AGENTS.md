# Hinweise für Agenten

Dieses Repository ist öffentlich. Es enthält allgemeingültiges Wissen über Verwaltungsvorgänge, keine Daten einzelner Menschen.

## Bevor du mit einem Vorgang anfängst

1. **Fallakte klären.** Frag die Person, wo die Fallakte für diesen Vorgang liegt oder liegen soll. Empfohlen ist `../akten/<modul-id>/<kurzname>/`, also neben diesem Repository. Gibt es noch keine, leg sie an: `uv run werkzeuge/akte.py neu <modul-id> <ordner>`. Siehe [Entscheidung 0003](entscheidungen/0003-modul-und-fallakte.md).
2. **Modul lesen.** `module/<id>/SKILL.md` beschreibt den Ablauf.

## Wohin was gehört

| Was | Wohin |
|---|---|
| Angaben der Person, Bescheide, Belege, Beträge, Verlauf | in die Fallakte |
| Allgemeine Erkenntnis (Stolperstein, Regel, Quelle) | ins Modul, vorher verallgemeinert und anonymisiert |
| Testfälle, Beispiele | ins Modul, nur ausgedacht, mit `ausgedacht: true` |

Schreib nie echte Namen, Anschriften, Kennnummern, Geburtsdaten oder Beträge eines Falls in dieses Repository, in Issues oder in Discussions. Im Zweifel in die Akte.

## Prüfen

```bash
uv run werkzeuge/pruefen.py module/<id>
```

Das Skript prüft auch, ob etwas nach Personendaten aussieht.
