"""Wage account (Lohnkonto) as an append-only journal.

Shared by lohnbelege.py (books a month) and lohn_dls.py (exports the year).
Two files per payroll year live in the case file next to the documents:

  stammdaten-JJJJ.csv   master data of employer and employee, one row per
                        change, numbered by aend_zahl (DLS Änderungszähler)
  lohnjournal-JJJJ.csv  one row per wage type and booking, numbered by
                        abr_zahl (DLS Abrechnungszähler); corrections are
                        appended as differences, nothing is overwritten

Every row carries the checksum of the previous row (vorgaenger) and its own
(pruefsumme), so a changed or deleted row breaks the chain and verify() finds
it. This follows § 146 Abs. 4 AO and the GoBD (changes must stay visible) and
the DLS rules for corrections (BZSt, DLS FAQ Nr. 14 to 16).
"""

from __future__ import annotations

import csv
import hashlib
import subprocess
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

START = "start"


@dataclass(frozen=True)
class WageType:
    """One Lohnart. Attributes must not change within a year (DLS FAQ Nr. 7)."""

    nr: str
    name: str
    nba: str  # 0 kein Nettobezug/-abzug, 1 Nettobezug, 2 Nettoabzug
    lsta_kz: str  # Kennzahl der Lohnsteuer-Anmeldung, 0 = keine
    lstb_nr: str  # Nummer der Lohnsteuerbescheinigung, 0 = keine
    gross: bool  # im Gesamtbrutto
    taxable: bool  # im Steuerbrutto
    tax_key: str  # St_Schl: 0 nicht zuzuordnen, 1 steuerfrei, 2 laufender Arbeitslohn, 3 sonstiger Bezug
    legal_basis: str = ""  # pausch_stfr_Grund, for tax-free parts


WAGE_TYPES = {
    w.nr: w
    for w in [
        WageType("1000", "Gehalt", "0", "0", "3", True, True, "2"),
        WageType(
            "1010",
            "Zuschuss Krankenversicherung, steuerpflichtig",
            "0",
            "0",
            "3",
            True,
            True,
            "2",
        ),
        WageType(
            "1200",
            "Tantieme (sonstiger Bezug)",
            "0",
            "0",
            "3",
            True,
            True,
            "3",
        ),
        WageType(
            "1100",
            "Sachbezug, steuerfrei bis 50 Euro",
            "0",
            "0",
            "0",
            True,
            False,
            "1",
            "§ 8 Abs. 2 S. 11 EStG",
        ),
        WageType(
            "8000",
            "PKV-Basisbeitrag Kranken- und Pflegeversicherung (Rechengröße)",
            "0",
            "0",
            "0",
            False,
            False,
            "0",
        ),
        WageType("9000", "Lohnsteuer", "0", "42", "4", False, False, "0"),
        WageType("9010", "Solidaritätszuschlag", "0", "49", "5", False, False, "0"),
        WageType(
            "9020", "Kirchensteuer evangelisch", "0", "61", "6", False, False, "0"
        ),
        WageType(
            "9021",
            "Kirchensteuer römisch-katholisch",
            "0",
            "62",
            "6",
            False,
            False,
            "0",
        ),
        WageType(
            "9100",
            "Abzug Sachbezug (nicht ausgezahlt)",
            "2",
            "0",
            "0",
            False,
            False,
            "0",
        ),
        WageType("9900", "Auszahlungsbetrag", "0", "0", "0", False, False, "0"),
    ]
}
WAGE_TYPES_VALID_FROM = "01.01.2026"
TAXES = ("9000", "9010", "9020", "9021")

MASTER_FIELDS = [
    "ag_name",
    "ag_strasse",
    "ag_plz",
    "ag_ort",
    "ag_steuernummer",
    "ag_finanzamt",
    "ag_bufa_nr",
    "an_personalnummer",
    "an_steuer_id",
    "an_vorname",
    "an_nachname",
    "an_geburtsname",
    "an_titel",
    "an_strasse",
    "an_plz",
    "an_ort",
    "an_land",
    "an_geburtsdatum",
    "an_geschlecht",
    "an_eintritt",
    "an_austritt",
    "an_berufsbezeichnung",
    "steuerklasse",
    "kinderfreibetraege",
    "konfession",
    "freibetrag_monat",
    "hinzurechnung_monat",
    "pkv_basisbeitrag_monat",
    "elstam_abruf",
    "sachbezug_bezeichnung",
    "sachbezug_abgabeort",
    "sachbezug_entgelt",
]
# § 4 Abs. 1 Nr. 1 LStDV: name, date of birth, place and address of residence.
MASTER_REQUIRED = {
    "an_vorname": "arbeitnehmer.vorname",
    "an_nachname": "arbeitnehmer.nachname",
    "an_geburtsdatum": "arbeitnehmer.geburtsdatum",
    "an_strasse": "arbeitnehmer.strasse",
    "an_plz": "arbeitnehmer.plz",
    "an_ort": "arbeitnehmer.ort",
    "an_steuer_id": "arbeitnehmer.steuer_id",
    "ag_name": "arbeitgeber.name",
    "ag_steuernummer": "arbeitgeber.steuernummer",
}
META = ["nr", "erfasst", "programm"]
CHAIN = ["vorgaenger", "pruefsumme"]
MASTER_COLUMNS = META + ["aend_zahl", "ab_monat"] + MASTER_FIELDS + CHAIN
JOURNAL_DATA = [
    "abr_jahr",
    "abr_mon",
    "anm_jahr",
    "anm_ztr",
    "abr_zahl",
    "aend_zahl",
    "zahl_datum",
    "la_nr",
    "la_bez",
    "betrag",
]
JOURNAL_COLUMNS = META + JOURNAL_DATA + ["bemerkung"] + CHAIN


class LedgerError(ValueError):
    pass


def program_version() -> str:
    """Tool version for the record: git commit of the repository, if known."""
    here = Path(__file__).resolve().parent
    release = here.parent / "VERSION"
    if release.exists():  # a released package has no git history
        return f"wissensbasis {release.read_text(encoding='utf-8').strip()}"
    try:
        rev = subprocess.run(
            ["git", "-C", str(here), "describe", "--always", "--dirty"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        rev = "unbekannt"
    return f"wissensbasis {rev}"


def checksum(previous: str, row: dict, columns: list[str]) -> str:
    data = previous + "\x1f" + "\x1f".join(str(row.get(c, "")) for c in columns)
    return hashlib.sha256(data.encode()).hexdigest()


def year_file(folder: Path, kind: str, year) -> Path:
    """kind-JJJJ.csv of a year: in folder, else in the sibling folder of that
    year (belege/JJJJ). A correction for December booked in the next year sits
    in the journal of the old year but belongs to a filing of the new one."""
    own = folder / f"{kind}-{year}.csv"
    sibling = folder.parent / str(year) / f"{kind}-{year}.csv"
    return own if own.exists() or not sibling.exists() else sibling


def year_folder(folder: Path, year) -> Path:
    """Folder for documents of a year: the sibling belege/JJJJ if folder is one."""
    return folder.parent / str(year) if folder.name.isdigit() else folder


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def verify(path: Path, columns: list[str]) -> list[str]:
    """Return a list of problems; empty if the chain is intact."""
    problems = []
    previous = START
    data_cols = [c for c in columns if c not in CHAIN]
    rows = read(path)
    if rows and list(rows[0].keys()) != columns:
        return [f"{path.name}: Spalten weichen vom erwarteten Aufbau ab"]
    for i, row in enumerate(rows, start=1):
        if row["nr"] != str(i):
            problems.append(
                f"{path.name}: Zeile {i} trägt Nummer {row['nr']}, Zeilen fehlen oder sind vertauscht"
            )
        if row["vorgaenger"] != previous:
            problems.append(
                f"{path.name}: Zeile {i} passt nicht zur Vorzeile, die Kette ist unterbrochen"
            )
        if row["pruefsumme"] != checksum(row["vorgaenger"], row, data_cols):
            problems.append(f"{path.name}: Zeile {i} wurde nach dem Erfassen geändert")
        previous = row["pruefsumme"]
    return problems


def append(path: Path, columns: list[str], new_rows: list[dict]) -> None:
    """Append rows with number, timestamp, program version and checksum chain."""
    problems = verify(path, columns)
    if problems:
        raise LedgerError(
            "Kette beschädigt, es wird nichts angehängt:\n" + "\n".join(problems)
        )
    rows = read(path)
    previous = rows[-1]["pruefsumme"] if rows else START
    data_cols = [c for c in columns if c not in CHAIN]
    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    version = program_version()
    new_file = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        if new_file:
            writer.writeheader()
        for n, row in enumerate(new_rows, start=len(rows) + 1):
            full = {c: "" for c in columns}
            full.update(row)
            full.update(nr=str(n), erfasst=stamp, programm=version, vorgaenger=previous)
            full["pruefsumme"] = checksum(previous, full, data_cols)
            writer.writerow(full)
            previous = full["pruefsumme"]


# ---------------------------------------------------------------- master data


def iso_date(value, field: str) -> str:
    if value in (None, ""):
        return ""
    if isinstance(value, date):
        return value.isoformat()
    try:
        return date.fromisoformat(str(value)).isoformat()
    except ValueError as exc:
        raise LedgerError(
            f"{field}: Datum im Format JJJJ-MM-TT erwartet"
        ) from exc


def money(value) -> str:
    return f"{Decimal(str(value or 0)):.2f}"


def master_record(data: dict) -> dict:
    """Master data from the payroll input file (rechner.md)."""
    ag = data.get("arbeitgeber", {}) or {}
    an = data.get("arbeitnehmer", {}) or {}
    sb = data.get("sachbezug", {}) or {}
    rec = {
        "ag_name": ag.get("name", ""),
        "ag_strasse": ag.get("strasse", ""),
        "ag_plz": str(ag.get("plz", "")),
        "ag_ort": ag.get("ort", ""),
        "ag_steuernummer": str(ag.get("steuernummer", "")),
        "ag_finanzamt": ag.get("finanzamt", ""),
        "ag_bufa_nr": str(ag.get("bufa_nr", "")),
        "an_personalnummer": str(an.get("personalnummer", "1")),
        "an_steuer_id": str(an.get("steuer_id", "")),
        "an_vorname": an.get("vorname", ""),
        "an_nachname": an.get("nachname", ""),
        "an_geburtsname": an.get("geburtsname", ""),
        "an_titel": an.get("titel", ""),
        "an_strasse": an.get("strasse", ""),
        "an_plz": str(an.get("plz", "")),
        "an_ort": an.get("ort", ""),
        "an_land": an.get("land", "DE"),
        "an_geburtsdatum": iso_date(
            an.get("geburtsdatum"), "arbeitnehmer.geburtsdatum"
        ),
        "an_geschlecht": an.get("geschlecht", ""),
        "an_eintritt": iso_date(an.get("eintritt"), "arbeitnehmer.eintritt"),
        "an_austritt": iso_date(an.get("austritt"), "arbeitnehmer.austritt"),
        "an_berufsbezeichnung": an.get("berufsbezeichnung", "Geschäftsführer"),
        "steuerklasse": str(data.get("steuerklasse", "")),
        "kinderfreibetraege": str(data.get("kinderfreibetraege", 0)),
        "konfession": data.get("kirchensteuer", "keine"),
        "freibetrag_monat": money(data.get("freibetrag_monat", 0)),
        "hinzurechnung_monat": money(data.get("hinzurechnung_monat", 0)),
        "pkv_basisbeitrag_monat": money(data.get("pkv_basisbeitrag_monat", 0)),
        "elstam_abruf": iso_date(data.get("elstam_abruf"), "elstam_abruf"),
        "sachbezug_bezeichnung": sb.get("bezeichnung", ""),
        "sachbezug_abgabeort": sb.get("abgabeort", ""),
        "sachbezug_entgelt": money(sb.get("entgelt", 0)),
    }
    return rec


def missing_master(rec: dict, data: dict) -> list[str]:
    missing = [label for key, label in MASTER_REQUIRED.items() if not rec[key]]
    if (
        Decimal(str(data.get("steuerfreier_sachbezug_monat", 0)))
        and not rec["sachbezug_bezeichnung"]
    ):
        missing.append("sachbezug.bezeichnung (§ 4 Abs. 2 Nr. 3 LStDV)")
    return missing


def current_master(path: Path) -> dict | None:
    rows = read(path)
    return rows[-1] if rows else None


# ---------------------------------------------------------------- periods


def filing_period(month: str, rhythm: str) -> tuple[int, int]:
    """Anmeldungsjahr und -zeitraum as in the DLS (01-12, 41-44, 19)."""
    year, mon = int(month[:4]), int(month[5:7])
    if rhythm == "monat":
        return year, mon
    if rhythm == "quartal":
        return year, 40 + (mon - 1) // 3 + 1
    if rhythm == "jahr":
        return year, 19
    raise LedgerError(
        f"anmeldezeitraum: monat, quartal oder jahr erwartet, gefunden {rhythm!r}"
    )


def period_label(year: int, code: int) -> str:
    if code <= 12:
        return f"{year}-{code:02d}"
    if code == 19:
        return f"{year} (Jahr)"
    return f"{year}, {code - 40}. Quartal"


# ---------------------------------------------------------------- bookings


def amounts_for_month(
    data: dict,
    wage_tax: Decimal,
    soli: Decimal,
    church: Decimal,
    bonus: Decimal = Decimal("0"),
) -> dict[str, Decimal]:
    """Wage types and amounts of one monthly payroll.

    Taxes are the totals of the month, including the tax on a sonstiger Bezug
    (bonus, wage type 1200). The wage account keeps the bonus as its own wage
    type; the Lohnsteuer-Anmeldung only knows the total tax.
    """
    d = lambda k: Decimal(str(data.get(k, 0) or 0))  # noqa: E731
    gross = d("bruttolohn_monat")
    supplement = d("steuerpflichtiger_kv_zuschuss_monat")
    benefit = d("steuerfreier_sachbezug_monat")
    kirche = data.get("kirchensteuer", "keine")
    out = {
        "1000": gross,
        "1010": supplement,
        "1100": benefit,
        "1200": bonus,
        "8000": d("pkv_basisbeitrag_monat")
        if data.get("krankenversicherung") == "privat"
        else Decimal("0"),
        "9000": wage_tax,
        "9010": soli,
        "9020": church if kirche == "ev" else Decimal("0"),
        "9021": church if kirche == "rk" else Decimal("0"),
        "9100": benefit,
    }
    out["9900"] = gross + supplement + bonus - wage_tax - soli - church
    return {k: v.quantize(Decimal("0.01")) for k, v in out.items()}


def booked(rows: list[dict], month: str) -> dict[str, Decimal]:
    year, mon = month[:4], str(int(month[5:7]))
    sums: dict[str, Decimal] = {}
    for r in rows:
        if r["abr_jahr"] == year and r["abr_mon"] == mon:
            sums[r["la_nr"]] = sums.get(r["la_nr"], Decimal("0")) + Decimal(r["betrag"])
    return sums


def last_count(rows: list[dict], month: str) -> int:
    year, mon = month[:4], str(int(month[5:7]))
    return max(
        (
            int(r["abr_zahl"])
            for r in rows
            if r["abr_jahr"] == year and r["abr_mon"] == mon
        ),
        default=0,
    )


def plan_booking(
    rows: list[dict],
    month: str,
    target: dict[str, Decimal],
    pay_date: str,
    filing: tuple[int, int],
    change_count: int,
    correction: bool,
    note: str = "",
) -> tuple[list[dict], int]:
    """Rows to append for one month. Returns (rows, abr_zahl); empty if nothing changed."""
    before = booked(rows, month)
    keys = sorted(set(before) | set(target))
    diff = {k: target.get(k, Decimal("0")) - before.get(k, Decimal("0")) for k in keys}
    first = not before
    if not first and not any(diff.values()):
        return [], last_count(rows, month)
    if not first and not correction:
        changed = ", ".join(
            f"{WAGE_TYPES[k].name} {v:+.2f}" for k, v in diff.items() if v
        )
        raise LedgerError(
            f"{month} ist schon gebucht und die neue Rechnung weicht ab ({changed}). "
            "Abgeschlossene Monate werden nicht überschrieben. Für eine Korrektur mit --korrektur "
            "aufrufen; sie wird als Differenz angehängt (DLS FAQ Nr. 14)."
        )
    count = last_count(rows, month) + 1
    out = []
    for k in keys:
        amount = target.get(k, Decimal("0")) if first else diff[k]
        if not amount and not (first and k == "9000"):
            continue
        out.append(
            {
                "abr_jahr": month[:4],
                "abr_mon": str(int(month[5:7])),
                "anm_jahr": str(filing[0]),
                "anm_ztr": str(filing[1]),
                "abr_zahl": str(count),
                "aend_zahl": str(change_count),
                "zahl_datum": pay_date,
                "la_nr": k,
                "la_bez": WAGE_TYPES[k].name,
                "betrag": f"{amount:.2f}",
                "bemerkung": note,
            }
        )
    return out, count


def filed_sums(rows: list[dict], filing: tuple[int, int]) -> dict[str, Decimal]:
    """Sum of tax wage types booked into one Lohnsteuer-Anmeldung period."""
    sums = {k: Decimal("0.00") for k in TAXES}
    for r in rows:
        if (int(r["anm_jahr"]), int(r["anm_ztr"])) == filing and r["la_nr"] in TAXES:
            sums[r["la_nr"]] += Decimal(r["betrag"])
    return sums


def is_amended(rows: list[dict], filing: tuple[int, int]) -> bool:
    """True if a period's own months were booked again (berichtigte Anmeldung)."""
    return any(
        (int(r["anm_jahr"]), int(r["anm_ztr"])) == filing
        and int(r["abr_zahl"]) > 1
        and filing_contains(filing, r["abr_jahr"], r["abr_mon"])
        for r in rows
    )


def filing_contains(filing: tuple[int, int], year: str, mon: str) -> bool:
    fy, code = filing
    if int(year) != fy:
        return False
    m = int(mon)
    if code <= 12:
        return m == code
    if code == 19:
        return True
    return (m - 1) // 3 + 1 == code - 40


def total(rows: list[dict], *wage_types: str) -> Decimal:
    """Sum of the given wage types over journal rows."""
    return sum(
        (Decimal(r["betrag"]) for r in rows if r["la_nr"] in wage_types),
        Decimal("0.00"),
    )
