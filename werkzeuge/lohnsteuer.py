# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Compute the monthly wage tax (Lohnsteuer) locally with the official BMF flow chart.

Usage:
  uv run werkzeuge/lohnsteuer.py abrechnung.yaml        compute and print the result
  uv run werkzeuge/lohnsteuer.py --pruefen module/<id>  run all rechenfaelle/*.yaml
  uv run werkzeuge/lohnsteuer.py --bmf abrechnung.yaml  compare with the BMF test interface

The input format is described in module/lohnsteuer-anmeldung/rechner.md. A
month file next to a stammdaten.yaml is merged with it first (lohnangaben.py,
entscheidungen/0010).
Nothing leaves the machine except with --bmf, which sends the PAP inputs to
bmf-steuerrechner.de. The BMF allows that interface for testing only, so use
it with invented test cases, never with real salary data.

A file for a single month may carry one sonstiger Bezug (a Tantieme), see
"Sonstiger Bezug" in rechner.md. It is taxed with the annual-table difference
method of the PAP (§ 39b Abs. 3 EStG) and reported in its own row.

Exit codes: 0 result without warnings, 2 result with warnings (unknown fields
in the input, see "Programmumfang und Grenzen"), 1 error or wrong usage.
"""

from __future__ import annotations

import difflib
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent / "pap"))
from lohnsteuer2022 import Lohnsteuer2022  # noqa: E402
from lohnsteuer2022juni import Lohnsteuer2022Juni  # noqa: E402
from lohnsteuer2023 import Lohnsteuer2023  # noqa: E402
from lohnsteuer2023korrigiert import Lohnsteuer2023Korrigiert  # noqa: E402
from lohnsteuer2026 import Lohnsteuer2026  # noqa: E402

BMF_INTERFACE = "https://www.bmf-steuerrechner.de/interface/2026Version1.xhtml"
BMF_CODE = "LSt2026ext"

# Church tax rate in percent of the assessment base (BK). 8 % in Bavaria and
# Baden-Württemberg, 9 % everywhere else (Kirchensteuergesetze der Länder).
CHURCH_RATE_8 = {"bayern", "baden-wuerttemberg"}

# Which flow chart applies to which payroll year, and what to tell the user.
PAP_FOR_YEAR = {
    # 2022: the changed flow chart from June, which raised the allowances back to
    # January (Steuerentlastungsgesetz 2022); the original is in PAP_VERSIONS.
    2022: (Lohnsteuer2022Juni, None),
    # 2023: corrected for the Jahressteuergesetz 2022 (Arbeitnehmer-Pauschbetrag
    # 1,230 euros back to January), January to June only, see PAP_UNTIL.
    2023: (Lohnsteuer2023Korrigiert, None),
    2026: (Lohnsteuer2026, None),
    2027: (
        Lohnsteuer2026,
        "Januar 2027 und später: vorläufig nach PAP 2026 gerechnet "
        "(BMF-Schreiben vom 04.12.2026). Nach Bekanntgabe der PAP 2027 ist "
        "der Lohnsteuerabzug in der Regel zu korrigieren (§ 41c EStG).",
    ),
}

# Every flow chart of a year in the order it was published, with a short
# name (fassung). PAP_FOR_YEAR holds the latest one; the scenario runner starts
# with an earlier one to replay a change (step neuer_pap).
PAP_VERSIONS = {
    2022: [("urspruenglich", Lohnsteuer2022), ("juni", Lohnsteuer2022Juni)],
    2023: [("urspruenglich", Lohnsteuer2023), ("jstg-2022", Lohnsteuer2023Korrigiert)],
}

# Years whose later months need a flow chart that is not stored: from July 2023
# the PAP has child reductions in long-term care (PVA).
PAP_UNTIL = {2023: "2023-06"}

# Federal states with the separate contribution ceiling East, used by the
# flow charts up to 2024 (input KRV = 1).
EAST = {"berlin-ost", "brandenburg", "mecklenburg-vorpommern", "sachsen", "sachsen-anhalt", "thueringen", "thüringen"}

STEUERKLASSEN = {1, 2, 3, 4, 5, 6}
KIRCHE = {"keine": 0, "ev": 1, "rk": 2}


class InputError(ValueError):
    pass


# Every field the payroll tools read from an input file (rechner.md). Anything
# else gives a warning above the result: a typo in an optional field or a case
# the calculator does not cover can make a plausible result wrong. It stays a
# warning because many unknown fields are harmless; lohnbelege.py only books
# with warnings after an explicit --trotz-warnung.
KNOWN_FIELDS = {
    # wage tax calculation (lohnsteuer.py)
    "monat", "monate", "bruttolohn_monat", "steuerklasse", "kinderfreibetraege",
    "kirchensteuer", "bundesland", "krankenversicherung", "pkv_basisbeitrag_monat",
    "steuerpflichtiger_kv_zuschuss_monat", "steuerfreier_kv_zuschuss_monat",
    "geburtsjahr", "rentenversicherungspflichtig", "arbeitslosenversichert",
    "freibetrag_monat", "hinzurechnung_monat", "kv_zusatzbeitrag_prozent",
    "pv_kinderlos_zuschlag", "pv_kinderabschlaege", "sonstiger_bezug",
    # payroll account and documents (lohnbelege.py, lohnkonto.py)
    "zahltag", "anmeldezeitraum", "elstam_abruf", "steuerfreier_sachbezug_monat",
    "arbeitgeber", "arbeitnehmer", "sachbezug",
    # answers to the questions of the module (lohnangaben.py, entscheidungen/0010)
    "fall",
    # free text, never read
    "notizen",
}
KNOWN_NESTED = {
    "arbeitgeber": {"name", "strasse", "plz", "ort", "steuernummer", "finanzamt", "bufa_nr"},
    "arbeitnehmer": {
        "personalnummer", "steuer_id", "vorname", "nachname", "geburtsname", "titel",
        "strasse", "plz", "ort", "land", "geburtsdatum", "geschlecht", "eintritt",
        "austritt", "berufsbezeichnung",
    },
    "sachbezug": {"bezeichnung", "abgabeort", "entgelt"},
    "sonstiger_bezug": {
        "bezeichnung", "betrag", "jahresarbeitslohn", "bisherige_sonstige_bezuege",
    },
}
# Field names that mean a sonstiger Bezug the calculator can take, but under
# its own key (rechner.md, "Sonstiger Bezug").
REDIRECT = ("tantieme", "bonus", "praemie", "einmal", "sonstige_bezuege", "weihnacht", "urlaubsgeld")
# Cases the calculator deliberately leaves out (modul.yaml, grenzen).
UNSUPPORTED = {
    ("dienstwagen", "firmenwagen", "kfz"): "Dienstwagen",
    ("abfindung",): "Abfindungen",
    ("altersversorgung", "direktversicherung", "pensionszusage", "pension"):
        "betriebliche Altersversorgung und Pensionszusagen",
    ("faktor",): "das Faktorverfahren",
}
LIMITS_HINT = (
    "deckt der Rechner nicht ab (siehe Programmumfang und Grenzen in "
    "module/lohnsteuer-anmeldung/rechner.md). Hier bitte ein Steuerbüro fragen."
)


def unknown_field(name: str, known: set[str], where: str = "") -> str:
    label = f"{where}{name}"
    lower = name.lower()
    if not where and any(s in lower for s in REDIRECT):
        return (
            f"Feld '{label}': Einen sonstigen Bezug wie eine Tantieme unter 'sonstiger_bezug' "
            "mit 'bezeichnung' und 'betrag' eintragen (rechner.md, Abschnitt Sonstiger Bezug). "
            "Nur Tantiemen sind im Modul mit Regeln hinterlegt."
        )
    for stems, what in UNSUPPORTED.items():
        if any(s in lower for s in stems):
            return f"Feld '{label}': {what} {LIMITS_HINT}"
    close = difflib.get_close_matches(name, sorted(known), n=1, cutoff=0.75)
    if close:
        return f"Unbekanntes Feld '{label}'. Meintest du '{where}{close[0]}'?"
    return f"Unbekanntes Feld '{label}'. Eigene Anmerkungen gehören unter 'notizen'."


def field_warnings(data: dict) -> list[str]:
    """Warnings for fields the payroll tools do not know (Programmumfang und Grenzen)."""
    warnings = [unknown_field(k, KNOWN_FIELDS) for k in data if k not in KNOWN_FIELDS]
    for group, known in KNOWN_NESTED.items():
        sub = data.get(group)
        if sub is None:
            continue
        if not isinstance(sub, dict):
            raise InputError(f"Feld '{group}' muss eine Gruppe von Feldern sein")
        warnings += [unknown_field(k, known, f"{group}.") for k in sub if k not in known]
    return warnings


def scope_warnings(data: dict, month: str) -> list[str]:
    """Cases outside the module that look like ordinary input (luecken.md)."""
    out = []
    benefit = Decimal(str(data.get("steuerfreier_sachbezug_monat", 0) or 0))
    if benefit > 50:
        out.append(
            "steuerfreier_sachbezug_monat über 50 €: Die Freigrenze ist überschritten, damit ist "
            "der ganze Sachbezug steuerpflichtig (§ 8 Abs. 2 Satz 11 EStG). Das deckt das Modul "
            "nicht ab (Lücke sonderverguetungen)."
        )
    sb = data.get("sonstiger_bezug")
    if isinstance(sb, dict) and "tantieme" not in str(sb.get("bezeichnung", "")).lower():
        out.append(
            f"sonstiger_bezug '{sb.get('bezeichnung')}' ist keine Tantieme. Andere Einmalzahlungen "
            "deckt das Modul nicht ab (Lücke sonderverguetungen)."
        )
    pay = str(data.get("zahltag") or "")
    if month.endswith("-12") and pay[:10] > f"{int(month[:4]) + 1}-01-21":
        out.append(
            "Lohn für Dezember wird später als drei Wochen nach Jahresende gezahlt. Dann ist er "
            "ein sonstiger Bezug des neuen Jahres (R 39b.2 Abs. 2 LStR, Lücke lohn-nach-jahreswechsel)."
        )
    return out


def warning_block(warnings: list[str]) -> list[str]:
    if not warnings:
        return []
    return [
        "**Ergebnis unter Vorbehalt.** Die Eingabedatei enthält Felder, die der Rechner nicht liest. "
        "Ist eines davon für die Lohnsteuer wichtig, stimmt das Ergebnis nicht:",
        "",
        *[f"- {w}" for w in warnings],
        "",
    ]


@dataclass
class Result:
    month: str
    pap_inputs: dict
    wage_tax: Decimal
    solidarity: Decimal
    church_base: Decimal
    church_tax: Decimal
    notes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    # sonstiger Bezug (Tantieme) of this month, zero if there is none
    bonus_label: str = ""
    bonus: Decimal = Decimal("0.00")
    bonus_wage_tax: Decimal = Decimal("0.00")
    bonus_solidarity: Decimal = Decimal("0.00")
    bonus_church_base: Decimal = Decimal("0.00")
    bonus_church_tax: Decimal = Decimal("0.00")

    @property
    def total_wage_tax(self) -> Decimal:
        return self.wage_tax + self.bonus_wage_tax

    @property
    def total_solidarity(self) -> Decimal:
        return self.solidarity + self.bonus_solidarity

    @property
    def total_church_tax(self) -> Decimal:
        return self.church_tax + self.bonus_church_tax


def cents(euro) -> int:
    return int((Decimal(str(euro)) * 100).quantize(Decimal(1), rounding=ROUND_DOWN))


def euro(cent) -> Decimal:
    return (Decimal(int(cent)) / 100).quantize(Decimal("0.01"))


def birth_year(data: dict) -> int | None:
    """geburtsjahr, or the year of arbeitnehmer.geburtsdatum (entscheidungen/0010)."""
    if data.get("geburtsjahr") is not None:
        return int(data["geburtsjahr"])
    born = (data.get("arbeitnehmer") or {}).get("geburtsdatum")
    if born:
        return int(str(born)[:4])
    return None


def birth_warning(data: dict) -> list[str]:
    born = (data.get("arbeitnehmer") or {}).get("geburtsdatum")
    if data.get("geburtsjahr") is not None and born and int(str(born)[:4]) != int(data["geburtsjahr"]):
        return [
            "geburtsjahr passt nicht zu arbeitnehmer.geburtsdatum. "
            "geburtsjahr streichen, der Rechner nimmt das Jahr aus dem Geburtsdatum."
        ]
    return []


def pap_inputs(data: dict, year: int) -> dict:
    """Map the human-readable input (rechner.md) to PAP 2026 input variables."""
    required = ["bruttolohn_monat", "steuerklasse", "krankenversicherung"]
    missing = [k for k in required if k not in data]
    if missing:
        raise InputError(f"Angaben fehlen: {', '.join(missing)}")
    stkl = int(data["steuerklasse"])
    if stkl not in STEUERKLASSEN:
        raise InputError(f"steuerklasse {stkl} gibt es nicht")
    kirche = str(data.get("kirchensteuer", "keine"))
    if kirche not in KIRCHE:
        raise InputError(f"kirchensteuer muss keine, ev oder rk sein, nicht {kirche}")

    taxable = Decimal(str(data["bruttolohn_monat"])) + Decimal(
        str(data.get("steuerpflichtiger_kv_zuschuss_monat", 0))
    )
    p = {
        "LZZ": 2,  # monthly payroll
        "RE4": cents(taxable),
        "STKL": stkl,
        "R": KIRCHE[kirche],
        "ZKF": str(data.get("kinderfreibetraege", 0)),
        "KRV": 0 if data.get("rentenversicherungspflichtig", "nein") == "ja" else 1,
        "ALV": 0 if data.get("arbeitslosenversichert", "nein") == "ja" else 1,
        "LZZFREIB": cents(data.get("freibetrag_monat", 0)),
        "LZZHINZU": cents(data.get("hinzurechnung_monat", 0)),
    }

    kv = data["krankenversicherung"]
    if kv == "privat":
        if "pkv_basisbeitrag_monat" not in data:
            raise InputError(
                "pkv_basisbeitrag_monat fehlt (Basisbeitrag KV und PV laut ELStAM)"
            )
        p["PKV"] = 1
        p["PKPV"] = cents(data["pkv_basisbeitrag_monat"])
        p["PKPVAGZ"] = cents(data.get("steuerfreier_kv_zuschuss_monat", 0))
    elif kv == "gesetzlich":
        p["PKV"] = 0
        p["KVZ"] = str(data.get("kv_zusatzbeitrag_prozent", 0))
        p["PVZ"] = 1 if data.get("pv_kinderlos_zuschlag", "nein") == "ja" else 0
        p["PVA"] = int(data.get("pv_kinderabschlaege", 0))
        p["PVS"] = 1 if data.get("bundesland") == "sachsen" else 0
    else:
        raise InputError("krankenversicherung muss privat oder gesetzlich sein")

    born = birth_year(data)
    if born is not None:
        # ALTER1: 64th birthday completed before the start of the payroll year.
        # Born in year g, the 64th birthday falls in g + 64, so this holds from
        # year g + 65 on. AJAHR is the year after the 64th birthday.
        born = int(born)
        if year >= born + 65:
            p["ALTER1"] = 1
            p["AJAHR"] = born + 65

    if year < 2025:
        # Up to 2024: KRV 0 = pension insurance West, 1 = East, 2 = not insured.
        if p["KRV"] == 1:
            p["KRV"] = 2
        elif data.get("bundesland") in EAST:
            p["KRV"] = 1
    if year < 2026 and p["PKV"] == 1:
        # Up to 2025: PKV 1 = private without, 2 = with tax-free employer subsidy.
        p["PKV"] = 2 if p.pop("PKPVAGZ", 0) else 1
    if year < 2026:
        p.pop("ALV", None)  # unemployment insurance enters the flow chart in 2026
        p.pop("PKPVAGZ", None)
    if year < 2024:
        p.pop("PVA", None)  # child reductions in long-term care from July 2023

    sb = data.get("sonstiger_bezug")
    if sb is not None:
        if not isinstance(sb, dict) or "betrag" not in sb or "bezeichnung" not in sb:
            raise InputError("sonstiger_bezug braucht bezeichnung und betrag")
        amount = Decimal(str(sb["betrag"]))
        if amount <= 0:
            raise InputError("sonstiger_bezug.betrag muss größer als 0 sein")
        if "jahresarbeitslohn" in sb:
            annual = Decimal(str(sb["jahresarbeitslohn"]))
        else:
            # R 39b.6 Abs. 2 LStR: wages already paid plus wages expected for the
            # rest of the year, without this payment. For a salary that stays
            # the same all year that is twelve times the monthly taxable wage,
            # plus sonstige Bezüge paid earlier in the same year.
            annual = 12 * taxable + Decimal(str(sb.get("bisherige_sonstige_bezuege", 0)))
        p["SONSTB"] = cents(amount)
        p["JRE4"] = cents(annual)
        p["JFREIB"] = cents(12 * Decimal(str(data.get("freibetrag_monat", 0))))
        p["JHINZU"] = cents(12 * Decimal(str(data.get("hinzurechnung_monat", 0))))
    return p


def compute_month(data: dict, month: str) -> Result:
    try:
        year = int(month[:4])
    except ValueError as exc:
        raise InputError(f"Monat '{month}' nicht im Format JJJJ-MM") from exc
    if year not in PAP_FOR_YEAR:
        raise InputError(f"Für {year} ist kein Programmablaufplan hinterlegt")
    if year in PAP_UNTIL and month > PAP_UNTIL[year]:
        raise InputError(
            f"Für {month} ist kein Programmablaufplan hinterlegt, nur bis {PAP_UNTIL[year]}"
        )
    pap_class, note = PAP_FOR_YEAR[year]
    warnings = field_warnings(data) + birth_warning(data) + scope_warnings(data, month)
    p = pap_inputs(data, year)
    calc = pap_class(**p)
    calc.MAIN()
    wage_tax = euro(calc.getLstlzz())
    solidarity = euro(calc.getSolzlzz())
    church_base = euro(calc.getBk())
    church_tax = Decimal("0.00")
    if p["R"]:
        rate = 8 if data.get("bundesland") in CHURCH_RATE_8 else 9
        church_tax = (church_base * rate / 100).quantize(
            Decimal("0.01"), rounding=ROUND_DOWN
        )
    notes = [note] if note else []
    if p["R"] and "bundesland" not in data:
        notes.append("bundesland fehlt, Kirchensteuer mit 9 % gerechnet")
    result = Result(
        month, p, wage_tax, solidarity, church_base, church_tax, notes, warnings
    )
    if "SONSTB" in p:
        sb = data["sonstiger_bezug"]
        result.bonus_label = str(sb["bezeichnung"])
        result.bonus = euro(p["SONSTB"])
        result.bonus_wage_tax = euro(calc.getSts())
        result.bonus_solidarity = euro(calc.getSolzs())
        result.bonus_church_base = euro(calc.getBks())
        if p["R"]:
            rate = 8 if data.get("bundesland") in CHURCH_RATE_8 else 9
            result.bonus_church_tax = (result.bonus_church_base * rate / 100).quantize(
                Decimal("0.01"), rounding=ROUND_DOWN
            )
        if "jahresarbeitslohn" not in sb:
            notes.append(
                f"Sonstiger Bezug: voraussichtlicher Jahresarbeitslohn ohne den Bezug "
                f"angenommen als 12 × Monatslohn = {euro(p['JRE4'])} €. Ändert sich das "
                "Gehalt im Jahr oder begann die Beschäftigung erst im Lauf des Jahres, "
                "'jahresarbeitslohn' angeben (R 39b.6 Abs. 2 LStR)."
            )
    return result


# Features a correction after the year end needs to be the same in every month
# of the year (see compute_year). Steuerklasse and Kinderfreibeträge are taken
# from the last month instead (rule jahreslohnsteuer_letzter_monat).
YEAR_UNIFORM = ("R", "KRV", "PKV", "KVZ", "PVZ", "PVS", "PVA", "ALV", "ALTER1", "AJAHR")
YEAR_FROM_LAST = ("STKL", "ZKF")


@dataclass
class YearResult:
    year: int
    months: list[str]
    wage: Decimal  # Jahresarbeitslohn: taxable wage of the months plus sonstige Bezüge
    wage_tax: Decimal
    solidarity: Decimal
    church_tax: Decimal
    church: str  # keine, ev or rk
    from_last: list[str] = field(default_factory=list)  # features that changed, taken from the last month


def compute_year(datas: dict[str, dict], year: int) -> YearResult:
    """Jahreslohnsteuer on the Jahresarbeitslohn of the booked months (§ 41c Abs. 3
    Satz 2 EStG, R 41c.1 Abs. 6 LStR), for a correction after the year end.

    The flow chart runs once with the annual payroll period (LZZ 1). Wage,
    allowances and sonstige Bezüge are summed; the PKV contributions, which the
    flow chart takes as monthly amounts times twelve, enter as their sum over the
    booked months divided by twelve. Features that select the table must be the
    same all year, otherwise the year needs a person who knows § 42b (Lücke
    korrektur-nach-jahresende). Steuerklasse and Kinderfreibeträge come from the
    last month, as in the Lohnsteuer-Jahresausgleich (§ 42b Abs. 2 Satz 3 EStG,
    rule jahreslohnsteuer_letzter_monat).
    """
    if year not in PAP_FOR_YEAR:
        raise InputError(f"Für {year} ist kein Programmablaufplan hinterlegt")
    months = sorted(datas)
    inputs, bonus = [], 0
    for m in months:
        data = {k: v for k, v in datas[m].items() if k != "sonstiger_bezug"}
        inputs.append(pap_inputs(data, year))
        sb = datas[m].get("sonstiger_bezug")
        if isinstance(sb, dict) and "betrag" in sb:
            bonus += cents(sb["betrag"])
    differ = [k for k in YEAR_UNIFORM if len({str(p.get(k)) for p in inputs}) > 1]
    lands = {datas[m].get("bundesland") for m in months}
    if differ or len(lands) > 1:
        raise InputError(
            f"Steuermerkmale ändern sich im Jahr {year} ({', '.join(differ or ['bundesland'])}). "
            "Die Jahreslohnsteuer dafür rechnet das Werkzeug nicht, nur bei Wechseln von Steuerklasse "
            "und Kinderfreibeträgen (Lücke korrektur-nach-jahresende)."
        )
    p = dict(inputs[-1])
    p["LZZ"] = 1
    p["RE4"] = sum(x["RE4"] for x in inputs) + bonus
    p["LZZFREIB"] = sum(x["LZZFREIB"] for x in inputs)
    p["LZZHINZU"] = sum(x["LZZHINZU"] for x in inputs)
    for key in ("PKPV", "PKPVAGZ"):
        if key in p:
            p[key] = Decimal(sum(x.get(key, 0) for x in inputs)) / 12
    pap_class, _ = PAP_FOR_YEAR[year]
    calc = pap_class(**p)
    calc.MAIN()
    church = str(datas[months[-1]].get("kirchensteuer", "keine"))
    church_tax = Decimal("0.00")
    if p["R"]:
        rate = 8 if datas[months[-1]].get("bundesland") in CHURCH_RATE_8 else 9
        church_tax = (euro(calc.getBk()) * rate / 100).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
    changed = [k for k in YEAR_FROM_LAST if len({str(x.get(k)) for x in inputs}) > 1]
    return YearResult(
        year, months, euro(p["RE4"]), euro(calc.getLstlzz()), euro(calc.getSolzlzz()), church_tax, church,
        changed,
    )


def months_of(data: dict) -> list[str]:
    months = data.get("monate") or ([data["monat"]] if "monat" in data else [])
    if not months:
        raise InputError("monat oder monate fehlt")
    return [str(m) for m in months]


def compute(data: dict) -> list[Result]:
    months = months_of(data)
    if "sonstiger_bezug" in data and len(months) > 1:
        raise InputError(
            "sonstiger_bezug gehört zu genau einem Monat; dafür eine eigene Datei mit 'monat' anlegen"
        )
    return [compute_month(data, m) for m in months]


def report(results: list[Result]) -> str:
    warnings = list(dict.fromkeys(w for r in results for w in r.warnings))
    lines = warning_block(warnings)
    lines += ["| Monat | Lohnsteuer | Soli | Kirchensteuer |", "|---|---:|---:|---:|"]
    total = [Decimal("0.00")] * 3
    for r in results:
        vals = (r.wage_tax, r.solidarity, r.church_tax)
        total = [t + v for t, v in zip(total, vals)]
        lines.append(f"| {r.month} | {vals[0]} € | {vals[1]} € | {vals[2]} € |")
        if r.bonus:
            vals = (r.bonus_wage_tax, r.bonus_solidarity, r.bonus_church_tax)
            total = [t + v for t, v in zip(total, vals)]
            lines.append(
                f"| {r.month} sonstiger Bezug: {r.bonus_label} ({r.bonus} €) "
                f"| {vals[0]} € | {vals[1]} € | {vals[2]} € |"
            )
    if len(results) > 1 or any(r.bonus for r in results):
        lines.append(
            f"| **Summe** | **{total[0]} €** | **{total[1]} €** | **{total[2]} €** |"
        )
    lines.append("")
    lines.append(
        f"Zu zahlen an das Finanzamt: **{sum(total)} €** "
        "(Lohnsteuer, Solidaritätszuschlag und Kirchensteuer zusammen)."
    )
    notes = dict.fromkeys(n for r in results for n in r.notes)
    for n in notes:
        lines.append(f"\nHinweis: {n}")
    lines.append(
        "\nEingaben für den Programmablaufplan (erster Monat): "
        + ", ".join(f"{k}={v}" for k, v in results[0].pap_inputs.items())
    )
    if warnings:
        lines.append("")
        lines += warning_block(warnings)
    return "\n".join(lines).rstrip() + "\n"


def check_cases(module_dir: Path) -> tuple[int, int, list[str]]:
    """Compare every rechenfaelle/*.yaml with its expected values (euro)."""
    passed = failed = 0
    errors: list[str] = []
    for case_file in sorted((module_dir / "rechenfaelle").glob("*.yaml")):
        case = yaml.safe_load(case_file.read_text())
        name = case_file.stem
        try:
            result = compute_month(case["abrechnung"], str(case["abrechnung"]["monat"]))
        except (InputError, KeyError) as exc:
            failed += 1
            errors.append(f"rechenfall {name}: {exc}")
            continue
        if result.warnings:
            failed += 1
            errors += [f"rechenfall {name}: {w}" for w in result.warnings]
            continue
        got = {
            "lohnsteuer": result.wage_tax,
            "soli": result.solidarity,
            "kirchensteuer_bemessung": result.church_base,
            "kirchensteuer": result.church_tax,
            "lohnsteuer_sonstiger_bezug": result.bonus_wage_tax,
            "soli_sonstiger_bezug": result.bonus_solidarity,
            "kirchensteuer_bemessung_sonstiger_bezug": result.bonus_church_base,
            "kirchensteuer_sonstiger_bezug": result.bonus_church_tax,
        }
        for key, expected in case.get("erwartet", {}).items():
            if key not in got:
                errors.append(f"rechenfall {name}: unbekannter Wert '{key}'")
                failed += 1
            elif got[key] == Decimal(str(expected)).quantize(Decimal("0.01")):
                passed += 1
            else:
                failed += 1
                errors.append(
                    f"rechenfall {name}: {key} erwartet {expected}, ergibt {got[key]}"
                )
    return passed, failed, errors


def bmf_compare(data: dict) -> int:
    data = data.get("abrechnung", data)  # accept rechenfaelle files too
    month = months_of(data)[0]
    result = compute_month(data, month)
    for w in result.warnings:
        print(f"Warnung: {w}")
    query = {"code": BMF_CODE, **{k: str(v) for k, v in result.pap_inputs.items()}}
    url = f"{BMF_INTERFACE}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    bad = [e.get("name") for e in root.iter("eingabe") if e.get("status") != "ok"]
    if bad:
        print(f"BMF lehnt Eingaben ab: {bad}")
        return 1
    out = {a.get("name"): int(a.get("value") or 0) for a in root.iter("ausgabe")}
    pairs = {
        "lohnsteuer": (euro(out["LSTLZZ"]), result.wage_tax),
        "soli": (euro(out["SOLZLZZ"]), result.solidarity),
        "kirchensteuer_bemessung": (euro(out["BK"]), result.church_base),
    }
    if "SONSTB" in result.pap_inputs:
        pairs["lohnsteuer_sonstiger_bezug"] = (euro(out["STS"]), result.bonus_wage_tax)
        pairs["soli_sonstiger_bezug"] = (euro(out["SOLZS"]), result.bonus_solidarity)
        pairs["kirchensteuer_bemessung_sonstiger_bezug"] = (
            euro(out["BKS"]),
            result.bonus_church_base,
        )
    ok = True
    for key, (bmf, ours) in pairs.items():
        same = bmf == ours
        ok &= same
        print(
            f"{key:40} BMF {bmf:>10}  lokal {ours:>10}  {'ok' if same else 'ABWEICHUNG'}"
        )
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "--pruefen":
        passed, failed, errors = check_cases(Path(argv[1]))
        print(
            f"{'OK' if not errors else 'FEHLER'}  Rechenfälle: {passed} bestanden, {failed} fehlgeschlagen"
        )
        for e in errors:
            print(f"  - {e}")
        return 0 if not errors else 1
    if len(argv) == 2 and argv[0] == "--bmf":
        return bmf_compare(yaml.safe_load(Path(argv[1]).read_text()))
    if len(argv) == 1:
        from lohnangaben import resolve  # merges stammdaten.yaml, see entscheidungen/0010

        try:
            resolved = resolve(Path(argv[0]))
            results = compute(resolved.data)
        except ValueError as exc:  # InputError, also when raised via lohnangaben
            print(f"Fehler: {exc}")
            return 1
        for note in resolved.notes:
            results[0].notes.append(note)
        print(report(results), end="")
        return 2 if any(r.warnings for r in results) else 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
