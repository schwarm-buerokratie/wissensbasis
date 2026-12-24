# Module

Je Verwaltungsvorgang ein Ordner. Aufbau und Schema-Blöcke: [Entscheidung 0001](../entscheidungen/0001-modulformat-erster-entwurf.md). Das Format ist ein erster Entwurf und wird am ersten Modul erprobt.

| Modul | Vorgang | Reifegrad | Stand |
|---|---|---|---|
| [steckersolar](steckersolar/) | Steckersolargerät anmelden, Förderung in Sachsen prüfen | 1 Entwurf | 24.12.2026 |

## Prüfen

```bash
uv run werkzeuge/pruefen.py module/steckersolar
```

Das Skript liest alle Schema-Blöcke, prüft Verweise auf Felder, Regeln und Quellen und wertet jede Regel für jeden Testfall aus. Es endet mit Exit-Code 0 nur, wenn alles stimmt.
