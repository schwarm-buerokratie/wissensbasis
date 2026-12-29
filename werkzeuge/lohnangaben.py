# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Merge the payroll input of one month from master data and the month file.

Usage:
  uv run werkzeuge/lohnangaben.py <akte>/angaben JJJJ-MM [--belege ORDNER] [--flach | --aenderungen]

A case file keeps its payroll input on two levels (entscheidungen/0010):

  angaben/stammdaten.yaml   a list of states (staende); each starts in a month
                            (ab: JJJJ-MM) and holds until a later state changes
                            a field. The first state is complete, every later
                            one names only what changes, and why (beleg).
  angaben/JJJJ-MM.yaml      only what concerns this month: monat, zahltag,
                            elstam_abruf, sonstiger_bezug, abweichend, notizen

The result is the flat input the other payroll tools have always read
(module/lohnsteuer-anmeldung/rechner.md). For a sonstiger Bezug the annual
values (jahresarbeitslohn, bisherige_sonstige_bezuege) are derived from the
wage journal of the year and the states, unless the month file names them.

Without --flach the output also says where each field comes from.
--aenderungen prints only what changed against the previous month and which
documents to check this month (unterlagen.md), without amounts, so an agent
can read it. Routine months say "keine". A month
file without stammdaten.yaml next to it is returned unchanged (old format).
The output contains salary data; print it only for the person.

Exit codes: 0 ok, 1 error.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import lohnakte  # noqa: E402
import lohnkonto as lk  # noqa: E402
from lohnsteuer import KNOWN_FIELDS, PAP_FOR_YEAR, InputError  # noqa: E402

DEFAULT_MODULE = Path(__file__).resolve().parent.parent / "module" / "lohnsteuer-anmeldung"

STAMMDATEN = "stammdaten.yaml"
# Only the move tool (lohnakte_umzug.py) reads a file in the old single-person layout.
ALLOW_OLD_LAYOUT = False
# Groups merged field by field; every other value is replaced as a whole.
GROUPS = ("arbeitgeber", "arbeitnehmer", "sachbezug", "fall")
# The only keys of a month file next to stammdaten.yaml.
MONTH_KEYS = {
    "monat",
    "zahltag",
    "elstam_abruf",
    "sonstiger_bezug",
    "jahresabschluss",
    "tantieme_verzicht",
    "abweichend",
    "notizen",
}
# Keys of a state that are not input fields.
STATE_META = {"ab", "beleg", "_quelle"}
# The first state must carry what the calculator cannot do without.
REQUIRED_FIRST = ("bruttolohn_monat", "steuerklasse", "krankenversicherung")
# Current wage of a month: the wage types in Steuerbrutto with tax key 2.
CURRENT_WAGE = tuple(
    nr for nr, w in lk.WAGE_TYPES.items() if w.taxable and w.tax_key == "2"
)
BONUS = tuple(nr for nr, w in lk.WAGE_TYPES.items() if w.tax_key == "3")


class AngabenError(InputError):
    pass


@dataclass
class Resolved:
    data: dict
    origin: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    # first month of the master data now in force (for stammdaten-JJJJ.csv)
    master_since: str = ""
    flat: bool = False
    # what differs from the previous month and needs the agent's judgment,
    # and documents or events to check this month (entscheidungen/0010, 0011);
    # field names and ids only, never amounts
    changes: list[str] = field(default_factory=list)
    reminders: list[str] = field(default_factory=list)


def month_str(value, where: str) -> str:
    s = str(value)
    if (
        len(s) != 7
        or s[4] != "-"
        or not (s[:4] + s[5:]).isdigit()
        or not 1 <= int(s[5:]) <= 12
    ):
        raise AngabenError(
            f"{where}: Monat im Format JJJJ-MM erwartet, gefunden {value!r}"
        )
    return s


def previous_month(month: str) -> str:
    y, m = int(month[:4]), int(month[5:])
    return f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"


def next_month(month: str) -> str:
    y, m = int(month[:4]), int(month[5:])
    return f"{y + m // 12}-{m % 12 + 1:02d}"


def load_states(path: Path) -> list[dict]:
    raw = yaml.safe_load(path.read_text()) or {}
    states = raw.get("staende") if isinstance(raw, dict) else None
    if not isinstance(states, list) or not states:
        raise AngabenError(
            f"{path.name}: braucht eine Liste 'staende' mit mindestens einem Stand"
        )
    for i, st in enumerate(states):
        if not isinstance(st, dict) or "ab" not in st:
            raise AngabenError(f"{path.name}: Stand {i + 1} braucht 'ab: JJJJ-MM'")
        st["ab"] = month_str(st["ab"], f"{path.name}, Stand {i + 1}")
        for g in GROUPS:
            if g in st and not isinstance(st[g], dict):
                raise AngabenError(
                    f"{path.name}, Stand ab {st['ab']}: '{g}' muss eine Gruppe sein"
                )
        if "abweichend" in st or "monat" in st or "zahltag" in st:
            raise AngabenError(
                f"{path.name}, Stand ab {st['ab']}: monat, zahltag und abweichend gehören in die Monatsdatei"
            )
    # Stable sort: a later state with the same ab corrects the earlier one
    # (retroactive correction without rewriting a booked state).
    states.sort(key=lambda s: s["ab"])
    missing = [k for k in REQUIRED_FIRST if states[0].get(k) in (None, "")]
    if missing:
        raise AngabenError(
            f"{path.name}: der erste Stand (ab {states[0]['ab']}) ist nicht vollständig, es fehlt {', '.join(missing)}"
        )
    for st in states[1:]:
        if not str(st.get("beleg") or "").strip():
            raise AngabenError(
                f"{path.name}, Stand ab {st['ab']}: 'beleg' fehlt (woher kommt die Änderung?)"
            )
    return states


def label(state: dict) -> str:
    beleg = str(state.get("beleg") or "").strip()
    return f"{state.get('_quelle', 'stammdaten')} ab {state['ab']}" + (f" ({beleg})" if beleg else "")


def load_employer_states(path: Path) -> list[dict]:
    """States of the employer in a Lohnakte (angaben/arbeitgeber.yaml, Entscheidung 0014)."""
    if not path.exists():
        raise AngabenError(f"{path} fehlt (Stände des Arbeitgebers, Entscheidung 0014)")
    raw = yaml.safe_load(path.read_text()) or {}
    states = raw.get("staende") if isinstance(raw, dict) else None
    if not isinstance(states, list) or not states:
        raise AngabenError(f"{path.name}: braucht eine Liste 'staende' mit mindestens einem Stand")
    for i, st in enumerate(states):
        if not isinstance(st, dict) or not st.get("ab"):
            raise AngabenError(f"{path.name}: Stand {i + 1} braucht 'ab: JJJJ-MM'")
        st["ab"] = month_str(st["ab"], f"{path.name}, Stand {i + 1}")
        wrong = lohnakte.person_keys(st) + lohnakte.derived_keys(st)
        if wrong:
            raise AngabenError(
                f"{path.name}, Stand ab {st['ab']}: {', '.join(wrong)} gehört nicht zum Arbeitgeber, "
                "sondern in die Stammdaten der Person (personen/<nr>/angaben/stammdaten.yaml)"
                + (" oder wird abgeleitet" if lohnakte.derived_keys(st) else "")
            )
        if i and not str(st.get("beleg") or "").strip():
            raise AngabenError(f"{path.name}, Stand ab {st['ab']}: 'beleg' fehlt (woher kommt die Änderung?)")
        st["_quelle"] = "arbeitgeber"
    states.sort(key=lambda s: s["ab"])
    return states


def load_combined(angaben: Path) -> list[dict]:
    """States for a person: in a Lohnakte the employer's first, then the person's.

    A field lives on one level only (Entscheidung 0014, section 3); a person
    state with an employer field stops the run instead of one level winning.
    """
    angaben = Path(angaben)
    if not ALLOW_OLD_LAYOUT and lohnakte.is_old_akte(angaben.parent):
        raise AngabenError(lohnakte.OLD_AKTE_HINT)
    states = load_states(angaben / STAMMDATEN)
    emp_file = lohnakte.employer_file(angaben)
    if emp_file is None:
        return states
    for st in states:
        wrong = lohnakte.employer_keys(st)
        if wrong:
            raise AngabenError(
                f"{STAMMDATEN}, Stand ab {st['ab']}: {', '.join(wrong)} gehört nach angaben/arbeitgeber.yaml der Lohnakte"
            )
        derived = lohnakte.derived_keys(st)
        if derived:
            raise AngabenError(
                f"{STAMMDATEN}, Stand ab {st['ab']}: {', '.join(derived)} wird aus der Zahl der Personen "
                "in der Lohnakte abgeleitet, bitte löschen"
            )
    return sorted(load_employer_states(emp_file) + states, key=lambda s: s["ab"])


def active_persons(akte: Path, month: str) -> list[str]:
    """Personalnummern with a state in force and employed in month."""
    out = []
    for d in lohnakte.person_dirs(akte):
        stamm = d / "angaben" / STAMMDATEN
        if not stamm.exists():
            continue
        raw = yaml.safe_load(stamm.read_text()) or {}
        first = (raw.get("staende") or [{}])[0] if isinstance(raw, dict) else {}
        if not isinstance(first, dict) or not first.get("ab"):
            continue  # person created from the template, not filled in yet
        try:
            data, _ = state_for(load_states(stamm), month)
        except AngabenError as exc:
            if "gilt noch kein Stand" in str(exc):
                continue
            raise AngabenError(f"Person {d.name}: {exc}") from exc
        if employed(data, month):
            out.append(d.name)
    return out


def derive_case(data: dict, origin: dict, angaben: Path, month: str) -> None:
    """fall.weitere_beschaeftigte from the persons of the Lohnakte."""
    akte = lohnakte.lohnakte_of(angaben)
    if akte is None:
        return
    persons = active_persons(akte, month)
    data["fall"] = {**(data.get("fall") or {}), "weitere_beschaeftigte": "ja" if len(persons) > 1 else "nein"}
    origin["fall.weitere_beschaeftigte"] = f"abgeleitet: {len(persons)} Person(en) mit Lohn in {month}"


def overlay(data: dict, origin: dict, values: dict, source: str) -> None:
    for k, v in values.items():
        if k in STATE_META:
            continue
        if k in GROUPS and isinstance(v, dict):
            group = dict(data.get(k) or {})
            for sk, sv in v.items():
                group[sk] = sv
                origin[f"{k}.{sk}"] = source
            data[k] = group
        else:
            data[k] = v
            origin[k] = source


def state_for(states: list[dict], month: str) -> tuple[dict, dict]:
    data: dict = {}
    origin: dict = {}
    active = [s for s in states if s["ab"] <= month]
    if not active:
        raise AngabenError(
            f"Für {month} gilt noch kein Stand, der erste beginnt {states[0]['ab']}"
        )
    for st in active:
        overlay(data, origin, st, label(st))
    return data, origin


def master_since(states: list[dict], month: str) -> str:
    """First month of the master data (lohnkonto.MASTER_FIELDS) in force in month."""
    since = ""
    previous = None
    acc: dict = {}
    for st in (s for s in states if s["ab"] <= month):
        overlay(acc, {}, st, "")
        rec = lk.master_record({**acc, "elstam_abruf": None})
        if rec != previous:
            since = st["ab"]
            previous = rec
    return since


def add_months(day, n: int) -> str:
    """Month (JJJJ-MM) of a date plus n months."""
    y, m = int(str(day)[:4]), int(str(day)[5:7]) + n
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return f"{y}-{m:02d}"


def closings(folder: Path, month: str) -> dict[int, dict]:
    """Recorded closings (jahresabschluss) in the month files up to month, by business year."""
    out: dict[int, dict] = {}
    for f in sorted(folder.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].yaml")):
        if f.stem > month:
            break
        event = (yaml.safe_load(f.read_text()) or {}).get("jahresabschluss")
        if event is None:
            continue
        if not isinstance(event, dict) or not {"jahr", "festgestellt", "tantieme"} <= set(event):
            raise AngabenError(
                f"{f.name}: jahresabschluss braucht jahr, festgestellt (JJJJ-MM-TT) und tantieme (auch 0)"
            )
        lk.iso_date(event["festgestellt"], f"{f.name}: jahresabschluss.festgestellt")
        out[int(event["jahr"])] = {**event, "datei": f.name}
    for year, day in waivers(folder, month).items():
        if year in out and str(out[year]["festgestellt"]) <= day:
            out[year]["verzicht"] = day
    return out


def waivers(folder: Path, month: str) -> dict[int, str]:
    """Recorded waivers (tantieme_verzicht: {jahr, am}) up to month, by business year."""
    out: dict[int, str] = {}
    for f in sorted(folder.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].yaml")):
        if f.stem > month:
            break
        event = (yaml.safe_load(f.read_text()) or {}).get("tantieme_verzicht")
        if event is None:
            continue
        if not isinstance(event, dict) or not {"jahr", "am"} <= set(event):
            raise AngabenError(f"{f.name}: tantieme_verzicht braucht jahr und am (JJJJ-MM-TT)")
        day = lk.iso_date(event["am"], f"{f.name}: tantieme_verzicht.am")
        if day[:7] != f.stem:
            raise AngabenError(
                f"{f.name}: tantieme_verzicht.am liegt nicht in diesem Monat, in die Monatsdatei {day[:7]} eintragen"
            )
        out[int(event["jahr"])] = day
    return out


def shown(event: dict) -> bool:
    """Is the Tantieme shown in the adopted closing (ausgewiesen, default ja)?"""
    return str(event.get("ausgewiesen", "ja")).lower() not in ("nein", "false")


def tantieme_label(event: dict) -> str:
    return f"Tantieme {event['jahr']}"


def tantieme_booked(event: dict, belege: Path | None, except_month: str = "") -> bool:
    """Is the Tantieme of this closing in a wage journal (wage type 1200 with its label)?

    Bookings of except_month do not count, so a month that holds the Tantieme
    can be computed again.
    """
    if belege is None:
        return False
    first = int(str(event["festgestellt"])[:4])
    for y in range(first, first + 2):
        for r in lk.read(belege.parent / str(y) / f"lohnjournal-{y}.csv"):
            if f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" == except_month:
                continue
            if r["la_nr"] in BONUS and f"sonstiger Bezug: {tantieme_label(event)}" in r.get("bemerkung", ""):
                if Decimal(r["betrag"]) != 0:
                    return True
    return False


def tantieme_due(event: dict, data: dict) -> str | None:
    """Month the Tantieme flows: festgestellt plus the months under fall, if known,
    or the month of a waiver after the closing if that comes first (a waiver of
    the arisen claim is an inflow, begruendung tantieme-zufluss)."""
    n = (data.get("fall") or {}).get("tantieme_faelligkeit_monate")
    due = None if n is None else add_months(event["festgestellt"], int(n))
    if not shown(event):
        due = None  # not in the closing: no inflow at the due date, only by payment or waiver
    waived = str(event["verzicht"])[:7] if event.get("verzicht") else None
    if waived and (due is None or waived < due):
        return waived
    return due


def latest_elstam(folder: Path, month: str) -> tuple[str, str] | None:
    """Latest elstam_abruf from the month files up to month: (date, month file)."""
    found = None
    for f in sorted(folder.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].yaml")):
        if f.stem > month:
            break
        value = (yaml.safe_load(f.read_text()) or {}).get("elstam_abruf")
        if value not in (None, ""):
            found = (str(value), f.stem)
    return found


def monthly_wage(data: dict) -> Decimal:
    return Decimal(str(data.get("bruttolohn_monat", 0) or 0)) + Decimal(
        str(data.get("steuerpflichtiger_kv_zuschuss_monat", 0) or 0)
    )


def employed(data: dict, month: str) -> bool:
    an = data.get("arbeitnehmer") or {}
    start, end = an.get("eintritt"), an.get("austritt")
    if start and str(start)[:7] > month:
        return False
    if end and str(end)[:7] < month:
        return False
    return True


def annual_values(
    states: list[dict], month: str, current: dict, journal: list[dict]
) -> tuple[Decimal, Decimal, list[str]]:
    """jahresarbeitslohn and bisherige_sonstige_bezuege for a bonus in month (R 39b.6 Abs. 2 LStR)."""
    year = month[:4]
    notes: list[str] = []
    paid = Decimal("0.00")
    bonus = Decimal("0.00")
    estimated: list[str] = []
    unknown: list[str] = []
    m = f"{year}-01"
    while m < month:
        booked = lk.booked(journal, m)
        if booked:
            paid += sum(
                (booked.get(nr, Decimal("0")) for nr in CURRENT_WAGE), Decimal("0")
            )
            bonus += sum((booked.get(nr, Decimal("0")) for nr in BONUS), Decimal("0"))
        elif any(s["ab"] <= m for s in states):
            data, _ = state_for(states, m)
            if employed(data, m):
                paid += monthly_wage(data)
                estimated.append(m)
        elif employed(current, m):
            unknown.append(m)
        m = next_month(m)
    if unknown:
        raise AngabenError(
            f"Jahresarbeitslohn nicht ableitbar: {', '.join(unknown)} weder gebucht noch von einem Stand "
            "erfasst. Lag der Eintritt später, arbeitnehmer.eintritt eintragen, sonst "
            "jahresarbeitslohn unter sonstiger_bezug angeben (R 39b.6 Abs. 2 LStR)."
        )
    rest = Decimal("0.00")
    m = month
    while m[:4] == year:
        data = current if m == month else state_for(states, m)[0]
        if employed(data, m):
            rest += monthly_wage(data)
        m = next_month(m)
    if estimated:
        notes.append(
            "Jahresarbeitslohn: "
            + ", ".join(estimated)
            + " nicht im Lohnjournal gebucht, aus den Stammdaten angenommen."
        )
    notes.append(
        f"Jahresarbeitslohn ohne den sonstigen Bezug abgeleitet: {paid:.2f} € bisher, "
        f"{rest:.2f} € von {month} bis Dezember, {bonus:.2f} € bisherige sonstige Bezüge."
    )
    return paid + rest + bonus, bonus, notes


def booked_annual_values(belege: Path, month: str) -> dict | None:
    """Annual values of the sonstiger Bezug in the latest protocol of a booked month."""
    files = sorted(
        belege.glob(f"{month}_*angaben.yaml"),
        key=lambda f: int(f.name.split("korrektur-")[1].split("_")[0]) if "korrektur-" in f.name else 1,
    )
    for f in reversed(files):
        sb = ((yaml.safe_load(f.read_text()) or {}).get("angaben") or {}).get("sonstiger_bezug")
        if isinstance(sb, dict) and "jahresarbeitslohn" in sb:
            keys = ("jahresarbeitslohn", "bisherige_sonstige_bezuege")
            return {"werte": {k: Decimal(str(sb[k])) for k in keys if k in sb}, "datei": f.name}
    return None


def default_belege(angaben: Path, month: str) -> Path:
    return angaben.parent / "belege" / month[:4]


def resolve(
    month_file: Path, belege: Path | None = None, check_booked: bool = True
) -> Resolved:
    """Flat input for the month in month_file, merged with stammdaten.yaml beside it."""
    raw = yaml.safe_load(month_file.read_text()) or {}
    if not isinstance(raw, dict):
        raise AngabenError(f"{month_file.name}: keine Angaben")
    raw = raw.get("abrechnung", raw)
    stamm = month_file.parent / STAMMDATEN
    if not ALLOW_OLD_LAYOUT and lohnakte.is_old_akte(month_file.parent.parent):
        raise AngabenError(lohnakte.OLD_AKTE_HINT)
    if month_file.name == STAMMDATEN or not stamm.exists():
        return Resolved(raw, {k: month_file.name for k in raw}, flat=True)
    if "monate" in raw or "monat" not in raw:
        raise AngabenError(
            f"{month_file.name}: neben stammdaten.yaml hat jede Monatsdatei genau einen 'monat'"
        )
    month = month_str(raw["monat"], month_file.name)
    misplaced = [
        k for k in raw if k not in MONTH_KEYS and (k in KNOWN_FIELDS or k == "fall")
    ]
    if misplaced:
        raise AngabenError(
            f"{month_file.name}: {', '.join(misplaced)} gehört in stammdaten.yaml "
            "oder, wenn es nur in diesem Monat gilt, unter 'abweichend'"
        )
    abweichend = raw.get("abweichend") or {}
    if not isinstance(abweichend, dict):
        raise AngabenError(f"{month_file.name}: 'abweichend' muss eine Gruppe sein")
    states = load_combined(month_file.parent)
    data, origin = state_for(states, month)
    derive_case(data, origin, month_file.parent, month)
    overlay(data, origin, abweichend, f"{month_file.name}, abweichend")
    rest = {k: v for k, v in raw.items() if k not in ("abweichend", "jahresabschluss", "tantieme_verzicht")}
    overlay(data, origin, rest, month_file.name)
    notes: list[str] = []
    if not employed(data, month):
        raise AngabenError(
            f"{month_file.name}: der Monat liegt vor arbeitnehmer.eintritt oder nach austritt"
        )
    closed = closings(month_file.parent, month)
    belege = belege or default_belege(month_file.parent, month)
    tantieme_from_closing(data, origin, closed, month, belege)
    if "elstam_abruf" not in raw:
        found = latest_elstam(month_file.parent, month)
        if found:
            data["elstam_abruf"] = found[0]
            origin["elstam_abruf"] = f"{found[1]}.yaml"
    journal = lk.read(belege / f"lohnjournal-{month[:4]}.csv")
    sb = data.get("sonstiger_bezug")
    kept = booked_annual_values(belege, month) if lk.last_count(journal, month) else None
    if isinstance(sb, dict) and "jahresarbeitslohn" not in sb and kept:
        # R 39b.6: what was expected when paid counts, later states do not change it
        sb = {**sb, **kept["werte"]}
        for k in kept["werte"]:
            origin[f"sonstiger_bezug.{k}"] = f"aus der Buchung, {kept['datei']}"
        data["sonstiger_bezug"] = sb
    elif isinstance(sb, dict) and "jahresarbeitslohn" not in sb:
        annual, bonus, why = annual_values(states, month, data, journal)
        sb = dict(sb)
        sb["jahresarbeitslohn"] = annual
        origin["sonstiger_bezug.jahresarbeitslohn"] = (
            "abgeleitet aus Lohnjournal und Stammdaten"
        )
        if "bisherige_sonstige_bezuege" not in sb:
            sb["bisherige_sonstige_bezuege"] = bonus
            origin["sonstiger_bezug.bisherige_sonstige_bezuege"] = (
                "abgeleitet aus dem Lohnjournal"
            )
        data["sonstiger_bezug"] = sb
        notes += why
    stale: list[str] = []
    if check_booked:
        # December of the year before can be stale too (correction across the year)
        before = lk.read(lk.year_file(belege, "lohnjournal", str(int(month[:4]) - 1)))
        stale = stale_months(month_file.parent, before + journal, month)
        if stale:
            stale_note = (
                f"Gebuchte Monate passen nicht mehr zu den Angaben ({', '.join(stale)}): "
                "Lohn oder Lohnsteuer ergeben heute einen anderen Betrag als im Lohnjournal. "
                "Hat sich ein Stand rückwirkend geändert, mit lohnbelege.py --korrektur nachrechnen."
            )
            notes.append(stale_note)
    since = master_since(states, month)
    elstam_from = str(origin.get("elstam_abruf", ""))[:7]
    if elstam_from[:4].isdigit() and elstam_from > since:
        since = elstam_from  # a new ELStAM retrieval is a change of master data (DLS)
    changes, reminders = change_report(month_file, raw, states, data, journal, closed, belege)
    retro: list[str] = []
    if check_booked and stale:
        _, retro = retro_fields(month_file.parent, stale)
        changes.append(
            f"Rückwirkend geändert für gebuchte Monate ({', '.join(stale)}): "
            f"{', '.join(retro) or 'Felder unbekannt'}. {stale_note}"
        )
    elif check_booked and journal:
        booked = sorted({f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in journal} - {month})
        touched, retro = retro_fields(month_file.parent, [m for m in booked if m < month])
        if retro:
            changes.append(
                f"Rückwirkend geändert für gebuchte Monate ({', '.join(touched)}): {', '.join(retro)}. "
                "Die gebuchten Beträge ändern sich dadurch nicht, eine Korrektur ist nicht nötig. "
                "Im Lohnkonto und im DLS-Export erscheint der neue Stand mit der nächsten Buchung."
            )
    gap_fields = list(retro)
    akte = lohnakte.lohnakte_of(month_file.parent)
    if akte is not None:
        now, before = active_persons(akte, month), active_persons(akte, previous_month(month))
        if len(now) != len(before) and (len(now) > 1) != (len(before) > 1) and before:
            changes.append(
                f"Zahl der Personen mit Lohn in der Lohnakte geändert ({len(before)} auf {len(now)}): "
                f"fall.weitere_beschaeftigte ist jetzt {data['fall']['weitere_beschaeftigte']}"
            )
            gap_fields.append("fall.weitere_beschaeftigte")
    changes += gap_notes(data, states, month, gap_fields, bool(changes))
    return Resolved(data, origin, notes, since, changes=changes, reminders=reminders)


# Keys of a month that are not master data; ignored when comparing a booking with today.
NOT_MASTER = {
    "monat", "zahltag", "elstam_abruf", "sonstiger_bezug", "jahresabschluss",
    "tantieme_verzicht", "notizen",
}


# Derived from the case file (Entscheidung 0014); a booking before the Lohnakte may lack it.
DERIVED = {"fall.weitere_beschaeftigte"}


def retro_fields(angaben: Path, stale: list[str]) -> tuple[list[str], list[str]]:
    """Months and fields whose value at booking (protocol beside the slips) differs from today."""
    fields: set[str] = set()
    touched: list[str] = []
    for m in stale:
        folder = default_belege(angaben, m)
        files = sorted(
            folder.glob(f"{m}_*angaben.yaml"),
            key=lambda f: int(f.name.split("korrektur-")[1].split("_")[0]) if "korrektur-" in f.name else 1,
        )
        if not files or not (angaben / f"{m}.yaml").exists():
            continue
        old = (yaml.safe_load(files[-1].read_text()) or {}).get("angaben") or {}
        try:
            new = plain(resolve(angaben / f"{m}.yaml", check_booked=False).data)
        except InputError:
            continue
        a, b = flat_fields(old), flat_fields(new)
        diff = {
            k for k in a.keys() | b.keys()
            if k.split(".")[0] not in NOT_MASTER and k not in DERIVED
            and same(a.get(k)) != same(b.get(k))
        }
        if diff:
            touched.append(m)
            fields |= diff
    return touched, sorted(fields)


def gap_notes(data: dict, states: list[dict], month: str, retro: list[str], changed: bool) -> list[str]:
    """Gaps of the module (luecken.md) that apply, named in months with a change."""
    if not changed:
        return []
    from pruefen import eval_node3, module_cached

    module = module_cached(DEFAULT_MODULE)
    answers = rule_answers(data)
    prev = previous_month(month)
    first = not any(s["ab"] <= prev for s in states)
    now_fields = set(retro)
    if not first:
        before = flat_fields(state_for(states, prev)[0])
        after = flat_fields(state_for(states, month)[0])
        now_fields |= {k for k in before.keys() | after.keys() if same(before.get(k)) != same(after.get(k))}
    names = {k.split(".")[-1] for k in now_fields}
    out = []
    for lid, gap in module.blocks["luecke"].items():
        wann = gap.get("wann")
        if wann in (None, "immer"):
            continue
        if eval_node3(wann, lambda n: answers.get(n)) is not True:
            continue
        if first or any(n in str(wann) for n in names):
            out.append(f"Lücke {lid} trifft zu, siehe luecken.md.")
    if "bruttolohn_monat" in retro:
        out.append(
            "Gehalt rückwirkend geändert: Beim beherrschenden Gesellschafter-Geschäftsführer "
            "muss die Erhöhung vorher vereinbart sein (Lücke rueckwirkende-verguetung). "
            "Nachzahlungen im Jahr werden den Monaten zugerechnet (Regel nachzahlung_im_jahr)."
        )
    return out


def tantieme_from_closing(
    data: dict, origin: dict, closed: dict, month: str, belege: Path | None = None
) -> None:
    """Fill a Tantieme in the month file from the recorded closing.

    `sonstiger_bezug: tantieme`, or a sonstiger_bezug without betrag, takes
    amount and label from the closing that falls due in this month, or from
    the latest closing with a Tantieme if no due month is known.
    """
    sb = data.get("sonstiger_bezug")
    if sb is None or (isinstance(sb, dict) and "betrag" in sb):
        return
    if sb != "tantieme" and not (
        isinstance(sb, dict) and str(sb.get("bezeichnung", "Tantieme")).startswith("Tantieme")
    ):
        raise AngabenError(
            "sonstiger_bezug braucht bezeichnung und betrag. Nur eine Tantieme "
            "(sonstiger_bezug: tantieme) übernimmt den Betrag aus dem Jahresabschluss."
        )
    candidates = [
        e
        for _, e in sorted(closed.items())
        if Decimal(str(e["tantieme"])) > 0 and not tantieme_booked(e, belege, month)
    ]
    if isinstance(sb, dict) and sb.get("bezeichnung"):
        candidates = [e for e in candidates if tantieme_label(e) == sb["bezeichnung"]]
    due_here = [e for e in candidates if tantieme_due(e, data) == month]
    event = (due_here or candidates[-1:] or [None])[-1]
    if event is None:
        raise AngabenError(
            "sonstiger_bezug ohne betrag: kein festgestellter Jahresabschluss mit noch nicht "
            "abgerechneter Tantieme eingetragen"
        )
    filled = dict(sb) if isinstance(sb, dict) else {}
    filled.setdefault("bezeichnung", tantieme_label(event))
    filled["betrag"] = event["tantieme"]
    data["sonstiger_bezug"] = filled
    origin["sonstiger_bezug.betrag"] = f"jahresabschluss {event['jahr']} in {event['datei']}"


def tantieme_changes(
    month: str, raw: dict, data: dict, closed: dict, belege: Path
) -> list[str]:
    """Tantieme checks against closings the person recorded (entscheidungen/0011)."""
    out: list[str] = []
    fall = data.get("fall") or {}
    event = raw.get("jahresabschluss")
    if isinstance(event, dict):
        due = tantieme_due(event, data)
        if Decimal(str(event["tantieme"])) > 0 and not shown(event):
            out.append(
                f"Jahresabschluss {event['jahr']} festgestellt, Tantieme laut Vertrag nicht ausgewiesen: "
                "kein Zufluss bei Fälligkeit, erst mit der Zahlung oder einem Verzicht (Regel tantieme_zufluss). "
                "Die Vereinbarung ist bei der Körperschaftsteuer gefährdet, mit einer Beratung klären "
                "(Lücke tantieme-koerperschaftsteuer)."
            )
        elif Decimal(str(event["tantieme"])) > 0:
            out.append(
                f"Jahresabschluss {event['jahr']} festgestellt, mit Tantieme: "
                + (f"fällig {due}." if due else "Fälligkeit unbekannt, fall.tantieme_faelligkeit_monate eintragen.")
            )
        else:
            out.append(f"Jahresabschluss {event['jahr']} festgestellt, ohne Tantieme.")
    waiver = raw.get("tantieme_verzicht")
    if isinstance(waiver, dict):
        year = int(waiver["jahr"])
        if year >= int(str(waiver["am"])[:4]):
            out.append(
                f"Verzicht auf die Tantieme {year} vor Ende des Geschäftsjahres: vermutlich kein Zufluss, "
                "nichts abgerechnet. Belegt ist das nicht (Lücke tantieme-verzicht), mit einer Beratung klären."
            )
        elif year not in closed or str(closed[year]["festgestellt"]) > str(waiver["am"]):
            out.append(
                f"Verzicht auf die Tantieme {year} nach Ende des Geschäftsjahres, aber vor der Feststellung: "
                "der Anspruch ist entstanden, ein Verzicht gilt dann als Zufluss (Lücke tantieme-verzicht). "
                "Der Betrag steht erst mit der Feststellung fest. Nichts abgerechnet, mit einer Beratung klären."
            )
    for year, ev in sorted(closed.items()):
        if Decimal(str(ev["tantieme"])) <= 0:
            continue
        if tantieme_booked(ev, belege):
            continue
        here = data.get("sonstiger_bezug")
        if isinstance(here, dict) and here.get("bezeichnung") == tantieme_label(ev) and not shown(ev):
            out.append(
                f"Tantieme {year} war im Abschluss nicht ausgewiesen und fließt mit dieser Zahlung zu. "
                "Vor der Anmeldung mit einer Beratung klären (Lücke tantieme-koerperschaftsteuer)."
            )
            continue
        due = tantieme_due(ev, data)
        if due is None or due > month:
            continue
        if isinstance(here, dict) and here.get("bezeichnung") == tantieme_label(ev):
            if due == month and str(ev.get("verzicht", ""))[:7] == month:
                out.append(
                    f"Verzicht auf die festgestellte Tantieme {year} am {ev['verzicht']}: "
                    "Zufluss in diesem Monat, als sonstiger Bezug abgerechnet (Regel tantieme_zufluss)."
                )
            continue
        if due == month and str(ev.get("verzicht", ""))[:7] == month:
            out.append(
                f"Verzicht auf die festgestellte Tantieme {year} am {ev['verzicht']}: Zufluss in diesem Monat "
                "(Regel tantieme_zufluss), sonstiger_bezug fehlt (sonstiger_bezug: tantieme übernimmt den Betrag)."
            )
        elif due == month:
            out.append(
                f"Tantieme {year} ist laut Feststellung in diesem Monat fällig, "
                "sonstiger_bezug fehlt (sonstiger_bezug: tantieme übernimmt den Betrag). "
                "Kann die Gesellschaft sie nicht zahlen, nicht buchen und eine Beratung fragen "
                "(Lücke tantieme-zahlungsunfaehig)."
            )
        elif due < month:
            out.append(
                f"Tantieme {year} war {due} fällig und ist nicht abgerechnet. "
                "Mit der Person klären, die Abrechnung im Fälligkeitsmonat nachholen (--korrektur)."
            )
    if month.endswith("-12") and fall.get("tantieme") == "ja":
        previous = int(month[:4]) - 1
        if previous not in closed:
            out.append(
                f"Tantieme laut Vertrag, aber kein festgestellter Jahresabschluss {previous} eingetragen. "
                "Er muss bei einer kleinen Gesellschaft bis Ende November festgestellt sein "
                "(Regel tantieme_jahresablauf). Feststellung mit Tantieme, auch 0, als "
                "jahresabschluss in der Monatsdatei eintragen."
            )
    return out


def same(value):
    """Comparable form: 0.5, "0.5" and Decimal("0.50") are equal, dates compare as text."""
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, date):
        return value.isoformat()
    try:
        return Decimal(str(value)).normalize()
    except ArithmeticError:
        return str(value).strip()


def flat_fields(data: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in data.items():
        if k in STATE_META:
            continue
        if isinstance(v, dict):
            out.update(flat_fields(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def change_report(
    month_file: Path,
    raw: dict,
    states: list[dict],
    data: dict,
    journal: list[dict],
    closed: dict | None = None,
    belege: Path | None = None,
    module_dir: Path = DEFAULT_MODULE,
) -> tuple[list[str], list[str]]:
    """Changes against the previous month and reminders, without amounts."""
    month = str(raw["monat"])
    prev = previous_month(month)
    changes: list[str] = []
    if not any(s["ab"] <= prev for s in states):
        changes.append(f"Erster Abrechnungsmonat mit diesen Stammdaten ({month}).")
        if not month.endswith("-01"):
            changes.append(
                "Beginn mitten im Jahr. Hat in diesem Jahr schon jemand anderes deinen Lohn bei dieser "
                "Gesellschaft abgerechnet (Steuerbüro, Lohnprogramm, Wechsel aus der Sozialversicherung), "
                "übernimmt das Modul erst zum 1. Januar (Lücke uebernahme-im-jahr)."
            )
    else:
        before = flat_fields(state_for(states, prev)[0])
        now = flat_fields(state_for(states, month)[0])
        changed = sorted(k for k in before.keys() | now.keys() if same(before.get(k)) != same(now.get(k)))
        if changed:
            changes.append(f"Neuer Stand ab {month}: {', '.join(changed)}.")
    if raw.get("abweichend"):
        changes.append(
            f"Nur in diesem Monat abweichend: {', '.join(sorted(flat_fields(raw['abweichend'])))}."
        )
    prev_file = month_file.parent / f"{prev}.yaml"
    if prev_file.exists():
        prev_raw = yaml.safe_load(prev_file.read_text()) or {}
        if prev_raw.get("abweichend"):
            changes.append(
                "Abweichung aus "
                f"{prev} gilt nicht mehr: {', '.join(sorted(flat_fields(prev_raw['abweichend'])))}."
            )
    if raw.get("elstam_abruf"):
        changes.append("Neuer ELStAM-Abruf in diesem Monat: Merkmale gegen die Stammdaten prüfen.")
    if raw.get("sonstiger_bezug"):
        changes.append("Sonstiger Bezug in diesem Monat (Tantieme oder Einmalzahlung).")
    first = not any(st["ab"] <= prev for st in states)
    if month.endswith("-01") or first:
        year = int(month[:4])
        entry = PAP_FOR_YEAR.get(year)
        pap = (
            f"Programmablaufplan {entry[0].__name__.removeprefix('Lohnsteuer').replace('Juni', ' ab Juni').replace('Korrigiert', ' korrigiert')}"
            if entry
            else "kein Programmablaufplan"
        )
        if entry and entry[1]:
            pap += ", vorläufig"
        changes.append(f"Kalenderjahr {year}: {pap}. Anmeldezeitraum und Unterlagen des Jahres prüfen.")
    if belege is not None:
        changes += tantieme_changes(month, raw, data, closed or {}, belege)
    return changes, reminders_for(month, data, journal, raw, module_dir)


def reminders_for(
    month: str, data: dict, journal: list[dict], raw: dict, module_dir: Path
) -> list[str]:
    from pruefen import eval_node3, module_cached

    module = module_cached(module_dir)
    answers = rule_answers(data)
    groups = {"alle"}
    if data.get("fall"):
        boss = module.state("beherrschend", answers) if "beherrschend" in module.rules else None
        if boss is True:
            groups.add("ggf")
        elif boss is False:
            groups.add("beschaeftigte")
    out = []
    for did, doc in module.blocks["unterlage"].items():
        if doc.get("gilt_fuer") not in groups:
            continue
        due = doc.get("takt") == "monatlich" or (
            doc.get("takt") == "jaehrlich" and doc.get("faellig_monat") == int(month[5:])
        )
        if not due:
            continue
        condition = doc.get("nur_wenn")
        if condition is not None:
            if eval_node3(condition, lambda n: answers.get(n)) is False:
                continue
        out.append(f"Unterlage {did}: {doc['was']}")
    return out


def summary(r: Resolved) -> str:
    """Changes and reminders for the agent, without amounts."""
    lines = ["Änderungen gegenüber dem Vormonat:"]
    lines += [f"- {c}" for c in r.changes] or ["- keine"]
    if r.reminders:
        lines += ["", "Diesen Monat prüfen:"] + [f"- {x}" for x in r.reminders]
    return "\n".join(lines) + "\n"


def settled_year(folder: Path, month: str, data: dict) -> bool:
    """True if a past month is covered by a correction of its whole year
    (lohnbelege.py, § 41c Abs. 3) that was computed from the same input."""
    protocols = sorted(
        default_belege(folder, month).glob(f"{month[:4]}_jahreskorrektur-*_angaben.yaml"),
        key=lambda f: int(f.name.split("-")[1].split("_")[0]),
    )
    if not protocols:
        return False
    snapshot = yaml.safe_load(protocols[-1].read_text()) or {}
    return (snapshot.get("monate") or {}).get(month) == plain(data)


def stale_months(folder: Path, journal: list[dict], month: str) -> list[str]:
    """Booked months before month whose wage or taxes differ when computed again.

    Compares gross wage, wage tax, solidarity surcharge and church tax: a late
    child allowance changes only the last two.
    """
    from lohnsteuer import compute_month

    booked_months = sorted(
        {f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in journal} - {month}
    )
    stale = []
    for m in (x for x in booked_months if x < month):
        f = folder / f"{m}.yaml"
        if not f.exists():
            continue
        try:
            try:
                data = resolve(f, check_booked=False).data
            except AngabenError:
                # booked before the switch to stammdaten.yaml: recompute as it was
                data = yaml.safe_load(f.read_text()) or {}
                if "monat" not in data and "monate" not in data:
                    raise
            result = compute_month(data, m)
        except InputError:
            stale.append(m)
            continue
        if m[:4] < month[:4] and settled_year(folder, m, data):
            continue
        booked = lk.booked(journal, m)
        zero = Decimal("0")
        gross = Decimal(str(data.get("bruttolohn_monat", 0) or 0)).quantize(Decimal("0.01"))
        expected = {
            "1000": gross,
            "9000": result.total_wage_tax,
            "9010": result.total_solidarity,
            "kirche": result.total_church_tax,
        }
        got = {k: booked.get(k, zero) for k in ("1000", "9000", "9010")}
        got["kirche"] = booked.get("9020", zero) + booked.get("9021", zero)
        if got != expected:
            stale.append(m)
    return stale


def rule_answers(data: dict) -> dict:
    """Answers for the rules of the module: top-level fields plus the group fall."""
    answers = {k: v for k, v in data.items() if k not in GROUPS}
    answers.update(data.get("fall") or {})
    return answers


def latest_answers(angaben: Path) -> dict:
    """Rule answers of the newest state in angaben/stammdaten.yaml (with the employer's in a Lohnakte)."""
    states = load_combined(angaben)
    month = states[-1]["ab"]
    data, origin = state_for(states, month)
    derive_case(data, origin, angaben, month)
    return rule_answers(data)


def plain(value):
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    return value


def protocol(r: Resolved, month: str) -> str:
    """The merged input with its origin, as kept beside the documents."""
    head = (
        f"# Angaben für {month}, zusammengeführt von werkzeuge/lohnangaben.py "
        "(Entscheidung 0010).\n# Protokoll der Eingabe, nicht bearbeiten. "
        "Geändert wird in angaben/.\n"
    )
    body = {"angaben": plain(r.data), "herkunft": r.origin}
    if not r.flat:
        body["aenderungen"] = r.changes or ["keine"]
        if r.reminders:
            body["erinnerungen"] = r.reminders
    if r.notes:
        body["hinweise"] = r.notes
    return head + yaml.safe_dump(body, allow_unicode=True, sort_keys=False)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    flat = "--flach" in argv
    only_changes = "--aenderungen" in argv
    belege = None
    if "--belege" in argv:
        i = argv.index("--belege")
        if i + 1 >= len(argv):
            print(__doc__)
            return 1
        belege = Path(argv[i + 1])
        args = [a for a in args if a != argv[i + 1]]
    if len(args) != 2:
        print(__doc__)
        return 1
    folder, month = Path(args[0]), args[1]
    try:
        month = month_str(month, "Aufruf")
        month_file = folder / f"{month}.yaml"
        if not month_file.exists():
            raise AngabenError(f"{month_file} fehlt (mindestens monat und zahltag)")
        r = resolve(month_file, belege)
    except (InputError, lk.LedgerError) as exc:
        print(f"Fehler: {exc}")
        return 1
    if only_changes:
        print(summary(r), end="")
    elif flat:
        print(
            yaml.safe_dump(plain(r.data), allow_unicode=True, sort_keys=False), end=""
        )
    else:
        print(protocol(r, month), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
