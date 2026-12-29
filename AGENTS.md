# Hinweise für Agenten

Dieses Repository ist öffentlich. Es enthält allgemeingültiges Wissen über Verwaltungsvorgänge, keine Daten einzelner Menschen.

## Bevor du mit einem Vorgang anfängst

1. **Fallakte klären.** Frag die Person, wo die Fallakte für diesen Vorgang liegt oder liegen soll. `uv run werkzeuge/akte.py ort` zeigt den Aktenort (Standard: `../akten/`, neben diesem Repository; die Person kann einen anderen wählen), `liste` die vorhandenen Akten. Gibt es noch keine, leg sie an: `uv run werkzeuge/akte.py neu <modul-id> <kurzname>`, für Lohnmodule die Lohnakte des Arbeitgebers mit `uv run werkzeuge/akte.py neu lohn <kurzname>` und je Person `akte.py person <akte>` ([Entscheidung 0014](entscheidungen/0014-lohnakte-je-arbeitgeber.md)). Siehe [Entscheidung 0003](entscheidungen/0003-modul-und-fallakte.md). Nennt `akte.yaml` unter `betrieb:` weitere Unterlagen der Person, lies sie, bevor du etwas empfiehlst ([Entscheidung 0009](entscheidungen/0009-akte-und-betrieb.md)).
2. **Modul lesen.** `module/<id>/SKILL.md` beschreibt den Ablauf.

## Wenn du ein Modul baust

Folge dem Skill [`skills/modul-bauen/SKILL.md`](skills/modul-bauen/SKILL.md): Konzept, Quellen, Modul nach Vorlage, Testfälle, Stolpersteine aus dem eigenen Vorgang.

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
