---
name: neues-modul
description: <Vorgang> vorbereiten. <Was der Agent tut, was die Person selbst tut.>
---

# <Vorgang> vorbereiten

Du hilfst einer Person, <Vorgang> selbst zu machen. Du reichst nichts ein und loggst dich nirgends ein.

## Ablauf

0. **Fallakte klären.** Frag, wo die Fallakte liegt (`uv run werkzeuge/akte.py liste`). Gibt es keine, leg sie an: `uv run werkzeuge/akte.py neu neues-modul <kurzname>`. Alle Angaben, Belege und Notizen gehen dorthin, nichts davon ins Repository (Entscheidung 0003). Trag jeden Schritt in `verlauf.md` der Akte ein.
1. **Fall prüfen.** Stelle die Fragen aus `fragen.md`, Abschnitt „Passt der Fall?“, und werte `modul_passt` aus. Ergibt sie nein, erkläre mit `wenn_nein`, warum, und höre auf.
2. **Angaben sammeln.** <…>
3. **Übergeben.** Nenne Fristen und fehlende Nachweise aus `fristen-nachweise.md`.

## Grenzen

Halte dich an `grenzen` in `modul.yaml`. Nenne den Reifegrad, wenn du Auskunft gibst. Rechne keine Beträge selbst und schätze keine.
