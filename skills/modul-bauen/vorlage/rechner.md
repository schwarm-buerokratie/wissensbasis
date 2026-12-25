# Rechner

*Nur, wenn das Modul Beträge braucht ([Entscheidung 0002](../../entscheidungen/0002-rechner-im-kern.md)). Sonst diese Datei löschen.*

<Was der Rechner tut, nach welcher amtlichen Vorschrift, wo der Code liegt.>

## Programmumfang und Grenzen

> **Der Rechner verarbeitet:** <Fälle, die er richtig rechnet.>
>
> **Er verarbeitet nicht:**
>
> - <Fall, der nicht abgedeckt ist, und was stattdessen zu tun ist>
>
> Die Grenzen des ganzen Moduls stehen in [`modul.yaml`](modul.yaml) unter `grenzen:`, einzeln in [luecken.md](luecken.md).

Der Abschnitt steht an hervorgehobener Stelle, weil § 87c Abs. 2 AO das für Programme verlangt, die steuerliche Werte berechnen. Unbekannte Felder in der Eingabedatei sollen eine Warnung über dem Ergebnis auslösen, ein Tippfehler darf nicht still eine Angabe verlieren.

## Freigaben

Vor jeder Freigabe und nach jeder Änderung am Rechner oder an den Rechenfällen:

```bash
uv run werkzeuge/pruefen.py --protokoll --anlass "Freigabe <was sich ändert>" module/neues-modul
```

Das Protokoll landet in `pruefprotokolle/` und wird mit committet. Aufbewahrung fünf Jahre ab Ende des Jahres der Freigabe (§ 87c Abs. 3 AO).

## Eingabe

<Felder der Eingabedatei mit Bedeutung.>

## Belege

Werkzeuge, die Belege erzeugen, hängen den Herkunftsvermerk aus `werkzeuge/herkunft.py` an: Modulstand, angewendete Regeln mit Status und Quellen mit Fassung.
