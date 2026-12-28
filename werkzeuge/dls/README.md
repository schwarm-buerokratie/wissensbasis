# Digitale LohnSchnittstelle (DLS)

Grundlage für `werkzeuge/lohn_dls.py`. Je Version des BZSt ein Ordner.

| Datei | Herkunft |
|---|---|
| `2027.1/gdpdu-01-09-2004.dtd` | unverändert aus dem DLS-Paket 2027.1 des BZSt |
| `2027.1/felder.csv` | mit `felder_erzeugen.py` erzeugt aus `DLS_Lohn_Datensatzbeschreibung_2027.1.xlsx` und `DLS_Lohn_Beispiel_index_2027.1.xml`: Datei, Feld, Typ, Nachkommastellen, Beschreibung, Schlüssel und die Jahre, in denen das Feld gilt |

Quelle: [Digitale LohnSchnittstelle beim BZSt](https://www.bzst.de/DE/Unternehmen/Aussenpruefungen/DigitaleLohnschnittstelle/digitalelohnschnittstelle.html), Paket `DLS_Paket.zip`, Version 2027.1, Stand 30.09.2026, veröffentlicht am 03.11.2026.

Beim Erzeugen stimmten Feldreihenfolge und Typen der Tabelle mit dem Beispiel-index.xml überein. Einzige Abweichung: Das Feld heißt in der Tabelle `Vers_Bez`, im Beispiel `Vers_bez`. Übernommen ist die Schreibweise des Beispiels.

## Regeln aus dem Fragen-und-Antworten-Katalog 2027.1

- Alle Felder liefern, in der Reihenfolge der Beschreibung. Gilt ein Feld im Jahr nicht, bleibt es leer (Abschnitt IV).
- `index.xml` in UTF-8, Datendateien in Windows ANSI (Nr. 1). Trennzeichen, Zeilenende und Textbegrenzer sind die Voreinstellungen der DTD: `;`, CRLF, `"`. Ohne `Range` im index.xml hat keine Datei eine Kopfzeile.
- Ein Datenbestand je Kalenderjahr in eigenem Unterordner (Nr. 1, 13). Er enthält alle Sätze, die das Jahr über Abrechnungszeitraum, Anmeldezeitraum oder Zahltag berühren (Nr. 11).
- Numerische Felder mit Null als `0`, unbelegte Felder leer, unbelegte Datumsfelder `00.00.0000` (Nr. 9). Ja/Nein-Felder exakt `ja` oder `nein` (Nr. 20).
- Korrekturen als Differenz zur ersten Buchung, mit Abrechnungszähler ab 2, nie Storno oder Überschreiben (Nr. 14, 15).
- Änderungszähler der Stammdaten beginnt je Jahr mit 1, Abrechnungsdaten tragen den jeweils gültigen Wert (Nr. 16). Arbeitnehmerstammdaten je Abrechnungsmonat, auch ohne Änderung; eine rückwirkende Korrektur ergibt einen weiteren Satz mit dem Anmeldezeitraum der Korrektur, für ein Vorjahr mit dem erhöhten letzten Vorjahreswert (Nr. 16, `DLS_Lohn_Bsp_Korrekturen_AN_Stammdaten_2027.1.pdf`). Doppelte Sätze in zwei Jahresbeständen entsprechen der Konvention.
- Eine Testmöglichkeit der Finanzverwaltung gibt es nicht (Nr. 25). Neue Version jeweils bis 31. Oktober (Nr. 26).

## Neue Version einspielen

1. Paket vom BZSt laden, neuen Ordner `<version>/` anlegen, DTD kopieren.
2. `uv run werkzeuge/dls/felder_erzeugen.py <paket>/Lohn werkzeuge/dls/<version>/felder.csv` aufrufen und jede gemeldete Abweichung zwischen Tabelle und Beispiel ansehen.
3. In `lohn_dls.py` die Zuordnung `VERSION_FOR_YEAR` ergänzen, neue Pflichtfelder belegen, Tests laufen lassen.
