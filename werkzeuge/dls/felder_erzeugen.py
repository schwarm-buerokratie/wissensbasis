# /// script
# requires-python = ">=3.11"
# dependencies = ["openpyxl>=3"]
# ///
"""Create felder.csv for a DLS version from the BZSt package.

Usage:
  uv run werkzeuge/dls/felder_erzeugen.py <entpacktes DLS-Paket>/Lohn werkzeuge/dls/<version>/felder.csv

Reads DLS_Lohn_Datensatzbeschreibung_*.xlsx and DLS_Lohn_Beispiel_index_*.xml,
compares field order and types of both and reports every difference. Names
and descriptions come from the example index.xml, validity per year from the
spreadsheet.
"""

from __future__ import annotations

import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import openpyxl

TYPES = {"Zeichen": "AlphaNumeric", "Numerisch": "Numeric", "Datum": "Date"}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    src, out = Path(argv[0]), Path(argv[1])
    index = ET.parse(next(src.glob("DLS_Lohn_Beispiel_index_*.xml"))).getroot()
    book = openpyxl.load_workbook(
        next(src.glob("DLS_Lohn_Datensatzbeschreibung_*.xlsx")), data_only=True
    )
    rows, problems = [], 0
    for table, sheet in zip(index.iter("Table"), book.worksheets):
        url, name, desc = (
            table.findtext("URL"),
            table.findtext("Name"),
            table.findtext("Description"),
        )
        if sheet.title != name:
            print(f"Tabellenblatt {sheet.title!r} passt nicht zu {name!r}")
            problems += 1
        cols = []
        for c in table.find("VariableLength").findall("VariableColumn"):
            t = next(x for x in c if x.tag in TYPES.values())
            cols.append(
                (
                    c.findtext("Name"),
                    t.tag,
                    t.findtext("Accuracy") or "0",
                    c.findtext("Description"),
                )
            )
        cells = list(sheet.iter_rows(values_only=True))
        head_at = next(i for i, r in enumerate(cells) if r[0] == "Feldname")
        years = [(j, int(h)) for j, h in enumerate(cells[head_at]) if str(h).isdigit()]
        spec = [r for r in cells[head_at + 1 :] if r[0]]
        if len(spec) != len(cols):
            print(f"{name}: {len(spec)} Felder in der Tabelle, {len(cols)} im Beispiel")
            problems += 1
        for s, (field, typ, acc, fdesc) in zip(spec, cols):
            if s[0].strip() != field:
                print(f"{name}: Tabelle {s[0].strip()!r}, Beispiel {field!r}")
                problems += 1
            dez = str(s[2] if s[2] is not None else 0)
            if TYPES[s[1]] != typ or (typ == "Numeric" and dez != acc):
                print(
                    f"{name}.{field}: Typ {s[1]}/{dez} in der Tabelle, {typ}/{acc} im Beispiel"
                )
                problems += 1
            valid = " ".join(
                str(y) for j, y in years if str(s[j] or "").strip().upper() == "X"
            )
            key = " ".join(str(s[5] or "").split())
            rows.append([url, name, desc, field, typ, acc, fdesc, key, valid])
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "datei",
                "tabelle",
                "tabellenbeschreibung",
                "feld",
                "typ",
                "dezimale",
                "beschreibung",
                "schluessel",
                "gueltig",
            ]
        )
        w.writerows(rows)
    print(f"{len(rows)} Felder nach {out}, {problems} Abweichungen")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
