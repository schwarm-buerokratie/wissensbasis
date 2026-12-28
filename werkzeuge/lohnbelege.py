# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Book a payroll month and create its documents.

Usage:
  uv run werkzeuge/lohnbelege.py abrechnung.yaml ZIELORDNER [Optionen]
  uv run werkzeuge/lohnbelege.py --pruefen ZIELORDNER

Options:
  --korrektur            book a month again; the difference is appended
  --anmeldung JJJJ-MM    Lohnsteuer-Anmeldung that takes the correction
                         (default: the next payment, the month after the
                         latest booked month, R 41c.1 Abs. 4 LStR)
  --berichtigen          put the correction into the corrected month's own
                         Anmeldung (berichtigte Anmeldung); only for an
                         error in transferring the values to ELSTER
  --zahltag JJJJ-MM-TT   payment date of the correction (default: zahltag)
  --aenderungen-bestaetigt
                         book a month that differs from the previous one
                         (new state, ELStAM retrieval, sonstiger Bezug, new
                         year); only after the changes were checked with the
                         person (entscheidungen/0010)
  --trotz-warnung        book although the input file has unknown fields;
                         slips, fill-in aid and journal get a note saying so

Writes into ZIELORDNER:
  stammdaten-JJJJ.csv           master data, one row per change (append only)
  lohnjournal-JJJJ.csv          wage account bookings (append only, § 41 EStG,
                                § 4 LStDV); corrections as differences
  lohnkonto-JJJJ.md             readable wage account, rebuilt from the two
  <zeitraum>_ausfuellhilfe.md   values for the Lohnsteuer-Anmeldung in Mein ELSTER
  JJJJ-MM_verdienstabrechnung.md pay slip in text form
  JJJJ-MM_korrektur-N.md        slip for a correction

Without a payment date (zahltag) or with master data missing, only drafts are
written and nothing is booked. Unknown fields in the input file stop the run
until they are fixed or confirmed with --trotz-warnung. Amounts come from
werkzeuge/lohnsteuer.py.
Keep the input file and the output folder outside the repository.
"""

from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path


sys.path.insert(0, str(Path(__file__).parent))
import lohnkonto as lk  # noqa: E402
from herkunft import provenance  # noqa: E402
from lohnangaben import next_month, protocol, resolve, rule_answers, summary  # noqa: E402
from lohnsteuer import InputError, Result, compute, warning_block  # noqa: E402
from pruefen import module_cached  # noqa: E402

D0 = Decimal("0.00")
MODULE_DIR = Path(__file__).resolve().parent.parent / "module" / "lohnsteuer-anmeldung"
RHYTHM_RULE = {
    "monat": "anmeldung_monatlich",
    "quartal": "anmeldung_vierteljaehrlich",
    "jahr": "anmeldung_jaehrlich",
}


# Switches of the module checked against the answers in fall (entscheidungen/0010).
SWITCHES = ("beherrschend", "modul_passt")


def switch_warnings(data: dict) -> list[str]:
    """Check the switches when stammdaten carry the answers under fall.

    A switch that does not apply stops the run, an open one gives a warning.
    Without fall (old input format) nothing is checked, as before.
    """
    if not data.get("fall"):
        return []
    module = module_cached(MODULE_DIR)
    answers = rule_answers(data)
    out = []
    for rid in SWITCHES:
        state = module.state(rid, answers)
        if state is False:
            raise InputError(
                f"Regel {rid} trifft laut stammdaten.yaml (fall) nicht zu. "
                "Das Modul rechnet diesen Fall nicht, bitte ein Steuerbüro fragen."
            )
        if state is None:
            missing = module.missing_fields(module.rules[rid]["wenn"], answers, (rid,))
            out.append(
                f"Regel {rid} nicht prüfbar, unter fall fehlt: {', '.join(missing)}"
            )
    return out


def provenance_note(data: dict, results: list[Result]) -> str:
    """Provenance section for every document (entscheidungen/0006, section 6)."""
    rules = ["beherrschend", "modul_passt", RHYTHM_RULE.get(data.get("anmeldezeitraum", "monat"), "")]
    if data.get("steuerpflichtiger_kv_zuschuss_monat"):
        rules.append("zuschuss_steuerpflichtig")
    if data.get("krankenversicherung") == "privat":
        rules.append("pkv_aus_elstam")
    if any(r.month >= "2027" for r in results):
        rules.append("korrektur_2027")
    if any(r.bonus for r in results):
        rules += ["tantieme_zufluss", "tantieme_sonstiger_bezug"]
    return "\n" + "\n".join(provenance(MODULE_DIR, rules, ["pap-2026"])) + "\n"


def fmt(value: Decimal) -> str:
    """German number format with two decimals."""
    s = f"{value:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pap_label(r: Result) -> str:
    return "PAP 2026, vorläufig" if r.notes else "PAP 2026"


def address(block: dict) -> str:
    if block.get("strasse"):
        return (
            f"{block['strasse']}, {block.get('plz', '')} {block.get('ort', '')}".strip()
        )
    return block.get("anschrift", "")


def person(block: dict) -> str:
    if block.get("nachname"):
        return f"{block.get('vorname', '')} {block['nachname']}".strip()
    return block.get("name", "")


def warned_note(warnings: list[str]) -> list[str]:
    """Note on documents booked with --trotz-warnung."""
    if not warnings:
        return []
    return [
        "> **Mit Warnungen erstellt** (`--trotz-warnung`). Diese Felder der Eingabedatei hat der Rechner nicht gelesen:",
        *[f"> - {w}" for w in warnings],
        "",
    ]


DRAFT_NOTE = (
    "> **Entwurf.** Nichts ist im Lohnkonto gebucht, weil {why}. "
    "Nach dem Ergänzen in der Eingabedatei neu aufrufen."
)


def fill_aid(
    data: dict,
    label: str,
    sums: dict,
    amended: bool,
    notes: list[str],
    draft: str,
    warnings: list[str] = (),
) -> str:
    employer = data.get("arbeitgeber", {})
    tax, soli = sums["9000"], sums["9010"]
    ev, rk = sums["9020"], sums["9021"]
    total = tax + soli + ev + rk
    lines = [f"# Ausfüllhilfe Lohnsteuer-Anmeldung {label}", ""]
    if draft:
        lines += [DRAFT_NOTE.format(why=draft), ""]
    lines += warned_note(list(warnings))
    lines += [
        "Vorbereitet aus dem Lohnjournal, nicht übermittelt. Übertragen und absenden macht die Person selbst in Mein ELSTER:",
        "Formulare & Leistungen → Alle Formulare, dort nach „Lohnsteuer-Anmeldung“ suchen und das Jahr des Anmeldezeitraums wählen.",
        "",
        "| Feld im Formular | Kennzahl | Wert |",
        "|---|---|---|",
        f"| Steuernummer | | {employer.get('steuernummer', '(eintragen)')} |",
        f"| Finanzamt | | {employer.get('finanzamt', '(wird aus der Steuernummer ermittelt)')} |",
        f"| Anmeldungszeitraum | | {label} |",
        f"| Berichtigte Anmeldung | 10 | {'ja (1 eintragen)' if amended else 'nein (leer lassen)'} |",
        "| Zahl der Arbeitnehmer | 86 | 1 |",
        f"| Summe der einzubehaltenden Lohnsteuer | 42 | {fmt(tax)} |",
        "| Summe der pauschalen Lohnsteuer | 41 | leer |",
        f"| Verbleiben | 48 | {fmt(tax)} (rechnet ELSTER) |",
        f"| Solidaritätszuschlag | 49 | {fmt(soli) if soli else 'leer'} |",
        f"| Evangelische Kirchensteuer | 61 | {fmt(ev) if ev else 'leer'} |",
        f"| Römisch-katholische Kirchensteuer | 62 | {fmt(rk) if rk else 'leer'} |",
        f"| Gesamtbetrag | 83 | {fmt(total)} (rechnet ELSTER) |",
        "",
    ]
    if amended:
        lines += [
            "Berichtigte Anmeldung: Die Werte oben sind die **vollständigen neuen Summen** des Zeitraums, nicht nur die Differenz. "
            "Nachzahlen oder erstattet bekommen wird die Differenz zur ersten Anmeldung.",
            "",
        ]
    lines += [
        f"**Fällig:** Abgabe und Zahlung bis zum 10. des Monats nach dem Anmeldezeitraum. Zu zahlen: **{fmt(total)} €**.",
        "",
        "Vor dem Absenden prüfen:",
        "",
        "- Stimmen Steuerklasse und PKV-Beitrag mit dem aktuellen ELStAM-Abruf überein? Sonst die Eingabedatei anpassen und neu rechnen.",
        "- Zeigt ELSTER bei Kennzahl 83 denselben Betrag wie hier?",
        "- Nach dem Absenden das Übertragungsprotokoll speichern und zum Lohnkonto legen.",
    ]
    for n in dict.fromkeys(notes):
        lines += ["", f"Hinweis: {n}"]
    lines += [
        "",
        "Die Bezeichnungen der Felder stammen vom Papiervordruck. In der Online-Maske können sie leicht anders heißen, die Kennzahlen sind dieselben.",
    ]
    return "\n".join(lines) + "\n"


def pay_slip(data: dict, r: Result, amounts: dict, draft: str, warnings=()) -> str:
    employer = data.get("arbeitgeber", {})
    employee = data.get("arbeitnehmer", {})
    sb = data.get("sachbezug", {}) or {}
    rows = [("Gehalt", amounts["1000"])]
    if amounts["1010"]:
        rows.append(("Zuschuss Krankenversicherung, steuerpflichtig", amounts["1010"]))
    if amounts["1200"]:
        rows.append((f"{r.bonus_label}, sonstiger Bezug", amounts["1200"]))
    if amounts["1100"]:
        what = sb.get("bezeichnung", "Sachbezug")
        rows.append((f"{what}, steuerfrei (§ 8 Abs. 2 Satz 11 EStG)", amounts["1100"]))
    taxable = amounts["1000"] + amounts["1010"] + amounts["1200"]
    lines = [f"# Verdienstabrechnung {r.month}", ""]
    if draft:
        lines += [DRAFT_NOTE.format(why=draft), ""]
    lines += warned_note(list(warnings))
    lines += [
        f"**Arbeitgeber:** {employer.get('name', '')}, {address(employer)}  ",
        f"**Beschäftigte Person:** {person(employee)}, {address(employee)}  ",
        f"**Steuer-ID:** {employee.get('steuer_id', '')} · **Steuerklasse:** {data['steuerklasse']} · "
        f"**Kinderfreibeträge:** {data.get('kinderfreibetraege', 0)} · **Kirche:** {data.get('kirchensteuer', 'keine')}  ",
        f"**Zahltag:** {data.get('zahltag', 'offen')}  ",
        "**Sozialversicherung:** keine (beherrschender Gesellschafter-Geschäftsführer)",
        "",
        "| Bezüge | Euro |",
        "|---|---:|",
        *[f"| {a} | {fmt(b)} |" for a, b in rows],
        f"| **Gesamtbrutto** | **{fmt(taxable + amounts['1100'])}** |",
        f"| davon steuerpflichtig | {fmt(taxable)} |",
        "",
        "| Abzüge | Euro |",
        "|---|---:|",
        f"| Lohnsteuer | {fmt(amounts['9000'])} |",
        f"| Solidaritätszuschlag | {fmt(amounts['9010'])} |",
        f"| Kirchensteuer | {fmt(amounts['9020'] + amounts['9021'])} |",
    ]
    if amounts["9100"]:
        lines.append(f"| Sachbezug, nicht ausgezahlt | {fmt(amounts['9100'])} |")
    if r.bonus:
        lines += [
            "",
            f"Davon auf den sonstigen Bezug ({r.bonus_label}): Lohnsteuer {fmt(r.bonus_wage_tax)} €, "
            f"Solidaritätszuschlag {fmt(r.bonus_solidarity)} €, Kirchensteuer {fmt(r.bonus_church_tax)} €. "
            "Gerechnet nach § 39b Abs. 3 EStG mit dem voraussichtlichen Jahresarbeitslohn.",
        ]
    lines += [
        "",
        f"**Auszahlung:** {fmt(amounts['9900'])} €",
        "",
        f"Berechnet nach dem amtlichen Programmablaufplan ({pap_label(r)}) mit werkzeuge/lohnsteuer.py.",
    ]
    return "\n".join(lines) + "\n"


def correction_slip(
    data: dict,
    month: str,
    count: int,
    rows: list[dict],
    filing_label: str,
    warnings=(),
) -> str:
    employee = data.get("arbeitnehmer", {})
    lines = [
        f"# Korrekturabrechnung {month} (Abrechnung Nr. {count})",
        "",
        *warned_note(list(warnings)),
        f"**Beschäftigte Person:** {person(employee)}  ",
        f"**Gebucht in der Lohnsteuer-Anmeldung:** {filing_label}  ",
        f"**Zahltag der Korrektur:** {rows[0]['zahl_datum']}",
        "",
        "Nur die Änderung gegenüber der bisherigen Abrechnung (positiv: mehr, negativ: weniger).",
        "",
        "| Lohnart | Differenz in Euro |",
        "|---|---:|",
        *[f"| {r['la_bez']} | {fmt(Decimal(r['betrag']))} |" for r in rows],
        "",
    ]
    payout = sum((Decimal(r["betrag"]) for r in rows if r["la_nr"] == "9900"), D0)
    if payout:
        what = (
            "nachzuzahlen"
            if payout > 0
            else "zu viel ausgezahlt, wird verrechnet oder zurückgezahlt"
        )
        lines.append(f"**Auszahlung:** {fmt(payout)} € ({what})")
    return "\n".join(lines) + "\n"


def wage_account_view(
    year: str, master_rows: list[dict], journal: list[dict], problems: list[str]
) -> str:
    m = master_rows[-1]
    de = lambda iso: ".".join(reversed(iso.split("-"))) if iso else "–"  # noqa: E731
    lines = [
        f"# Lohnkonto {year}",
        "",
        "Lesefassung, erzeugt aus `stammdaten-"
        + year
        + ".csv` und `lohnjournal-"
        + year
        + ".csv`. "
        "Maßgeblich sind die beiden CSV-Dateien; diese Datei wird bei jedem Lauf neu geschrieben.",
        "",
        "Prüfsummenkette: "
        + ("intakt" if not problems else "**beschädigt**: " + "; ".join(problems)),
        "",
        "## Stammdaten (§ 4 Abs. 1 LStDV)",
        "",
        "| | |",
        "|---|---|",
        f"| Arbeitgeber | {m['ag_name']}, {m['ag_strasse']}, {m['ag_plz']} {m['ag_ort']} |",
        f"| Steuernummer, Betriebsstättenfinanzamt | {m['ag_steuernummer']}, {m['ag_finanzamt'] or '–'} |",
        f"| Beschäftigte Person | {m['an_vorname']} {m['an_nachname']}, Personalnummer {m['an_personalnummer']} |",
        f"| Geburtstag | {de(m['an_geburtsdatum'])} |",
        f"| Wohnung | {m['an_strasse']}, {m['an_plz']} {m['an_ort']} |",
        f"| Identifikationsnummer | {m['an_steuer_id']} |",
        f"| Beschäftigt seit | {de(m['an_eintritt'])} |",
        f"| Steuerklasse, Kinderfreibeträge, Kirche | {m['steuerklasse']}, {m['kinderfreibetraege']}, {m['konfession']} |",
        f"| Freibetrag, Hinzurechnung je Monat | {m['freibetrag_monat']}, {m['hinzurechnung_monat']} |",
        f"| PKV-Basisbeitrag je Monat | {m['pkv_basisbeitrag_monat']} |",
        f"| Letzter ELStAM-Abruf | {de(m['elstam_abruf'])} |",
        "",
    ]
    if len(master_rows) > 1:
        lines += ["Änderungen der Stammdaten:", ""]
        for prev, cur in zip(master_rows, master_rows[1:]):
            changed = [f for f in lk.MASTER_FIELDS if prev[f] != cur[f]]
            lines.append(
                f"- Nr. {cur['aend_zahl']} ab {cur['ab_monat']}, erfasst {cur['erfasst']}: {', '.join(changed)}"
            )
        lines.append("")
    if m["sachbezug_bezeichnung"]:
        lines += [
            "## Sachbezug (§ 4 Abs. 2 Nr. 3 LStDV)",
            "",
            f"{m['sachbezug_bezeichnung']}, Abgabeort {m['sachbezug_abgabeort'] or '–'}, "
            f"Entgelt der beschäftigten Person {m['sachbezug_entgelt']} €. Abgabezeitraum: der jeweilige Monat, Wert siehe Spalte Sachbezug.",
            "",
        ]
    groups: dict[tuple, dict] = {}
    for r in journal:
        key = (int(r["abr_mon"]), int(r["abr_zahl"]))
        g = groups.setdefault(key, {"rows": [], "r": r})
        g["rows"].append(r)
    lines += [
        "## Buchungen",
        "",
        "| Monat | Abr. | Anmeldung | Zahltag | Steuerbrutto | Sachbezug stfr. | Lohnsteuer | Soli | Kirchensteuer | Auszahlung | erfasst |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    total = {k: D0 for k in ("st", "sb", "lst", "soli", "kist", "aus")}
    for (mon, count), g in sorted(groups.items()):
        vals = {
            "st": sum(
                (
                    Decimal(x["betrag"])
                    for x in g["rows"]
                    if lk.WAGE_TYPES[x["la_nr"]].taxable
                ),
                D0,
            ),
            "sb": lk.total(g["rows"], "1100"),
            "lst": lk.total(g["rows"], "9000"),
            "soli": lk.total(g["rows"], "9010"),
            "kist": lk.total(g["rows"], "9020", "9021"),
            "aus": lk.total(g["rows"], "9900"),
        }
        for k in total:
            total[k] += vals[k]
        r = g["r"]
        lines.append(
            f"| {year}-{mon:02d} | {count} | {lk.period_label(int(r['anm_jahr']), int(r['anm_ztr']))} | {r['zahl_datum']} | "
            + " | ".join(
                fmt(vals[k]) for k in ("st", "sb", "lst", "soli", "kist", "aus")
            )
            + f" | {r['erfasst'][:10]} |"
        )
    lines += [
        "| **Summe** | | | | "
        + " | ".join(
            f"**{fmt(total[k])}**" for k in ("st", "sb", "lst", "soli", "kist", "aus")
        )
        + " | |",
        "",
        "Die Summen sind die Werte für die Lohnsteuerbescheinigung: Nr. 3 Steuerbrutto, Nr. 4 Lohnsteuer, "
        "Nr. 5 Solidaritätszuschlag, Nr. 6 Kirchensteuer. Korrekturen (Abr. 2 und höher) stehen als Differenz in eigener Zeile.",
    ]
    bonus_rows = [x for x in journal if x["la_nr"] == "1200"]
    if bonus_rows:
        lines += [
            "",
            "Sonstige Bezüge (im Steuerbrutto enthalten, Lohnart 1200): "
            + "; ".join(
                f"{year}-{int(x['abr_mon']):02d} {fmt(Decimal(x['betrag']))} €"
                for x in bonus_rows
            )
            + ".",
        ]
    return "\n".join(lines) + "\n"


def verify_folder(folder: Path) -> int:
    files = sorted(folder.glob("stammdaten-*.csv")) + sorted(
        folder.glob("lohnjournal-*.csv")
    )
    if not files:
        print(f"Keine Stammdaten oder Lohnjournale in {folder}")
        return 1
    bad = 0
    for f in files:
        cols = (
            lk.MASTER_COLUMNS if f.name.startswith("stammdaten") else lk.JOURNAL_COLUMNS
        )
        problems = lk.verify(f, cols)
        print(
            f"{f.name}: {'intakt' if not problems else 'BESCHÄDIGT'} ({len(lk.read(f))} Zeilen)"
        )
        for p in problems:
            print("  " + p)
        bad += bool(problems)
    return 1 if bad else 0


def next_payment(target: Path, month: str) -> str:
    """Month after the latest booked month: the next payment takes a correction."""
    latest = month
    for y in (int(month[:4]), int(month[:4]) + 1):
        for row in lk.read(lk.year_file(target, "lohnjournal", str(y))):
            latest = max(latest, f"{row['abr_jahr']}-{int(row['abr_mon']):02d}")
    return next_month(latest)


def parse_args(argv: list[str]) -> dict:
    opts = {
        "korrektur": False,
        "trotz_warnung": False,
        "aenderungen_bestaetigt": False,
        "anmeldung": None,
        "berichtigen": False,
        "zahltag": None,
        "pos": [],
    }
    it = iter(argv)
    for a in it:
        if a == "--korrektur":
            opts["korrektur"] = True
        elif a == "--trotz-warnung":
            opts["trotz_warnung"] = True
        elif a == "--berichtigen":
            opts["berichtigen"] = True
        elif a == "--aenderungen-bestaetigt":
            opts["aenderungen_bestaetigt"] = True
        elif a in ("--anmeldung", "--zahltag"):
            opts[a[2:]] = next(it, None)
        elif a == "--pruefen":
            opts["pruefen"] = next(it, None)
        else:
            opts["pos"].append(a)
    return opts


def main(argv: list[str]) -> int:
    opts = parse_args(argv)
    if opts.get("pruefen"):
        return verify_folder(Path(opts["pruefen"]))
    if len(opts["pos"]) != 2:
        print(__doc__)
        return 2
    source, target = Path(opts["pos"][0]), Path(opts["pos"][1])
    try:
        resolved = resolve(source, target)
        data = resolved.data
        results = compute(data)
        for r in results:
            r.notes.extend(resolved.notes)
            r.warnings.extend(switch_warnings(data))
        rec = lk.master_record(data)
        zahltag = opts["zahltag"] or data.get("zahltag")
        pay_date = (
            lk.iso_date(zahltag, "zahltag")
            if str(zahltag or "offen") != "offen"
            else ""
        )
        rhythm = data.get("anmeldezeitraum", "monat")
    except (InputError, lk.LedgerError) as exc:
        print(f"Fehler: {exc}")
        return 1
    warnings = list(dict.fromkeys(w for r in results for w in r.warnings))
    if warnings and not opts["trotz_warnung"]:
        print("\n".join(warning_block(warnings)))
        print(
            "Nichts angelegt. Bitte die Felder in der Eingabedatei korrigieren oder, "
            "wenn sie für die Lohnsteuer keine Rolle spielen, mit --trotz-warnung bestätigen."
        )
        return 1
    origin = provenance_note(data, results)
    missing = lk.missing_master(rec, data)
    why = []
    if not pay_date:
        why.append("der Zahltag fehlt")
    if missing:
        why.append("Stammdaten fehlen: " + ", ".join(missing))
    draft = " und ".join(why)
    if not resolved.flat:
        print(summary(resolved))
        months = [r.month for r in results]
        unbooked = [
            m for m in months
            if not lk.last_count(lk.read(target / f"lohnjournal-{m[:4]}.csv"), m)
        ]
        if resolved.changes and not draft and unbooked and not opts["aenderungen_bestaetigt"]:
            print(
                "Nichts gebucht. Dieser Monat unterscheidet sich vom Vormonat. "
                "Jeden Punkt mit der Person klären, dann mit --aenderungen-bestaetigt buchen."
            )
            return 1

    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    filings: dict[tuple[int, int], list[str]] = {}
    years = sorted({r.month[:4] for r in results})
    journals = {y: lk.read(target / f"lohnjournal-{y}.csv") for y in years}
    try:
        for y in years:
            old = target / f"lohnkonto-{y}.csv"
            if old.exists():
                print(
                    f"Hinweis: {old.name} hat das alte Format und wird nicht mehr fortgeschrieben. Maßgeblich ist lohnjournal-{y}.csv."
                )
            mpath = target / f"stammdaten-{y}.csv"
            current = lk.current_master(mpath)
            first_month = min(r.month for r in results if r.month[:4] == y)
            if current and all(current[f] == rec[f] for f in lk.MASTER_FIELDS):
                change = int(current["aend_zahl"])
            else:
                change = int(current["aend_zahl"]) + 1 if current else 1
                if not draft:
                    lk.append(
                        mpath,
                        lk.MASTER_COLUMNS,
                        [
                            {
                                **rec,
                                "aend_zahl": str(change),
                                # a change found now applies from this booking; the
                                # first row of a year starts with the state in force
                                "ab_monat": first_month
                                if current
                                else min(
                                    max(resolved.master_since or first_month, f"{y}-01"),
                                    first_month,
                                ),
                            }
                        ],
                    )
                    written.append(mpath)
            for r in (r for r in results if r.month[:4] == y):
                amounts = lk.amounts_for_month(
                    data,
                    r.total_wage_tax,
                    r.total_solidarity,
                    r.total_church_tax,
                    r.bonus,
                )
                again = opts["korrektur"] and lk.last_count(journals[y], r.month) > 0
                if opts["anmeldung"]:
                    filing = lk.filing_period(opts["anmeldung"], rhythm)
                elif again and not opts["berichtigen"]:
                    filing = lk.filing_period(next_payment(target, r.month), rhythm)
                else:
                    filing = lk.filing_period(r.month, rhythm)
                if again and filing[0] > int(y) and not opts["trotz_warnung"]:
                    raise lk.LedgerError(
                        f"Korrektur für {r.month} nach Ende des Jahres: Nach § 41c Abs. 3 EStG "
                        "ist nachträglich nach dem Jahresarbeitslohn einzubehalten, erstattet wird "
                        "nur im Lohnsteuer-Jahresausgleich. Das Werkzeug rechnet monatsweise "
                        "(Lücke korrektur-nach-jahresende). Ist die Lohnsteuerbescheinigung schon "
                        "übermittelt, ist gar keine Korrektur mehr zulässig "
                        "(Lücke korrektur-nach-bescheinigung). Nur nach Prüfung mit --trotz-warnung."
                    )
                rows, count = lk.plan_booking(
                    journals[y],
                    r.month,
                    amounts,
                    pay_date or "offen",
                    filing,
                    change,
                    opts["korrektur"],
                    note=pap_label(r)
                    + (f"; sonstiger Bezug: {r.bonus_label}" if r.bonus else "")
                    + ("; mit Warnungen erstellt" if warnings else ""),
                )
                if not rows:
                    print(f"{r.month}: schon so gebucht, unverändert")
                    continue
                if not draft:
                    lk.append(target / f"lohnjournal-{y}.csv", lk.JOURNAL_COLUMNS, rows)
                    journals[y] = lk.read(target / f"lohnjournal-{y}.csv")
                else:
                    journals[y] = journals[y] + [
                        {**x, "erfasst": "", "nr": ""} for x in rows
                    ]
                filings.setdefault(filing, []).extend(r.notes)
                inputs = target / (
                    f"{r.month}_angaben.yaml" if count == 1 else f"{r.month}_korrektur-{count}_angaben.yaml"
                )
                if not draft or count == 1:
                    inputs.write_text(protocol(resolved, r.month))
                    written.append(inputs)
                if count == 1:
                    slip = target / f"{r.month}_verdienstabrechnung.md"
                    slip.write_text(pay_slip(data, r, amounts, draft, warnings) + origin)
                else:
                    if draft:
                        raise lk.LedgerError(
                            "Eine Korrektur braucht Zahltag und vollständige Stammdaten."
                        )
                    slip = target / f"{r.month}_korrektur-{count}.md"
                    slip.write_text(
                        correction_slip(
                            data,
                            r.month,
                            count,
                            rows,
                            lk.period_label(*filing),
                            warnings,
                        )
                        + origin
                    )
                written.append(slip)
    except lk.LedgerError as exc:
        print(f"Fehler: {exc}")
        return 1

    for filing, notes in filings.items():
        # A filing takes rows from the journal of its year and of the year
        # before (correction of December booked in January, DLS Bsp. 2).
        all_rows = [
            row
            for y in sorted({str(filing[0] - 1), str(filing[0]), *years})
            for row in (
                journals[y] if y in journals
                else lk.read(lk.year_file(target, "lohnjournal", y))
            )
        ]
        label = lk.period_label(*filing)
        name = label.replace(", ", "-").replace(". Quartal", "Q").replace(" (Jahr)", "")
        folder = lk.year_folder(target, filing[0])
        folder.mkdir(parents=True, exist_ok=True)
        aid = folder / f"{name}_ausfuellhilfe.md"
        aid.write_text(
            fill_aid(
                data,
                label,
                lk.filed_sums(all_rows, filing),
                lk.is_amended(all_rows, filing),
                notes,
                draft,
                warnings,
            )
            + origin
        )
        written.append(aid)
    if not draft:
        for y in years:
            mpath, jpath = (
                target / f"stammdaten-{y}.csv",
                target / f"lohnjournal-{y}.csv",
            )
            if jpath.exists():
                problems = lk.verify(mpath, lk.MASTER_COLUMNS) + lk.verify(
                    jpath, lk.JOURNAL_COLUMNS
                )
                view = target / f"lohnkonto-{y}.md"
                view.write_text(
                    wage_account_view(y, lk.read(mpath), lk.read(jpath), problems)
                    + origin
                )
                written.append(view)
    else:
        print(f"Entwurf: nichts gebucht, weil {draft}.")
    if warnings:
        print("Mit Warnungen erstellt (--trotz-warnung), der Vermerk steht in den Belegen.")
    for p in dict.fromkeys(written):
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
