# Programmablaufpläne zur Lohnsteuer

Das Bundesfinanzministerium veröffentlicht jedes Jahr den Programmablaufplan (PAP) für die maschinelle Berechnung der Lohnsteuer, zusätzlich als XML-Pseudocode. Aus dieser XML-Datei erzeugen wir den Python-Code, mit dem [`werkzeuge/lohnsteuer.py`](../lohnsteuer.py) rechnet. Von Hand geändert wird er nie.

| Datei | Inhalt |
|---|---|
| `Lohnsteuer2026.xml` | PAP 2026 vom 12.11.2025, XML-Fassung 1.0, von [bmf-steuerrechner.de](https://www.bmf-steuerrechner.de/interface/pseudocodes.xhtml) |
| `lohnsteuer2026.py` | daraus erzeugt mit [LstGen](https://github.com/jenner/LstGen) 0.7.1 (MIT-Lizenz) |

Die XML-Datei ist ein amtliches Werk und frei verwendbar.

## Neuen PAP aufnehmen

```bash
curl -L -o werkzeuge/pap/Lohnsteuer2027.xml \
  "https://www.bmf-steuerrechner.de/jakarta.faces.resource/daten/xmls/Lohnsteuer2027.xml.xhtml"
uvx lstgen==0.7.1 -l python -x werkzeuge/pap/Lohnsteuer2027.xml \
  --class-name Lohnsteuer2027 --outfile werkzeuge/pap/lohnsteuer2027.py
```

Danach den Kopfkommentar wie in `lohnsteuer2026.py` ergänzen, in `PAP_FOR_YEAR` in `werkzeuge/lohnsteuer.py` eintragen und für jedes Modul, das den Rechner nutzt, Rechenfälle des neuen Jahres mit `--bmf` abgleichen.
