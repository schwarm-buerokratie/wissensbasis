# Programmablaufpläne zur Lohnsteuer

Das Bundesfinanzministerium veröffentlicht jedes Jahr den Programmablaufplan (PAP) für die maschinelle Berechnung der Lohnsteuer, zusätzlich als XML-Pseudocode. Aus dieser XML-Datei erzeugen wir den Python-Code, mit dem [`werkzeuge/lohnsteuer.py`](../lohnsteuer.py) rechnet. Von Hand geändert wird er nie.

| Datei | Inhalt |
|---|---|
| `Lohnsteuer2026.xml` | PAP 2026 vom 12.11.2025, XML-Fassung 1.0, von [bmf-steuerrechner.de](https://www.bmf-steuerrechner.de/interface/pseudocodes.xhtml) |
| `lohnsteuer2026.py` | daraus erzeugt mit [LstGen](https://github.com/jenner/LstGen) 0.7.1 (MIT-Lizenz, Text in [THIRD-PARTY.md](THIRD-PARTY.md)) |

Quelle des Programmablaufplans: Bundesministerium der Finanzen. Das BMF stellt ihn nach § 39b Abs. 6 EStG auf und macht ihn bekannt. Wir halten ihn deshalb für ein amtliches Werk nach § 5 UrhG. Das Datenportal des BMF nennt für den PAP 2026 allerdings die Lizenz CC BY-ND 4.0. Wir verändern die XML-Datei nicht. Ob der daraus erzeugte Code unter diese Angabe fiele, ist ungeklärt, siehe [Konzept Open-Source-Werkzeuge und Haftung](../../konzepte/open-source-werkzeuge-und-haftung.md).

## Neuen PAP aufnehmen

```bash
curl -L -o werkzeuge/pap/Lohnsteuer2027.xml \
  "https://www.bmf-steuerrechner.de/jakarta.faces.resource/daten/xmls/Lohnsteuer2027.xml.xhtml"
uvx lstgen==0.7.1 -l python -x werkzeuge/pap/Lohnsteuer2027.xml \
  --class-name Lohnsteuer2027 --outfile werkzeuge/pap/lohnsteuer2027.py
```

Danach den Kopfkommentar wie in `lohnsteuer2026.py` ergänzen, in `PAP_FOR_YEAR` in `werkzeuge/lohnsteuer.py` eintragen und für jedes Modul, das den Rechner nutzt, Rechenfälle des neuen Jahres mit `--bmf` abgleichen.
