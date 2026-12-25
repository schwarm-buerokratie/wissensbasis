# Quellen

Rangfolge der Quellen: Skill `modul-bauen`, Schritt 2. Jede Quelle verweist auf eine feste Fassung ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md), Abschnitt 3). `uv run werkzeuge/quelle_sichern.py module/neues-modul --alle` legt den Wortlaut unter `quellen/` ab und trägt `abgerufen`, `schnappschuss` und bei Gesetzen `veroeffentlichung` (letztes eingearbeitetes Änderungsgesetz) ein. Seiten von Behörden bekommen nur den Hash des Abrufs (`abruf_sha256`), Fachliteratur wird nur zitiert.

## Gesetze

```yaml schwarm:quelle
id: beispiel-gesetz
titel: <§ und Gesetz, mit Kurztitel>
url: https://www.gesetze-im-internet.de/
fassung: <Stand oder Datum der Fassung>
art: gesetz
```
