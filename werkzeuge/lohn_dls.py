# /// script
# requires-python = ">=3.11"
# ///
"""Export one payroll year in the format of the Digitale LohnSchnittstelle (DLS).

Usage:
  uv run werkzeuge/lohn_dls.py <akte> JAHR [ZIELORDNER]
  uv run werkzeuge/lohn_dls.py BELEGORDNER JAHR ZIELORDNER

With a Lohnakte (Entscheidung 0014) the export covers all persons under
<akte>/personen/*/belege/ and lands in <akte>/dls/JAHR/ unless ZIELORDNER is
given: employee master data, wage types and accounts of every person, the
employer and program records once, the wage types used by anyone once.

BELEGORDNER holds stammdaten-JJJJ.csv and lohnjournal-JJJJ.csv written by
lohnbelege.py. The files of the year before and after are read from the
sibling folders belege/JJJJ, so a correction booked across the turn of the
year appears in both years (DLS FAQ Nr. 11, Beispiel Korrekturen Nr. 2). The export lands in ZIELORDNER/JAHR/: index.xml, the DTD and
seven data files, as the tax office expects them in a Lohnsteuer-Außenprüfung
(§ 4 Abs. 2a LStDV, BMF-Schreiben vom 26.05.2017).

Format (DLS-Paket des BZSt, werkzeuge/dls/<version>/): index.xml in UTF-8,
data files in Windows ANSI (cp1252), separator ';', text in double quotes
where needed, CRLF, no header line, decimal comma, dates DD.MM.YYYY. Fields
not valid in the year stay empty; empty dates are 00.00.0000 (DLS FAQ Nr. 9).
The finance administration offers no test service (DLS FAQ Nr. 25); check the
result against the description yourself.
"""

from __future__ import annotations

import csv
import io
import shutil
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lohnakte  # noqa: E402
import lohnkonto as lk  # noqa: E402

DLS_DIR = Path(__file__).parent / "dls"
VERSION_FOR_YEAR = {2026: "2027.1", 2027: "2027.1"}
SOFTWARE = {
    "Softwarehersteller": "Schwarm-Bürokratie (gemeinschaftliches Projekt)",
    "Softwarebezeichnung": "Schwarm-Bürokratie wissensbasis, werkzeuge/lohnbelege.py",
    "Anschrift": "https://github.com/schwarm-buerokratie/wissensbasis",
}
KONFESSION = {"keine": "--", "ev": "ev", "rk": "rk"}


class ExportError(ValueError):
    pass


def load_fields(version: str) -> dict[str, list[dict]]:
    tables: dict[str, list[dict]] = {}
    with (DLS_DIR / version / "felder.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["gueltig"] = {int(y) for y in row["gueltig"].split()}
            tables.setdefault(row["datei"], []).append(row)
    return tables


def de_date(iso: str) -> str:
    if not iso or iso == "offen":
        return ""
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y}"


def number(value, decimals: int) -> str:
    if value in ("", None):
        return ""
    q = Decimal(1).scaleb(-decimals)
    return f"{Decimal(str(value)).quantize(q)}".replace(".", ",")


def render(fields: list[dict], values: dict, year: int) -> list[str]:
    out = []
    for f in fields:
        name, typ = f["feld"], f["typ"]
        if year not in f["gueltig"]:
            out.append("")
            continue
        v = values.get(name, "")
        if typ == "Date":
            out.append(de_date(v) or "00.00.0000")
        elif typ == "Numeric":
            out.append(number(v, int(f["dezimale"])))
        elif (
            v == ""
            and f["schluessel"] == "ja / nein"
            and name in values.get("_nein", ())
        ):
            out.append("nein")
        else:
            out.append(str(v))
    return out


def yes(flag: bool) -> str:
    return "ja" if flag else "nein"


def collect(folder: Path, year: int) -> tuple[list[dict], dict[tuple[str, str], dict]]:
    """Journal rows touching the year (DLS FAQ Nr. 11) and master records by (year, aend_zahl)."""
    rows, masters = [], {}
    for y in (year - 1, year, year + 1):
        jpath = lk.year_file(folder, "lohnjournal", y)
        mpath = lk.year_file(folder, "stammdaten", y)
        for path, cols in ((jpath, lk.JOURNAL_COLUMNS), (mpath, lk.MASTER_COLUMNS)):
            problems = lk.verify(path, cols)
            if problems:
                raise ExportError("Prüfsummenkette beschädigt:\n" + "\n".join(problems))
        for m in lk.read(mpath):
            masters[(str(y), m["aend_zahl"])] = m
        for r in lk.read(jpath):
            touched = {int(r["abr_jahr"]), int(r["anm_jahr"])}
            if r["zahl_datum"][:4].isdigit():
                touched.add(int(r["zahl_datum"][:4]))
            if year in touched:
                rows.append(r)
    if not rows:
        raise ExportError(f"Keine Buchungen für {year} in {folder}")
    return rows, masters


def build(
    folder: Path, year: int
) -> tuple[dict[str, list[list[str]]], dict, str, dict]:
    version = VERSION_FOR_YEAR.get(year)
    if not version:
        raise ExportError(
            f"Für {year} ist keine DLS-Version hinterlegt (werkzeuge/dls/)"
        )
    fields = load_fields(version)
    rows, masters = collect(folder, year)
    nein_lohnart = {
        f["feld"]
        for f in fields["lohnartenstammdaten.csv"]
        if f["schluessel"] == "ja / nein"
    }

    def master_of(r: dict) -> dict:
        m = masters.get((r["abr_jahr"], r["aend_zahl"]))
        if not m:
            raise ExportError(
                f"Stammdaten Nr. {r['aend_zahl']} für {r['abr_jahr']} fehlen"
            )
        return m

    latest = (
        masters[max((k for k in masters if k[0] == str(year)), key=lambda k: int(k[1]))]
        if any(k[0] == str(year) for k in masters)
        else master_of(rows[-1])
    )
    keys = lambda r: {  # noqa: E731
        "Abr_Jahr": r["abr_jahr"],
        "Abr_Mon": r["abr_mon"],
        "Anm_Jahr": r["anm_jahr"],
        "Anm_Ztr": r["anm_ztr"],
        "Aend_Zahl": r["aend_zahl"],
    }
    data: dict[str, list[list[str]]] = {}
    versions = sorted({r["programm"] for r in rows})
    data["programminfo.csv"] = [
        render(
            fields["programminfo.csv"],
            {**SOFTWARE, "Version": ", ".join(versions), "DLS_Version": version},
            year,
        )
    ]
    data["arbeitgeberstammdaten.csv"] = [
        render(
            fields["arbeitgeberstammdaten.csv"],
            {
                "AG_ST_Nr": latest["ag_steuernummer"],
                "AG_Name": latest["ag_name"],
                "AG_Strasse_Nr": latest["ag_strasse"],
                "AG_Plz": latest["ag_plz"],
                "AG_Ort": latest["ag_ort"],
                "Betr_FA_Name": latest["ag_finanzamt"],
                "BUFA_Nr_BFA": latest["ag_bufa_nr"],
            },
            year,
        )
    ]

    # Employee master data: one record per payroll period and change counter (FAQ Nr. 16).
    an_rows, sv_rows = [], []
    for k in sorted(
        {
            (
                r["abr_jahr"],
                int(r["abr_mon"]),
                r["anm_jahr"],
                int(r["anm_ztr"]),
                int(r["aend_zahl"]),
            )
            for r in rows
        }
    ):
        r = next(
            x
            for x in rows
            if (
                x["abr_jahr"],
                int(x["abr_mon"]),
                x["anm_jahr"],
                int(x["anm_ztr"]),
                int(x["aend_zahl"]),
            )
            == k
        )
        m = master_of(r)
        an_rows.append(
            render(
                fields["arbeitnehmerstammdaten.csv"],
                {
                    **keys(r),
                    "Pers_Nr": m["an_personalnummer"],
                    "ID_Nr": m["an_steuer_id"],
                    "AN_Vorname": m["an_vorname"],
                    "AN_Nachname": m["an_nachname"],
                    "AN_Geb_Name": m["an_geburtsname"],
                    "AN_Titel": m["an_titel"],
                    "AN_Strasse_Nr_HW": m["an_strasse"],
                    "AN_PLZ_HW": m["an_plz"],
                    "AN_Ort_HW": m["an_ort"],
                    "AN_Land_HW": m["an_land"],
                    "Geb_Dat": m["an_geburtsdatum"],
                    "Geschl": m["an_geschlecht"],
                    "Eintritt": m["an_eintritt"],
                    "Austritt": m["an_austritt"],
                    "St_Kl": m["steuerklasse"],
                    "AN_Konf": KONFESSION.get(m["konfession"], m["konfession"]),
                    "KFB": m["kinderfreibetraege"],
                    "Stpfl": "ub",
                    "DBA": "nein",
                    "ATE": "nein",
                    "Grenzg": "nein",
                    "JFB": Decimal(m["freibetrag_monat"]) * 12,
                    "MFB": m["freibetrag_monat"],
                    "HZB": Decimal(m["hinzurechnung_monat"]) * 12,
                    "Berufs_Bez": m["an_berufsbezeichnung"],
                    "Gerf_Besch_2vH": "nein",
                    "Heuer_KZ": "nein",
                    "V_Empf_KZ": "nein",
                    "ELSTAM_Abruf": yes(bool(m["elstam_abruf"])),
                    "ELSTAM_Abruf_Dat": m["elstam_abruf"],
                    "Werk_AN_Strasse_Nr": m["ag_strasse"],
                    "Werk_AN_PLZ": m["ag_plz"],
                    "Werk_AN_Ort": m["ag_ort"],
                },
                year,
            )
        )
        sv_rows.append(
            render(
                fields["sozialversicherungsdaten.csv"],
                {
                    **keys(r),
                    "Pers_Nr": m["an_personalnummer"],
                    "ID_Nr": m["an_steuer_id"],
                },
                year,
            )
        )
    data["arbeitnehmerstammdaten.csv"] = an_rows

    used = sorted({r["la_nr"] for r in rows})
    la_rows = []
    for nr in used:
        w = lk.WAGE_TYPES[nr]
        la_rows.append(
            render(
                fields["lohnartenstammdaten.csv"],
                {
                    "_nein": nein_lohnart,
                    "LA_Nr": w.nr,
                    "LA_Beginn": "-".join(
                        reversed(lk.WAGE_TYPES_VALID_FROM.split("."))
                    ),
                    "LA_Bez": w.name,
                    "NBA_Schl": w.nba,
                    "KZ_LSt_Anm": w.lsta_kz,
                    "Nr_e_LSt_Besch": w.lstb_nr,
                    "Ges_Brutto": yes(w.gross),
                    "St_Brutto": yes(w.taxable),
                    "pausch_stfr_Grund": w.legal_basis,
                },
                year,
            )
        )
    data["lohnartenstammdaten.csv"] = la_rows

    master_by_row = {id(r): master_of(r) for r in rows}
    data["lohnartenabrechnungsdaten.csv"] = [
        render(
            fields["lohnartenabrechnungsdaten.csv"],
            {
                **keys(r),
                "Zahl_Datum": r["zahl_datum"],
                "Abr_Zahl": r["abr_zahl"],
                "Pers_Nr": master_by_row[id(r)]["an_personalnummer"],
                "ID_Nr": master_by_row[id(r)]["an_steuer_id"],
                "LA_Nr": r["la_nr"],
                "LA_Bez": r["la_bez"],
                "St_Schl": lk.WAGE_TYPES[r["la_nr"]].tax_key,
                "Betrag": r["betrag"],
            },
            year,
        )
        for r in rows
    ]

    # Wage account data: one record per booking (period, filing period, Abrechnungszähler).
    groups: dict[tuple, list[dict]] = {}
    for r in rows:
        groups.setdefault(
            (
                r["abr_jahr"],
                int(r["abr_mon"]),
                r["anm_jahr"],
                int(r["anm_ztr"]),
                int(r["abr_zahl"]),
            ),
            [],
        ).append(r)
    lk_fields = fields["lohnkontendaten.csv"]
    zero_numeric = {
        f["feld"]: "0"
        for f in lk_fields
        if f["typ"] == "Numeric"
        and f["feld"]
        not in ("Abr_Jahr", "Abr_Mon", "Anm_Jahr", "Anm_Ztr", "Aend_Zahl", "Abr_Zahl")
    }
    konto_rows = []
    for key in sorted(groups):
        g = groups[key]
        r = g[0]
        m = master_of(r)
        tax = lk.total(g, "9000")
        konto_rows.append(
            render(
                lk_fields,
                {
                    **zero_numeric,
                    **keys(r),
                    "Aend_Zahl": max(x["aend_zahl"] for x in g),
                    "Zahl_Datum": r["zahl_datum"],
                    "Abr_Zahl": r["abr_zahl"],
                    "Pers_Nr": m["an_personalnummer"],
                    "ID_Nr": m["an_steuer_id"],
                    "Anz_U": "0",
                    "St_Brutto": sum(
                        (
                            Decimal(x["betrag"])
                            for x in g
                            if lk.WAGE_TYPES[x["la_nr"]].taxable
                        ),
                        Decimal("0.00"),
                    ),
                    "LSt_nach_JA": tax,
                    "LSt_vor_JA": tax,
                    "SolZ": lk.total(g, "9010"),
                    "KiSt_AN": lk.total(g, "9020", "9021"),
                    "Ausz_Betr": lk.total(g, "9900"),
                    "priv_KV_PV_Basis": lk.total(g, "8000"),
                    "St_Tage": "30" if r["abr_zahl"] == "1" else "0",
                },
                year,
            )
        )
    data["lohnkontendaten.csv"] = konto_rows
    data["sozialversicherungsdaten.csv"] = sv_rows
    check_balance(groups)
    return data, fields, version, latest


def check_balance(groups: dict[tuple, list[dict]]) -> None:
    """Gross minus taxes minus net deductions must equal the payout, per booking."""
    for key, g in groups.items():
        gross = sum(
            (Decimal(x["betrag"]) for x in g if lk.WAGE_TYPES[x["la_nr"]].gross),
            Decimal("0"),
        )
        taxes = sum(
            (Decimal(x["betrag"]) for x in g if x["la_nr"] in lk.TAXES), Decimal("0")
        )
        net_ded = sum(
            (Decimal(x["betrag"]) for x in g if lk.WAGE_TYPES[x["la_nr"]].nba == "2"),
            Decimal("0"),
        )
        payout = sum(
            (Decimal(x["betrag"]) for x in g if x["la_nr"] == "9900"), Decimal("0")
        )
        if gross - taxes - net_ded != payout:
            raise ExportError(
                f"Buchung {key}: Brutto {gross} minus Steuern {taxes} minus Abzüge {net_ded} ergibt nicht die Auszahlung {payout}"
            )


def index_xml(fields: dict, version: str, latest: dict, year: int) -> bytes:
    root = ET.Element("DataSet")
    ET.SubElement(root, "Version").text = version
    sup = ET.SubElement(root, "DataSupplier")
    ET.SubElement(sup, "Name").text = latest["ag_name"]
    ET.SubElement(
        sup, "Location"
    ).text = f"{latest['ag_plz']} {latest['ag_ort']}".strip()
    ET.SubElement(
        sup, "Comment"
    ).text = f"Digitale LohnSchnittstelle {version}, Kalenderjahr {year}"
    media = ET.SubElement(root, "Media")
    ET.SubElement(media, "Name").text = f"DLS {year}"
    for url, cols in fields.items():
        t = ET.SubElement(media, "Table")
        ET.SubElement(t, "URL").text = url
        ET.SubElement(t, "Name").text = cols[0]["tabelle"]
        ET.SubElement(t, "Description").text = cols[0]["tabellenbeschreibung"]
        ET.SubElement(t, "DecimalSymbol").text = ","
        ET.SubElement(t, "DigitGroupingSymbol").text = "."
        vl = ET.SubElement(t, "VariableLength")
        for c in cols:
            vc = ET.SubElement(vl, "VariableColumn")
            ET.SubElement(vc, "Name").text = c["feld"]
            ET.SubElement(vc, "Description").text = c["beschreibung"]
            typ = ET.SubElement(vc, c["typ"])
            if c["typ"] == "Numeric" and c["dezimale"] != "0":
                ET.SubElement(typ, "Accuracy").text = c["dezimale"]
            elif c["typ"] == "Date":
                ET.SubElement(typ, "Format").text = "DD.MM.YYYY"
    ET.indent(root)
    body = ET.tostring(root, encoding="unicode")
    head = '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE DataSet SYSTEM "gdpdu-01-09-2004.dtd">\n'
    return (head + body + "\n").encode("utf-8")


def write(
    target: Path, year: int, data: dict, fields: dict, version: str, latest: dict
) -> list[Path]:
    out = target / str(year)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for url, records in data.items():
        buf = io.StringIO()
        csv.writer(buf, delimiter=";", quotechar='"', lineterminator="\r\n").writerows(
            records
        )
        try:
            payload = buf.getvalue().encode("cp1252")
        except UnicodeEncodeError as exc:
            raise ExportError(
                f"{url}: Zeichen {exc.object[exc.start:exc.end]!r} gibt es in Windows ANSI nicht"
            ) from exc
        (out / url).write_bytes(payload)
        written.append(out / url)
    (out / "index.xml").write_bytes(index_xml(fields, version, latest, year))
    shutil.copy(
        DLS_DIR / version / "gdpdu-01-09-2004.dtd", out / "gdpdu-01-09-2004.dtd"
    )
    return [out / "index.xml", *written]


# Files with one record for the whole export, and the wage type list merged by number.
ONCE = ("programminfo.csv", "arbeitgeberstammdaten.csv")


def build_akte(akte: Path, year: int) -> tuple[dict[str, list[list[str]]], dict, str, dict]:
    """Export over all persons of a Lohnakte (Entscheidung 0014)."""
    merged: dict[str, list[list[str]]] = {}
    fields: dict = {}
    version, latest = "", {}
    found = []
    for person in lohnakte.person_dirs(akte):
        folder = person / "belege" / str(year)
        try:
            data, fields, version, own = build(folder, year)
        except ExportError as exc:
            if str(exc).startswith("Keine Buchungen"):
                continue
            raise ExportError(f"Person {person.name}: {exc}") from exc
        found.append(person.name)
        latest = own  # employer fields are the same for every person
        for url, records in data.items():
            if url in ONCE:
                merged.setdefault(url, records)
            elif url == "lohnartenstammdaten.csv":
                have = merged.setdefault(url, [])
                have += [r for r in records if r not in have]
            else:
                merged.setdefault(url, []).extend(records)
    if not found:
        raise ExportError(f"Keine Buchungen für {year} in {akte}/personen/")
    merged["lohnartenstammdaten.csv"].sort(key=lambda r: r[0])
    return merged, fields, version, latest


def main(argv: list[str]) -> int:
    if len(argv) == 2 and lohnakte.is_lohnakte(Path(argv[0])):
        argv = [argv[0], argv[1], str(Path(argv[0]) / "dls")]
    if len(argv) != 3:
        print(__doc__)
        return 2
    folder, year, target = Path(argv[0]), int(argv[1]), Path(argv[2])
    try:
        if lohnakte.is_old_akte(folder):
            raise ExportError(lohnakte.OLD_AKTE_HINT)
        if lohnakte.is_lohnakte(folder):
            data, fields, version, latest = build_akte(folder, year)
        else:
            data, fields, version, latest = build(folder, year)
        written = write(target, year, data, fields, version, latest)
    except (ExportError, lk.LedgerError) as exc:
        print(f"Fehler: {exc}")
        return 1
    for p in written:
        n = len(data.get(p.name, []))
        print(f"{p}" + (f"  ({n} Datensätze)" if p.suffix == ".csv" else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
