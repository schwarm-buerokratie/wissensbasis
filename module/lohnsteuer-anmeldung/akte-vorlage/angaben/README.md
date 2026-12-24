# Angaben

Je Abrechnungsmonat eine Eingabedatei `JJJJ-MM.yaml` für `werkzeuge/lohnsteuer.py` und `werkzeuge/lohnbelege.py`. Vorlage: `vorlage.yaml`, Felder in `module/lohnsteuer-anmeldung/rechner.md`.

Belege für einen Monat erzeugen, aus dem Repository heraus:

```bash
uv run werkzeuge/lohnbelege.py <akte>/angaben/JJJJ-MM.yaml <akte>/belege/JJJJ
```
