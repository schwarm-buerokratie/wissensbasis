# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Vorjahresprobe: recompute last year and compare with the old payroll results.

Usage:
  uv run werkzeuge/vorjahresprobe.py lesen QUELLE PROBE [--vorlage addison-lohn]
  uv run werkzeuge/vorjahresprobe.py vergleichen PROBE [--ansicht DATEI] [--modul PFAD]

lesen        reads old results (PDF with text layer, via pdftotext) from QUELLE,
             a file or folder, with a layout template, without a language model.
             Writes PROBE/alt.yaml with every value and its source file, and
             runs plausibility checks.
vergleichen  reads PROBE/alt.yaml and PROBE/angaben.yaml (input as for
             lohnsteuer.py, with all months of the year under `monate` and
             changes during the year under `aenderungen`), recomputes every
             month, compares, pre-sorts deviations and writes
             PROBE/ergebnis.yaml, PROBE/abdeckung-vorschlag.yaml and an HTML view.
             Months that fall under a known gap of the module (blocks
             schwarm:luecke, default module/lohnsteuer-anmeldung) are reported
             as "nicht abgedeckt" instead of as an open deviation.

PROBE is a folder in the case file, e.g. <akte>/vorjahresprobe/2026.
Both commands print a status without amounts, so an agent can run them
without seeing salary data. The amounts are in the files and the view.
Concept: konzepte/validierung-mit-altfaellen.md
"""

from __future__ import annotations

import datetime as dt
import html
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from lohnangaben import overlay  # noqa: E402
from lohnsteuer import InputError, compute_month  # noqa: E402
from pruefen import Module  # noqa: E402

DEFAULT_MODULE = Path(__file__).resolve().parent.parent / "module" / "lohnsteuer-anmeldung"

D0 = Decimal("0.00")
NUMBER = re.compile(r"-?\d{1,3}(?:\.\d{3})*,\d{2}(?!\d)")
MONTHS_DE = {
    "januar": 1,
    "februar": 2,
    "märz": 3,
    "april": 4,
    "mai": 5,
    "juni": 6,
    "juli": 7,
    "august": 8,
    "september": 9,
    "oktober": 10,
    "november": 11,
    "dezember": 12,
}
KONFESSION = {"--": "keine", "": "keine", "ev": "ev", "rk": "rk"}
# Kennzahlen of the Lohnsteuer-Anmeldung that the module fills.
KENNZAHLEN = {"42", "41", "44", "43", "48", "49", "47", "61", "62", "83"}
ROUNDING = Decimal("0.05")


class LeseFehler(ValueError):
    pass


def num(text: str) -> Decimal:
    return Decimal(text.replace(".", "").replace(",", "."))


def plain(value) -> str | int | float:
    """Decimal to a YAML-friendly string with two decimals."""
    return f"{value:.2f}" if isinstance(value, Decimal) else value


# --------------------------------------------------------------------------
# Reading: template "addison-lohn" (ADDISON Lohn und Gehalt, Wolters Kluwer)
#
# Layout notes from the first real run (pdftotext -layout, December 2026):
# - Values sit in columns under their labels; amounts are right-aligned and
#   may start left of the label, so a token belongs to the column of its
#   last character (values_under).
# - Payslip: tax class, child allowances and church tax stand two lines under
#   their header, on the same line as the employer's address.
# - Payslip: the month's tax amounts and the total of tax deductions stand on
#   different lines below one header ("Summe des Monats").
# - Payslip: the year-to-date block (Verdienstbescheinigung) fills the left
#   half; net deductions such as the tax-free benefit stand right of it from
#   the column "Nr." on and must be cut off.
# - The December payslip has a second page "Jahresausgleich" without values.
# - Lohnjournal: the line "Summen:" is shifted by about six characters against
#   the header, the rows per person are aligned. Sum the person rows and check
#   them against the total line instead of reading the total line by column.
# - Lohnsteuer-Anmeldung: Kennzahl and amount close each line, which makes
#   them easy to find without columns.
# --------------------------------------------------------------------------


def columns(header: str, labels: list[str]) -> list[tuple[str, int]]:
    """Start column of each label in a header line, in order of position."""
    found = []
    for label in labels:
        pos = header.find(label)
        if pos >= 0:
            found.append((label, pos))
    return sorted(found, key=lambda x: x[1])


def values_under(header: str, line: str, labels: list[str]) -> dict[str, str]:
    """Assign the tokens of `line` to the header label whose column they fall in.

    A column reaches from its label to the next label. A token belongs to
    the column that contains its last character, because amounts are
    right-aligned and may start left of their label.
    """
    cols = columns(header, labels)
    out: dict[str, str] = {}
    for m in re.finditer(r"\S+", line):
        end = m.end() - 1
        owner = None
        for i, (label, start) in enumerate(cols):
            stop = cols[i + 1][1] if i + 1 < len(cols) else 10**6
            if start - 2 <= end < stop - 2:
                owner = label
        if owner is not None:
            out[owner] = (out.get(owner, "") + " " + m.group()).strip()
    return out


def next_content(lines: list[str], i: int) -> tuple[int, str]:
    for j in range(i + 1, min(i + 6, len(lines))):
        if lines[j].strip():
            return j, lines[j]
    raise LeseFehler(f"keine Werte unter Zeile {i + 1}")


def find(lines: list[str], pattern: str, start: int = 0) -> int:
    rx = re.compile(pattern)
    for i in range(start, len(lines)):
        if rx.search(lines[i]):
            return i
    raise LeseFehler(f"'{pattern}' nicht gefunden")


def money(cell: str | None) -> Decimal:
    if not cell:
        return D0
    m = NUMBER.search(cell)
    return num(m.group()) if m else D0


def read_payslip(text: str) -> dict:
    """Verdienstabrechnung: one month, plus year totals (Verdienstbescheinigung)."""
    lines = text.splitlines()
    m = re.search(r"Lohn- und Gehaltsabrechnung (\d{2})\.(\d{4})", text)
    if not m:
        raise LeseFehler("Abrechnungsmonat nicht gefunden")
    month = f"{m.group(2)}-{m.group(1)}"

    i = find(lines, r"St\.Kl\s+ZKF\s+Konfess")
    head: dict[str, str] = {}
    for line in lines[i + 1 : i + 5]:
        head = values_under(lines[i], line, ["St.Kl", "ZKF", "Konfess.", "St.Tg"])
        if head.get("St.Kl"):
            break
    stkl = head.get("St.Kl", "")
    if not stkl.isdigit():
        raise LeseFehler(f"Steuerklasse nicht lesbar: '{stkl}'")
    konf = head.get("Konfess.", "")
    if konf not in KONFESSION:
        raise LeseFehler(f"Konfession nicht zugeordnet: '{konf}'")
    zkf = head.get("ZKF", "") or "0"

    i = find(lines, r"Steuer-Brutto\s+Lohnsteuer\s+Kirchensteuer\s+SolZ")
    labels = ["Steuer-Brutto", "Lohnsteuer", "Kirchensteuer", "SolZ", "Steuerrechtl."]
    # The amounts of the month and the total of the tax deductions stand on
    # different lines below the header; take each column from the first line
    # that has a value in it, up to the next header ("*) ...").
    month_vals: dict[str, str] = {}
    for line in lines[i + 1 : i + 5]:
        if re.match(r"^\s*\*\)", line):
            break
        for k, v in values_under(lines[i], line, labels).items():
            month_vals.setdefault(k, v)

    def right_value(label: str) -> Decimal:
        j = find(lines, label)
        _, below = next_content(lines, j)
        found = NUMBER.findall(below)
        if not found:
            raise LeseFehler(f"kein Betrag unter '{label}'")
        return num(found[-1])

    result = {
        "steuerklasse": int(stkl),
        "kinderfreibetraege": float(zkf.replace(",", ".")),
        "kirchensteuer_merkmal": KONFESSION[konf],
        "gesamtbrutto": right_value(r"Gesamt-Brutto\s*$"),
        "steuerbrutto": money(month_vals.get("Steuer-Brutto")),
        "lohnsteuer": money(month_vals.get("Lohnsteuer")),
        "kirchensteuer": money(month_vals.get("Kirchensteuer")),
        "soli": money(month_vals.get("SolZ")),
        "steuerabzuege": money(month_vals.get("Steuerrechtl.")),
        "netto": right_value(r"Netto-Verdienst"),
        "auszahlung": right_value(r"Auszahlungsbetrag"),
    }

    # Verdienstbescheinigung: cumulated values of the year so far.
    year: dict = {}
    try:
        k = find(lines, r"Verdienstbescheinigung")
        for left, right in [
            ("Gesamt-Brutto", "Steuer-Brutto"),
            ("Lohnsteuer", "Kirchensteuer"),
            ("SolZ", "Steuerfreie Bezüge"),
        ]:
            h = find(lines, rf"^\s*{re.escape(left)}\s+{re.escape(right)}", k)
            # The block fills the left half; net deductions stand to the right
            # of it, from the column "Nr." on.
            nr = lines[k + 1].find("Nr.") if k + 1 < len(lines) else -1
            cut = nr if nr > 0 else 80
            vals = {}
            for line in lines[h + 1 : h + 4]:
                if NUMBER.search(line[:cut]):
                    vals = values_under(lines[h][:cut], line[:cut], [left, right])
                    break
            year[left] = money(vals.get(left))
            year[right] = money(vals.get(right))
    except LeseFehler:
        year = {}
    kum = {}
    if year:
        kum = {
            "gesamtbrutto": year["Gesamt-Brutto"],
            "steuerbrutto": year["Steuer-Brutto"],
            "lohnsteuer": year["Lohnsteuer"],
            "kirchensteuer": year["Kirchensteuer"],
            "soli": year["SolZ"],
        }
    return {
        "art": "verdienstabrechnung",
        "monat": month,
        "werte": result,
        "kumuliert": kum,
    }


def read_anmeldung(text: str) -> dict:
    """Lohnsteuer-Anmeldung as printed by the payroll program."""
    lines = text.splitlines()
    i = find(lines, r"Anmeldungszeitraum")
    month = None
    for line in lines[i : i + 4]:
        m = re.search(r"\b([A-ZÄÖÜ][a-zäöü]+) (\d{4})\b", line)
        if m and m.group(1).lower() in MONTHS_DE:
            month = f"{m.group(2)}-{MONTHS_DE[m.group(1).lower()]:02d}"
            break
    if month is None:
        raise LeseFehler("Anmeldungszeitraum nicht gefunden (nur Monate unterstützt)")
    kz: dict[str, Decimal | int] = {}
    for line in lines:
        m = re.search(r"\s(\d{2})\s+(-?[\d.]+,\d{2})\s*$", line)
        if m and m.group(1) in KENNZAHLEN:
            kz[m.group(1)] = num(m.group(2))
        m = re.search(r"\s86\s+(\d+)\s*$", line)
        if m:
            kz["86"] = int(m.group(1))
    if "42" not in kz:
        raise LeseFehler("Kennzahl 42 nicht gefunden")
    berichtigt = bool(re.search(r"Berichtigte Anmeldung\s+10\s+1\b", text))
    return {
        "art": "anmeldung",
        "monat": month,
        "kennzahlen": kz,
        "berichtigt": berichtigt,
    }


def read_journal_cumulated(text: str) -> dict:
    """Lohnjournal (kumuliert): year totals of all employees."""
    lines = text.splitlines()
    m = re.search(r"(\d{2})\.(\d{4}) bis (\d{2})\.(\d{4})", text)
    if not m:
        raise LeseFehler("Zeitraum des Lohnjournals nicht gefunden")
    h = find(lines, r"Lohnsteuer\s+SolZ")
    i = find(lines, r"^Summen:", h)
    labels = ["inclusive", "Steuer-", "RV-", "AN", "Lohnsteuer", "SolZ",
              "Kirchen-", "Abschlag", "Zahlbetrag"]
    # The line "Summen:" is shifted against the header, the rows per person
    # are aligned. So sum the person rows and check against the total line.
    totals = {label: D0 for label in labels}
    rows = 0
    for line in lines[h + 2 : i]:
        if not re.match(r"^\s+\d+\s+\d", line):
            continue
        rows += 1
        for label, cell in values_under(lines[h], line, labels).items():
            totals[label] += money(cell)
    if not rows:
        raise LeseFehler("keine Zeile je Person gefunden")
    total_line = sorted(num(x) for x in NUMBER.findall(lines[i]))
    if total_line != sorted(v for v in totals.values() if v):
        raise LeseFehler("Summe der Personenzeilen passt nicht zur Summenzeile")
    return {
        "art": "lohnjournal_kumuliert",
        "von": f"{m.group(2)}-{m.group(1)}",
        "bis": f"{m.group(4)}-{m.group(3)}",
        "werte": {
            "personen": rows,
            "gesamtbrutto": totals["inclusive"],
            "steuerbrutto": totals["Steuer-"],
            "lohnsteuer": totals["Lohnsteuer"],
            "soli": totals["SolZ"],
            "kirchensteuer": totals["Kirchen-"],
        },
    }


TEMPLATES = {
    "addison-lohn": [
        (re.compile(r"Lohn- und Gehaltsabrechnung \d{2}\.\d{4}"), read_payslip),
        (re.compile(r"Lohnsteuer-Anmeldung \d{4}"), read_anmeldung),
        (re.compile(r"Lohnjournal \(kumuliert\)"), read_journal_cumulated),
    ]
}


def pdf_text(path: Path) -> str:
    if path.suffix.lower() == ".txt":
        return path.read_text()
    if not shutil.which("pdftotext"):
        raise LeseFehler("pdftotext fehlt (Paket poppler)")
    out = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        raise LeseFehler(out.stderr.strip() or "pdftotext fehlgeschlagen")
    return out.stdout


def read_sources(source: Path, template: str) -> tuple[list[dict], list[str]]:
    files = sorted(
        p
        for p in ([source] if source.is_file() else source.rglob("*"))
        if p.suffix.lower() in {".pdf", ".txt"}
    )
    docs, skipped = [], []
    for f in files:
        text = pdf_text(f)
        if len(text.strip()) < 50:
            skipped.append(
                f"{f.name}: keine Textschicht (Scan?), Sprachmodell oder Handeingabe nötig"
            )
            continue
        for rx, reader in TEMPLATES[template]:
            if rx.search(text):
                try:
                    doc = reader(text)
                except LeseFehler as exc:
                    skipped.append(f"{f.name}: {exc}")
                    break
                doc["datei"] = f.name
                docs.append(doc)
                break
        else:
            skipped.append(f"{f.name}: Dokumentart nicht in der Vorlage")
    return docs, skipped


def assemble(docs: list[dict]) -> dict:
    alt: dict = {"monate": {}, "anmeldungen": {}, "jahressummen": []}
    for d in docs:
        if d["art"] == "verdienstabrechnung":
            alt["monate"][d["monat"]] = {**d["werte"], "quelle": d["datei"]}
            if d["kumuliert"]:
                alt["jahressummen"].append(
                    {"bis": d["monat"], **d["kumuliert"], "quelle": d["datei"]}
                )
        elif d["art"] == "anmeldung":
            alt["anmeldungen"][d["monat"]] = {
                **{f"kz{k}": v for k, v in d["kennzahlen"].items()},
                "berichtigt": d["berichtigt"],
                "quelle": d["datei"],
            }
        elif d["art"] == "lohnjournal_kumuliert":
            alt["jahressummen"].append(
                {"von": d["von"], "bis": d["bis"], **d["werte"], "quelle": d["datei"]}
            )
    years = {m[:4] for m in alt["monate"]} | {m[:4] for m in alt["anmeldungen"]}
    years |= {s["bis"][:4] for s in alt["jahressummen"]}
    if len(years) > 1:
        raise LeseFehler(f"Unterlagen aus mehreren Jahren: {sorted(years)}")
    alt["jahr"] = int(years.pop()) if years else None
    return alt


def plausibility(alt: dict) -> list[dict]:
    """Rule-based cross-checks between the documents. No amounts in the text."""
    checks = []

    def add(name: str, ok: bool, where: str) -> None:
        checks.append({"pruefung": name, "ok": ok, "wo": where})

    for month, v in alt["monate"].items():
        add(
            "Steuerabzüge = Lohnsteuer + Soli + Kirchensteuer",
            v["steuerabzuege"] == v["lohnsteuer"] + v["soli"] + v["kirchensteuer"],
            month,
        )
        add(
            "Netto = Gesamtbrutto - Steuerabzüge (ohne Sozialversicherung)",
            v["netto"] == v["gesamtbrutto"] - v["steuerabzuege"],
            month,
        )
        a = alt["anmeldungen"].get(month)
        if a:
            add(
                "Anmeldung Kz 42 = Lohnsteuer der Abrechnung",
                a["kz42"] == v["lohnsteuer"],
                month,
            )
            add(
                "Anmeldung Kz 49 = Soli der Abrechnung",
                a.get("kz49", D0) == v["soli"],
                month,
            )
            add(
                "Anmeldung Kz 61 + 62 = Kirchensteuer der Abrechnung",
                a.get("kz61", D0) + a.get("kz62", D0) == v["kirchensteuer"],
                month,
            )
    for month, a in alt["anmeldungen"].items():
        total = sum((a.get(f"kz{k}", D0) for k in ("48", "49", "47", "61", "62")), D0)
        add(
            "Anmeldung Kz 83 = 48 + 49 + 47 + 61 + 62",
            a.get("kz83", D0) == total,
            month,
        )
    sums = alt["jahressummen"]
    keys = ("steuerbrutto", "lohnsteuer", "soli", "kirchensteuer")
    for s1 in sums:
        for s2 in sums:
            if s1 is not s2 and s1["bis"] == s2["bis"] and s1["quelle"] < s2["quelle"]:
                add(
                    "Jahressummen aus zwei Dokumenten gleich",
                    all(s1[k] == s2[k] for k in keys),
                    s1["bis"],
                )
    months = sorted(alt["monate"])
    if sums and len(months) == 12:
        s = max(sums, key=lambda x: x["bis"])
        add(
            "Summe der Monate = Jahressumme",
            all(sum((alt["monate"][m][k] for m in months), D0) == s[k] for k in keys),
            s["bis"],
        )
    return checks


def cmd_read(source: Path, probe: Path, template: str) -> int:
    docs, skipped = read_sources(source, template)
    if not docs:
        print("Nichts gelesen.")
        for s in skipped:
            print(f"  - {s}")
        return 1
    alt = assemble(docs)
    checks = plausibility(alt)
    probe.mkdir(parents=True, exist_ok=True)
    out = {
        "jahr": alt["jahr"],
        "gelesen": {
            "am": dt.date.today().isoformat(),
            "vorlage": template,
            "verfahren": "pdftotext und Layout-Vorlage, ohne Sprachmodell",
            "bestaetigt": False,
        },
        "monate": {
            m: {k: plain(v) for k, v in vals.items()}
            for m, vals in sorted(alt["monate"].items())
        },
        "anmeldungen": {
            m: {k: plain(v) for k, v in vals.items()}
            for m, vals in sorted(alt["anmeldungen"].items())
        },
        "jahressummen": [
            {k: plain(v) for k, v in s.items()} for s in alt["jahressummen"]
        ],
        "plausibilitaet": checks,
        "nicht_gelesen": skipped,
    }
    (probe / "alt.yaml").write_text(
        "# Alte Ergebnisse, gelesen von werkzeuge/vorjahresprobe.py. Vor dem Vergleich\n"
        "# gegen die Originale prüfen und gelesen.bestaetigt auf true setzen. Verzichtet\n"
        "# die Person darauf, weil alle Plausibilitätsprüfungen ok sind: verzichtet.\n"
        + yaml.safe_dump(out, allow_unicode=True, sort_keys=False)
    )
    bad = [c for c in checks if not c["ok"]]
    print(
        f"Gelesen: {len(docs)} Dokumente für {alt['jahr']} "
        f"({len(alt['monate'])} Abrechnungen, {len(alt['anmeldungen'])} Anmeldungen, "
        f"{len(alt['jahressummen'])} Jahressummen)."
    )
    print(f"Plausibilität: {len(checks) - len(bad)} von {len(checks)} Prüfungen ok.")
    for c in bad:
        print(f"  - nicht ok: {c['pruefung']} ({c['wo']})")
    for s in skipped:
        print(f"  - nicht gelesen: {s}")
    print(
        f"Ergebnis: {probe / 'alt.yaml'}. Bitte gegen die Originale prüfen und bestätigen."
    )
    return 0 if not bad else 1


# --------------------------------------------------------------------------
# Comparing
# --------------------------------------------------------------------------


@dataclass
class Row:
    month: str
    key: str
    old: Decimal
    new: Decimal
    source: str

    @property
    def diff(self) -> Decimal:
        return self.new - self.old


def inputs_for(base: dict, month: str) -> dict:
    data = {
        k: v
        for k, v in base.items()
        if k not in {"monate", "aenderungen", "aus_ergebnis", "monat"}
    }
    # Groups such as arbeitnehmer are merged field by field, as for
    # stammdaten.yaml (lohnangaben.py, entscheidungen/0010).
    for since, change in sorted((base.get("aenderungen") or {}).items()):
        if str(since) <= month:
            overlay(data, {}, change, "")
    return data


def classify(
    rows: list[Row],
    input_mismatch: dict[str, list[str]],
    gaps: dict[str, list[str]] | None = None,
) -> dict[str, str]:
    """Rule-based first guess for each deviating month. The human decides.

    A month under a known gap of the module is "nicht_abgedeckt": the module
    does not claim to compute it, so a deviation there is no module error.
    """
    gaps = gaps or {}
    out: dict[str, str] = {}
    by_month: dict[str, list[Row]] = {}
    for r in rows:
        by_month.setdefault(r.month, []).append(r)
    deviating = sorted(m for m, rs in by_month.items() if any(r.diff for r in rs))
    lst = {
        m: next((r.diff for r in rs if r.key == "lohnsteuer"), D0)
        for m, rs in by_month.items()
    }
    months = sorted(by_month)
    for m in deviating:
        if m in out:
            continue
        if gaps.get(m):
            out[m] = "nicht_abgedeckt"
        elif input_mismatch.get(m):
            out[m] = "erfassung"
        elif all(abs(r.diff) <= ROUNDING for r in by_month[m]):
            out[m] = "rundung"
        else:
            later = [x for x in months if x >= m]
            earlier = [x for x in months if x < m]
            if (
                earlier
                and all(lst[x] == 0 for x in earlier)
                and len(later) > 1
                and len({lst[x] for x in later}) == 1
            ):
                for x in later:
                    out[x] = "aenderung_im_jahr"
            else:
                out[m] = "offen"
    return out


CAUSE_TEXT = {
    "erfassung": "Angaben weichen von den Merkmalen der Abrechnung ab (Erfassung?)",
    "rundung": "Differenz im Centbereich (Rundung?)",
    "aenderung_im_jahr": "Abweichung ab diesem Monat gleichbleibend (Änderung im Jahr nicht erfasst?)",
    "offen": "Ursache offen",
    "nicht_abgedeckt": "Fall liegt außerhalb des Moduls (bekannte Lücke)",
}


def gaps_by_month(module: Module | None, base: dict, months: list[str]) -> dict[str, list[str]]:
    if module is None:
        return {}
    out = {}
    for m in months:
        hit = module.gaps_for(inputs_for(base, m))
        if hit:
            out[m] = hit
    return out


def compare(alt: dict, base: dict, module: Module | None = None) -> dict:
    year = alt["jahr"]
    months = [str(m) for m in base.get("monate") or []]
    if len(months) != 12 or any(not m.startswith(str(year)) for m in months):
        raise InputError(
            f"angaben.yaml braucht unter monate alle zwölf Monate von {year}"
        )
    computed = {}
    for m in months:
        computed[m] = compute_month(inputs_for(base, m), m)

    rows: list[Row] = []
    input_mismatch: dict[str, list[str]] = {}
    for m, old in alt["monate"].items():
        r = computed[m]
        data = inputs_for(base, m)
        src = old["quelle"]
        for key, new in (
            ("lohnsteuer", r.wage_tax),
            ("soli", r.solidarity),
            ("kirchensteuer", r.church_tax),
        ):
            rows.append(Row(m, key, Decimal(old[key]), new, src))
        taxable = Decimal(str(data["bruttolohn_monat"])) + Decimal(
            str(data.get("steuerpflichtiger_kv_zuschuss_monat", 0))
        )
        mism = []
        if taxable != Decimal(old["steuerbrutto"]):
            mism.append("steuerbrutto")
        if int(data["steuerklasse"]) != int(old["steuerklasse"]):
            mism.append("steuerklasse")
        if float(data.get("kinderfreibetraege", 0)) != float(old["kinderfreibetraege"]):
            mism.append("kinderfreibetraege")
        if str(data.get("kirchensteuer", "keine")) != old["kirchensteuer_merkmal"]:
            mism.append("kirchensteuer")
        if mism:
            input_mismatch[m] = mism
    for m, a in alt["anmeldungen"].items():
        r = computed[m]
        src = a["quelle"]
        rows.append(Row(m, "anmeldung_kz42", Decimal(a["kz42"]), r.wage_tax, src))
        rows.append(
            Row(m, "anmeldung_kz49", Decimal(a.get("kz49", 0)), r.solidarity, src)
        )
        church = Decimal(a.get("kz61", 0)) + Decimal(a.get("kz62", 0))
        rows.append(Row(m, "anmeldung_kz61_62", church, r.church_tax, src))

    year_rows: list[Row] = []
    for s in alt["jahressummen"]:
        upto = [m for m in months if m <= s["bis"] and m >= s.get("von", f"{year}-01")]
        sums = {
            "lohnsteuer": sum((computed[m].wage_tax for m in upto), D0),
            "soli": sum((computed[m].solidarity for m in upto), D0),
            "kirchensteuer": sum((computed[m].church_tax for m in upto), D0),
        }
        for key, new in sums.items():
            year_rows.append(
                Row(f"bis {s['bis']}", key, Decimal(s[key]), new, s["quelle"])
            )
        steuerbrutto = sum(
            (
                Decimal(str(inputs_for(base, m)["bruttolohn_monat"]))
                + Decimal(
                    str(
                        inputs_for(base, m).get(
                            "steuerpflichtiger_kv_zuschuss_monat", 0
                        )
                    )
                )
                for m in upto
            ),
            D0,
        )
        year_rows.append(
            Row(
                f"bis {s['bis']}",
                "steuerbrutto",
                Decimal(s["steuerbrutto"]),
                steuerbrutto,
                s["quelle"],
            )
        )

    gaps = gaps_by_month(module, base, months)
    causes = classify(rows, input_mismatch, gaps)
    return {
        "gaps": gaps,
        "rows": rows,
        "year_rows": year_rows,
        "causes": causes,
        "input_mismatch": input_mismatch,
        "computed": computed,
    }


def merkmale(base: dict) -> dict:
    kv = base.get("krankenversicherung")
    out = {
        "steuerklasse": base.get("steuerklasse"),
        "krankenversicherung": kv,
        "kirchensteuer": "ja"
        if base.get("kirchensteuer", "keine") != "keine"
        else "nein",
        "kinderfreibetraege": "ja"
        if float(base.get("kinderfreibetraege", 0))
        else "nein",
        "rentenversicherungspflichtig": base.get(
            "rentenversicherungspflichtig", "nein"
        ),
        "aenderungen_im_jahr": "ja" if base.get("aenderungen") else "nein",
    }
    if kv == "privat":
        out["steuerfreier_kv_zuschuss"] = (
            "ja" if base.get("steuerfreier_kv_zuschuss_monat") else "nein"
        )
    return out


def view(alt: dict, base: dict, res: dict, title: str) -> str:
    e = html.escape

    def fmt(v: Decimal) -> str:
        s = f"{v:,.2f}"
        return s.replace(",", "X").replace(".", ",").replace("X", ".")

    def table(rows: list[Row]) -> str:
        body = []
        for r in rows:
            cls = "ok" if r.diff == 0 else "bad"
            body.append(
                f"<tr class='{cls}'><td>{e(r.month)}</td><td>{e(r.key)}</td>"
                f"<td class='n'>{fmt(r.old)}</td><td class='n'>{fmt(r.new)}</td>"
                f"<td class='n'>{fmt(r.diff)}</td><td>{e(r.source)}</td></tr>"
            )
        return (
            "<table><tr><th>Zeitraum</th><th>Wert</th><th>alt</th><th>neu</th>"
            "<th>Differenz</th><th>Quelle</th></tr>" + "".join(body) + "</table>"
        )

    causes = (
        "".join(
            f"<li><b>{e(m)}</b>: {e(CAUSE_TEXT[c])}"
            + (
                f" ({e(', '.join(res['input_mismatch'][m]))})"
                if m in res["input_mismatch"]
                else ""
            )
            + "</li>"
            for m, c in sorted(res["causes"].items())
        )
        or "<li>keine Abweichung</li>"
    )

    gaps_html = "".join(
        f"<li><b>{e(gid)}</b> ({e(', '.join(ms))})</li>"
        for gid, ms in gap_months(res.get("gaps", {})).items()
    )
    if gaps_html:
        causes += (
            "</ul><p>Diese Monate fallen unter bekannte Lücken des Moduls (luecken.md). "
            "Stimmen dort die Beträge, ist der Fall trotzdem nicht abgedeckt.</p><ul>"
            + gaps_html
        )

    weak = "".join(
        f"<li>{e(str(k))}: {e(str(v))}</li>"
        for k, v in (base.get("aus_ergebnis") or {}).items()
    )
    weak_html = (
        (
            f"<h2>Eingaben, die aus dem alten Ergebnis stammen</h2><p>Diese Werte "
            f"wurden nicht unabhängig belegt. Stimmen die Beträge, ist das für sie "
            f"kein Beweis.</p><ul>{weak}</ul>"
        )
        if weak
        else ""
    )
    plaus = alt.get("plausibilitaet", [])
    bad = [p for p in plaus if not p["ok"]]
    plaus_html = (
        f"<p>Plausibilität beim Lesen: {len(plaus) - len(bad)} von {len(plaus)} "
        f"Prüfungen ok.</p>"
    )
    if bad:
        plaus_html += (
            "<ul>"
            + "".join(
                f"<li class='bad'>{e(p['pruefung'])} ({e(p['wo'])})</li>" for p in bad
            )
            + "</ul>"
        )
    missing = [m for m in (str(x) for x in base["monate"]) if m not in alt["monate"]]
    missing_html = (
        (
            f"<p>Ohne einzelne Abrechnung, nur über die Jahressumme geprüft: "
            f"{e(', '.join(missing))}</p>"
        )
        if missing
        else ""
    )
    confirmed = CONFIRMATION.get(confirmation(alt), "<b>noch nicht bestätigt</b>")
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>{e(title)}</title>
<style>
:root{{color-scheme:light dark;--fg:#222;--line:#ddd;--bad:#fde8e8;--good:#2a7a2a;--hint:#fff7d6}}
@media (prefers-color-scheme:dark){{:root{{--fg:#e8e8e8;--line:#444;--bad:#5a2323;--good:#7fd17f;--hint:#4a4120}}}}
body{{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;color:var(--fg)}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}}
td,th{{border-bottom:1px solid var(--line);padding:.3rem .5rem;text-align:left}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}}
tr.bad td,li.bad{{background:var(--bad)}} tr.ok td.n:last-of-type{{color:var(--good)}}
.hint{{background:var(--hint);padding:.5rem 1rem;border-radius:4px}}
</style></head><body>
<h1>{e(title)}</h1>
<p>Erzeugt am {dt.date.today():%d.%m.%Y} von <code>werkzeuge/vorjahresprobe.py</code>.
Alte Werte gelesen mit Vorlage <code>{e(str(alt.get('gelesen', {}).get('vorlage')))}</code>,
{confirmed}.</p>
{plaus_html}
<h2>Ergebnis</h2><ul>{causes}</ul>
{missing_html}
<h2>Monate</h2>{table(res['rows'])}
<h2>Jahressummen</h2>{table(res['year_rows'])}
{weak_html}
<p class="hint">Die Probe bestätigt das Modul für die Regeln von {alt['jahr']}. Weicht nur das
alte Ergebnis ab, mit dem Steuerbüro klären; das Modul berichtigt keine alten Anmeldungen.</p>
</body></html>
"""


CONFIRMATION = {
    "ja": "von der Person gegen die Originale bestätigt",
    "verzichtet": "Abgleich mit den Originalen von der Person verzichtet, "
    "gestützt auf die Plausibilitätsprüfungen",
}


def confirmation(alt: dict) -> str:
    """ja, verzichtet or nein. A waiver only counts if all checks passed."""
    value = alt.get("gelesen", {}).get("bestaetigt")
    if value is True:
        return "ja"
    if value == "verzichtet" and all(c["ok"] for c in alt.get("plausibilitaet", [])):
        return "verzichtet"
    return "nein"


def gap_months(gaps: dict[str, list[str]]) -> dict[str, list[str]]:
    """{month: [gap ids]} -> {gap id: [months]}"""
    out: dict[str, list[str]] = {}
    for m, ids in sorted(gaps.items()):
        for gid in ids:
            out.setdefault(gid, []).append(m)
    return out


def cmd_compare(probe: Path, view_path: Path | None, module_path: Path = DEFAULT_MODULE) -> int:
    alt = yaml.safe_load((probe / "alt.yaml").read_text())
    base = yaml.safe_load((probe / "angaben.yaml").read_text())
    module = Module(module_path)
    if module.errors:
        print(f"Fehler im Modul {module_path}: {module.errors[0]}")
        return 1
    try:
        res = compare(alt, base, module)
    except InputError as exc:
        print(f"Fehler: {exc}")
        return 1
    rows, year_rows, causes = res["rows"], res["year_rows"], res["causes"]
    warnings = list(
        dict.fromkeys(w for r in res["computed"].values() for w in r.warnings)
    )
    same = sum(1 for r in rows if r.diff == 0)
    year_same = sum(1 for r in year_rows if r.diff == 0)
    months_checked = sorted(alt["monate"])
    ergebnis = {
        "jahr": alt["jahr"],
        "verglichen_am": dt.date.today().isoformat(),
        "alt_bestaetigt": confirmation(alt),
        "monate_einzeln": months_checked,
        "werte": [
            {
                "zeitraum": r.month,
                "wert": r.key,
                "alt": plain(r.old),
                "neu": plain(r.new),
                "differenz": plain(r.diff),
                "quelle": r.source,
            }
            for r in rows + year_rows
        ],
        "abweichungen": {
            m: {"vermutung": c, "eingaben": res["input_mismatch"].get(m, [])}
            for m, c in sorted(causes.items())
        },
        "luecken": gap_months(res["gaps"]),
        "warnungen": warnings,
        "aus_ergebnis": base.get("aus_ergebnis") or {},
        "geklaert": {},
        "rueckfluss_zugestimmt": False,
    }
    (probe / "ergebnis.yaml").write_text(
        "# Ergebnis der Vorjahresprobe. Unter geklaert je Abweichung die Ursache eintragen.\n"
        + yaml.safe_dump(ergebnis, allow_unicode=True, sort_keys=False)
    )
    year_ok = all(r.diff == 0 for r in year_rows)
    proposal = {
        "id": f"probe-{alt['jahr']}-NN",
        "jahr": alt["jahr"],
        "art": "vorjahresprobe",
        "quelle_ergebnis": "lohnprogramm",
        "merkmale": {
            **merkmale(base),
            "zeitraeume_einzeln": len(months_checked),
            "jahressumme": (
                "nicht_geprueft" if not year_rows else "gleich" if year_ok else "abweichend"
            ),
        },
        "ergebnis": {
            "gleich": len(months_checked) - len(causes),
            "abweichung_erklaert": 0,
            "offen": sum(1 for c in causes.values() if c != "nicht_abgedeckt"),
            "nicht_abgedeckt": sum(1 for c in causes.values() if c == "nicht_abgedeckt"),
        },
        "eingaben_aus_ergebnis": sorted((base.get("aus_ergebnis") or {}).keys()),
        "luecken": sorted(gap_months(res["gaps"])),
        "zugestimmt": False,
    }
    (probe / "abdeckung-vorschlag.yaml").write_text(
        "# Vorschlag für module/<id>/abdeckung.md, ohne Beträge und ohne Personendaten.\n"
        "# Format: entscheidungen/0007-abdeckung-aus-echten-faellen.md. NN durch die nächste freie Nummer ersetzen.\n"
        "# Nur mit Zustimmung der Person einreichen: dann zugestimmt: true hier und\n"
        "# rueckfluss_zugestimmt: true in ergebnis.yaml. Wer selbst einreicht, ist mit\n"
        "# GitHub-Namen sichtbar; alternativ reicht die Patin den Vorschlag ein.\n"
        + yaml.safe_dump(proposal, allow_unicode=True, sort_keys=False)
    )
    view_path = (
        view_path
        or probe.parent.parent / "ansichten" / f"vorjahresprobe-{alt['jahr']}.html"
    )
    view_path.parent.mkdir(parents=True, exist_ok=True)
    view_path.write_text(view(alt, base, res, f"Vorjahresprobe {alt['jahr']}"))

    print(
        f"Vorjahresprobe {alt['jahr']}: {len(months_checked)} Monate einzeln, "
        f"{len({r.month for r in year_rows})} Jahressummen."
    )
    print(
        f"Einzelwerte: {same} von {len(rows)} gleich. Jahressummen: "
        f"{year_same} von {len(year_rows)} gleich."
    )
    for m, c in sorted(causes.items()):
        extra = res["input_mismatch"].get(m)
        print(f"  - {m}: {CAUSE_TEXT[c]}" + (f" [{', '.join(extra)}]" if extra else ""))
    for r in year_rows:
        if r.diff:
            print(f"  - Jahressumme {r.month}, {r.key}: weicht ab ({r.source})")
    for gid, ms in gap_months(res["gaps"]).items():
        print(
            f"Lücke {gid} ({module.blocks['luecke'][gid]['art']}) betrifft "
            f"{len(ms)} Monat(e) ab {ms[0]}: Übereinstimmung dort zählt nicht als Abdeckung."
        )
    for w in warnings:
        print(f"Warnung (angaben.yaml): {w}")
    if base.get("aus_ergebnis"):
        print(
            f"Hinweis: aus dem alten Ergebnis abgeleitet, also nicht unabhängig geprüft: "
            f"{', '.join(base['aus_ergebnis'])}"
        )
    if ergebnis["alt_bestaetigt"] == "nein":
        print("Hinweis: alt.yaml ist noch nicht von der Person bestätigt.")
    elif ergebnis["alt_bestaetigt"] == "verzichtet":
        print("Hinweis: Die Person hat auf den Abgleich mit den Originalen verzichtet.")
    print(f"Ansicht: {view_path}")
    return 0 if not causes and year_ok else 1


def main(argv: list[str]) -> int:
    args = list(argv)
    opt = {}
    for flag in ("--vorlage", "--ansicht", "--modul"):
        if flag in args:
            i = args.index(flag)
            opt[flag] = args[i + 1]
            del args[i : i + 2]
    try:
        if len(args) == 3 and args[0] == "lesen":
            template = opt.get("--vorlage", "addison-lohn")
            if template not in TEMPLATES:
                print(
                    f"Vorlage unbekannt: {template}. Vorhanden: {', '.join(TEMPLATES)}"
                )
                return 2
            return cmd_read(Path(args[1]), Path(args[2]), template)
        if len(args) == 2 and args[0] == "vergleichen":
            v = opt.get("--ansicht")
            return cmd_compare(
                Path(args[1]),
                Path(v) if v else None,
                Path(opt.get("--modul", DEFAULT_MODULE)),
            )
    except LeseFehler as exc:
        print(f"Fehler beim Lesen: {exc}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
