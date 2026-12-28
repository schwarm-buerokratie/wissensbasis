# Programmablaufpläne zur Lohnsteuer

Das Bundesfinanzministerium veröffentlicht jedes Jahr den Programmablaufplan (PAP) für die maschinelle Berechnung der Lohnsteuer, zusätzlich als XML-Pseudocode. Aus dieser XML-Datei erzeugen wir den Python-Code, mit dem [`werkzeuge/lohnsteuer.py`](../lohnsteuer.py) rechnet. Von Hand geändert wird er nie.

| Datei | Inhalt |
|---|---|
| `Lohnsteuer2026.xml` | PAP 2026 vom 12.11.2025, XML-Fassung 1.0, von [bmf-steuerrechner.de](https://www.bmf-steuerrechner.de/interface/pseudocodes.xhtml) |
| `lohnsteuer2026.py` | daraus erzeugt mit [LstGen](https://github.com/jenner/LstGen) 0.7.1 (MIT-Lizenz, Text in [THIRD-PARTY.md](THIRD-PARTY.md)) |
| `Lohnsteuer2022.xml` | PAP 2022 in der ursprünglichen Fassung, für Lohnzahlungszeiträume ab Januar 2022 |
| `Lohnsteuer2022Juni.xml` | PAP 2022, geändert nach dem Steuerentlastungsgesetz 2022 (höherer Grundfreibetrag und Arbeitnehmer-Pauschbetrag rückwirkend ab 01.01.2022), für Lohnzahlungszeiträume ab Juni 2022 |
| `lohnsteuer2022.py`, `lohnsteuer2022juni.py` | daraus erzeugt wie oben |

**Herkunft der PAP 2022.** Das BMF bietet nur noch die Pläne der letzten beiden Jahre zum Herunterladen an. Die beiden Fassungen 2022 stammen deshalb aus Kopien in öffentlichen Repositorien, die sie damals beim BMF geladen haben. Wir haben je zwei unabhängige Kopien verglichen, sie stimmen bis auf Leerraum, das Byte-Order-Mark und die Schreibweise `>` statt `&gt;` überein:

- ursprüngliche Fassung: [MarcelLehmann/Lohnsteuer](https://github.com/MarcelLehmann/Lohnsteuer) im Stand vom 14.12.2021 (hier abgelegt) und `Lohnsteuer2022Big.xml` aus [taxcalcs/taxxmls](https://github.com/taxcalcs/taxxmls)
- Fassung ab Juni: MarcelLehmann/Lohnsteuer im Stand vom 20.12.2022 (hier abgelegt), byte-gleich in [bastie/LStXML2Code](https://github.com/bastie/LStXML2Code) und [samysweb/AAAI24-Fairness](https://github.com/samysweb/AAAI24-Fairness), inhaltlich gleich mit `Lohnsteuer2022MaiBig.xml` aus taxcalcs/taxxmls

Erkennbar sind die Fassungen am Grundfreibetrag: 9.984 € in der ursprünglichen, 10.347 € in der geänderten. Geprüft sind sie an sieben echten Abrechnungsmonaten, die eine Kanzlei 2022 zuerst mit der alten und nach der Änderung mit der neuen Fassung gerechnet hat: alle Werte auf den Cent. Gerechnet wird 2022 nur für Nachrechnungen und Szenarien. Welche Fassung für welchen Monat gilt, steht in `PAP_VERSIONS` in `werkzeuge/lohnsteuer.py`.

Quelle des Programmablaufplans: Bundesministerium der Finanzen. Das BMF stellt ihn nach § 39b Abs. 6 EStG auf und macht ihn bekannt. Wir halten ihn deshalb für ein amtliches Werk nach § 5 UrhG. Das Datenportal des BMF nennt für den PAP 2026 allerdings die Lizenz CC BY-ND 4.0. Wir verändern die XML-Datei nicht. Ob der daraus erzeugte Code unter diese Angabe fiele, ist ungeklärt, siehe [Konzept Open-Source-Werkzeuge und Haftung](../../konzepte/open-source-werkzeuge-und-haftung.md).

## Neuen PAP aufnehmen

```bash
curl -L -o werkzeuge/pap/Lohnsteuer2027.xml \
  "https://www.bmf-steuerrechner.de/jakarta.faces.resource/daten/xmls/Lohnsteuer2027.xml.xhtml"
uvx lstgen==0.7.1 -l python -x werkzeuge/pap/Lohnsteuer2027.xml \
  --class-name Lohnsteuer2027 --outfile werkzeuge/pap/lohnsteuer2027.py
```

Danach den Kopfkommentar wie in `lohnsteuer2026.py` ergänzen, in `PAP_FOR_YEAR` in `werkzeuge/lohnsteuer.py` eintragen und für jedes Modul, das den Rechner nutzt, Rechenfälle des neuen Jahres mit `--bmf` abgleichen.
