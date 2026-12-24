# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Create the monthly payroll documents from a payroll input file.

Usage:
  uv run werkzeuge/lohnbelege.py abrechnung.yaml ZIELORDNER

Writes for every month in the input file:
  JJJJ-MM_ausfuellhilfe.md       values for the Lohnsteuer-Anmeldung in Mein ELSTER
  JJJJ-MM_verdienstabrechnung.md pay slip in text form (§ 108 GewO)
and updates lohnkonto-JJJJ.csv (wage account, § 41 EStG, § 4 LStDV).

Amounts come from werkzeuge/lohnsteuer.py, nothing is computed here except
sums. Everything stays local. Keep the input file and the output folder outside
the repository, they contain personal data.
"""

from __future__ import annotations

import csv
import sys
from decimal import Decimal
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from lohnsteuer import InputError, Result, compute  # noqa: E402

LOHNKONTO_FIELDS = [
    "monat",
    "zahltag",
    "steuerklasse",
    "kinderfreibetraege",
    "kirchensteuermerkmal",
    "pkv_basisbeitrag_monat",
    "steuerpflichtiger_arbeitslohn",
    "steuerfreie_sachbezuege",
    "lohnsteuer",
    "solidaritaetszuschlag",
    "kirchensteuer",
    "auszahlung",
    "pap",
]


def fmt(value: Decimal) -> str:
    """German number format with two decimals."""
    s = f"{value:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def taxable_wage(data: dict) -> Decimal:
    return Decimal(str(data["bruttolohn_monat"])) + Decimal(
        str(data.get("steuerpflichtiger_kv_zuschuss_monat", 0))
    )


def payout(data: dict, r: Result) -> Decimal:
    return taxable_wage(data) - r.wage_tax - r.solidarity - r.church_tax


def pap_label(r: Result) -> str:
    return "PAP 2026, vorläufig" if r.notes else "PAP 2026"


def fill_aid(data: dict, results: list[Result]) -> str:
    employer = data.get("arbeitgeber", {})
    tax = sum((r.wage_tax for r in results), Decimal("0.00"))
    soli = sum((r.solidarity for r in results), Decimal("0.00"))
    church = sum((r.church_tax for r in results), Decimal("0.00"))
    kirche = data.get("kirchensteuer", "keine")
    period = (
        results[0].month
        if len(results) == 1
        else f"{results[0].month} bis {results[-1].month}"
    )
    lines = [
        f"# Ausfüllhilfe Lohnsteuer-Anmeldung {period}",
        "",
        "Vorbereitet aus dem Rechner, nicht übermittelt. Übertragen und absenden macht die Person selbst in Mein ELSTER:",
        "Formulare & Leistungen → Alle Formulare, dort nach „Lohnsteuer-Anmeldung“ suchen und das Jahr des Anmeldezeitraums wählen.",
        "",
        "| Feld im Formular | Kennzahl | Wert |",
        "|---|---|---|",
        f"| Steuernummer | | {employer.get('steuernummer', '(eintragen)')} |",
        f"| Finanzamt | | {employer.get('finanzamt', '(wird aus der Steuernummer ermittelt)')} |",
        f"| Anmeldungszeitraum | | {period} |",
        "| Berichtigte Anmeldung | 10 | nein (leer lassen) |",
        "| Zahl der Arbeitnehmer | 86 | 1 |",
        f"| Summe der einzubehaltenden Lohnsteuer | 42 | {fmt(tax)} |",
        "| Summe der pauschalen Lohnsteuer | 41 | leer |",
        f"| Verbleiben | 48 | {fmt(tax)} (rechnet ELSTER) |",
        f"| Solidaritätszuschlag | 49 | {fmt(soli) if soli else 'leer'} |",
        f"| Evangelische Kirchensteuer | 61 | {fmt(church) if kirche == 'ev' else 'leer'} |",
        f"| Römisch-katholische Kirchensteuer | 62 | {fmt(church) if kirche == 'rk' else 'leer'} |",
        f"| Gesamtbetrag | 83 | {fmt(tax + soli + church)} (rechnet ELSTER) |",
        "",
        f"**Fällig:** Abgabe und Zahlung bis zum 10. des Monats nach dem Anmeldezeitraum. Zu zahlen: **{fmt(tax + soli + church)} €**.",
        "",
        "Vor dem Absenden prüfen:",
        "",
        "- Stimmen Steuerklasse und PKV-Beitrag mit dem aktuellen ELStAM-Abruf überein? Sonst die Eingabedatei anpassen und neu rechnen.",
        "- Zeigt ELSTER bei Kennzahl 83 denselben Betrag wie hier?",
        "- Nach dem Absenden das Übertragungsprotokoll speichern und zum Lohnkonto legen.",
    ]
    notes = dict.fromkeys(n for r in results for n in r.notes)
    for n in notes:
        lines += ["", f"Hinweis: {n}"]
    lines += [
        "",
        "Die Bezeichnungen der Felder stammen vom Papiervordruck. In der Online-Maske können sie leicht anders heißen, die Kennzahlen sind dieselben.",
    ]
    return "\n".join(lines) + "\n"


def pay_slip(data: dict, r: Result) -> str:
    employer = data.get("arbeitgeber", {})
    employee = data.get("arbeitnehmer", {})
    sachbezug = Decimal(str(data.get("steuerfreier_sachbezug_monat", 0)))
    taxable = taxable_wage(data)
    zuschuss = Decimal(str(data.get("steuerpflichtiger_kv_zuschuss_monat", 0)))
    rows = [
        ("Gehalt", fmt(Decimal(str(data["bruttolohn_monat"])))),
    ]
    if zuschuss:
        rows.append(("Zuschuss Krankenversicherung, steuerpflichtig", fmt(zuschuss)))
    if sachbezug:
        rows.append(("Sachbezug, steuerfrei (§ 8 Abs. 2 Satz 11 EStG)", fmt(sachbezug)))
    lines = [
        f"# Verdienstabrechnung {r.month}",
        "",
        f"**Arbeitgeber:** {employer.get('name', '')}, {employer.get('anschrift', '')}  ",
        f"**Beschäftigte Person:** {employee.get('name', '')}, {employee.get('anschrift', '')}  ",
        f"**Steuer-ID:** {employee.get('steuer_id', '')} · **Steuerklasse:** {data['steuerklasse']} · "
        f"**Kinderfreibeträge:** {data.get('kinderfreibetraege', 0)} · **Kirche:** {data.get('kirchensteuer', 'keine')}  ",
        "**Sozialversicherung:** keine (beherrschender Gesellschafter-Geschäftsführer)",
        "",
        "| Bezüge | Euro |",
        "|---|---:|",
        *[f"| {a} | {b} |" for a, b in rows],
        f"| **Gesamtbrutto** | **{fmt(taxable + sachbezug)}** |",
        f"| davon steuerpflichtig | {fmt(taxable)} |",
        "",
        "| Abzüge | Euro |",
        "|---|---:|",
        f"| Lohnsteuer | {fmt(r.wage_tax)} |",
        f"| Solidaritätszuschlag | {fmt(r.solidarity)} |",
        f"| Kirchensteuer | {fmt(r.church_tax)} |",
        "",
        f"**Auszahlung:** {fmt(payout(data, r))} €"
        + (
            f" (der Sachbezug von {fmt(sachbezug)} € wird nicht ausgezahlt)"
            if sachbezug
            else ""
        ),
        "",
        f"Berechnet nach dem amtlichen Programmablaufplan ({pap_label(r)}) mit werkzeuge/lohnsteuer.py.",
    ]
    return "\n".join(lines) + "\n"


def update_wage_account(path: Path, data: dict, results: list[Result]) -> None:
    rows: dict[str, dict] = {}
    if path.exists():
        with path.open(newline="") as f:
            rows = {row["monat"]: row for row in csv.DictReader(f)}
    for r in results:
        rows[r.month] = {
            "monat": r.month,
            "zahltag": str(
                data.get("zahltag", {}).get(r.month, "")
                if isinstance(data.get("zahltag"), dict)
                else data.get("zahltag", "")
            ),
            "steuerklasse": data["steuerklasse"],
            "kinderfreibetraege": data.get("kinderfreibetraege", 0),
            "kirchensteuermerkmal": data.get("kirchensteuer", "keine"),
            "pkv_basisbeitrag_monat": data.get("pkv_basisbeitrag_monat", ""),
            "steuerpflichtiger_arbeitslohn": f"{taxable_wage(data):.2f}",
            "steuerfreie_sachbezuege": f"{Decimal(str(data.get('steuerfreier_sachbezug_monat', 0))):.2f}",
            "lohnsteuer": f"{r.wage_tax:.2f}",
            "solidaritaetszuschlag": f"{r.solidarity:.2f}",
            "kirchensteuer": f"{r.church_tax:.2f}",
            "auszahlung": f"{payout(data, r):.2f}",
            "pap": pap_label(r),
        }
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LOHNKONTO_FIELDS)
        writer.writeheader()
        for month in sorted(rows):
            writer.writerow(rows[month])


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    source, target = Path(argv[0]), Path(argv[1])
    data = yaml.safe_load(source.read_text())
    data = data.get("abrechnung", data)
    try:
        results = compute(data)
    except InputError as exc:
        print(f"Fehler: {exc}")
        return 1
    target.mkdir(parents=True, exist_ok=True)
    period = (
        results[0].month
        if len(results) == 1
        else f"{results[0].month}_bis_{results[-1].month}"
    )
    written = [target / f"{period}_ausfuellhilfe.md"]
    written[0].write_text(fill_aid(data, results))
    for r in results:
        slip = target / f"{r.month}_verdienstabrechnung.md"
        slip.write_text(pay_slip(data, r))
        written.append(slip)
    by_year: dict[str, list[Result]] = {}
    for r in results:
        by_year.setdefault(r.month[:4], []).append(r)
    for year, items in by_year.items():
        account = target / f"lohnkonto-{year}.csv"
        update_wage_account(account, data, items)
        written.append(account)
    for p in written:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
