# Module

Je Verwaltungsvorgang ein Ordner. Aufbau und Schema-Blöcke: [Entscheidung 0001](../entscheidungen/0001-modulformat-erster-entwurf.md). Das Format ist ein erster Entwurf und wird an den ersten Modulen erprobt. Die Fallakte mit den echten Angaben liegt nie hier, sondern bei der Person ([Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md)).

| Modul | Vorgang | Reifegrad | Stand |
|---|---|---|---|
| [lohnsteuer-anmeldung](lohnsteuer-anmeldung/) | Lohnsteuer-Anmeldung einer GmbH oder UG für den beherrschenden Gesellschafter-Geschäftsführer | 1 Entwurf | 24.12.2026 |

## Prüfen

```bash
uv run werkzeuge/pruefen.py module/lohnsteuer-anmeldung
```

Das Skript liest alle Schema-Blöcke, prüft Verweise auf Felder, Regeln und Quellen und wertet jede Regel für jeden Testfall aus. Nennt `modul.yaml` einen Rechner, rechnet es zusätzlich alle Fälle in `rechenfaelle/` nach ([Entscheidung 0002](../entscheidungen/0002-rechner-im-kern.md)). Es endet mit Exit-Code 0 nur, wenn alles stimmt.
