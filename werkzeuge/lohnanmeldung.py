# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Fill-in aid of the Lohnsteuer-Anmeldung for all persons of a Lohnakte.

Usage:
  uv run werkzeuge/lohnanmeldung.py <akte> JJJJ-MM      monthly period
  uv run werkzeuge/lohnanmeldung.py <akte> JJJJ-Q1      quarter (Q1 to Q4)
  uv run werkzeuge/lohnanmeldung.py <akte> JJJJ         year

The Anmeldung belongs to the employer (Entscheidung 0014, section 4).
lohnbelege.py books per person and month and calls this step itself; run it
by hand to rebuild an aid. It reads the journals of all persons under
<akte>/personen/*/belege/, takes every booking filed in the period
(corrections from other months and years included), sums per Kennzahl and
tax year and sets Kennzahl 86 to the number of persons with bookings in the
period. The aid lands in <akte>/belege/JJJJ/<zeitraum>_ausfuellhilfe.md.

If a person with a state in force in a month of the period has no booking
for that month, the aid is written as incomplete and the exit code is 1.
Nothing is transmitted.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lohnakte  # noqa: E402
import lohnangaben as la  # noqa: E402
import lohnkonto as lk  # noqa: E402
from lohnsteuer import InputError  # noqa: E402


def parse_period(text: str) -> tuple[int, int]:
    s = str(text).strip().upper()
    if len(s) == 4 and s.isdigit():
        return int(s), 19
    if len(s) == 7 and s[4:6] == "-Q" and s[:4].isdigit() and s[6] in "1234":
        return int(s[:4]), 40 + int(s[6])
    month = la.month_str(s, "Zeitraum")
    return int(month[:4]), int(month[5:])


def months_of(filing: tuple[int, int]) -> list[str]:
    year, code = filing
    if code <= 12:
        nums = [code]
    elif code == 19:
        nums = list(range(1, 13))
    else:
        q = code - 40
        nums = list(range(3 * q - 2, 3 * q + 1))
    return [f"{year}-{m:02d}" for m in nums]


def aid_name(filing: tuple[int, int]) -> str:
    label = lk.period_label(*filing)
    return label.replace(", ", "-").replace(". Quartal", "Q").replace(" (Jahr)", "")


def person_rows(person: Path, filing: tuple[int, int]) -> list[dict]:
    """Journal rows of one person from the year of the filing and the year before."""
    belege = person / "belege"
    rows = []
    for y in (filing[0] - 1, filing[0]):
        rows += lk.read(belege / str(y) / f"lohnjournal-{y}.csv")
    return rows


def filed(rows: list[dict], filing: tuple[int, int]) -> list[dict]:
    return [r for r in rows if (int(r["anm_jahr"]), int(r["anm_ztr"])) == filing]


def employer_data(akte: Path, month: str) -> dict:
    path = Path(akte) / "angaben" / lohnakte.EMPLOYER_FILE
    try:
        data, _ = la.state_for(la.load_employer_states(path), month)
    except InputError:
        return {}
    return data


def booked_months(rows: list[dict]) -> set[str]:
    return {f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in rows if r.get("nr")}


def share_lines(person: Path, filing: tuple[int, int]) -> tuple[list[str], bool, bool]:
    """Notes, draft flag and warning flag from the person's share of this filing."""
    share = person / "belege" / str(filing[0]) / f"{aid_name(filing)}_anteil.md"
    if not share.exists():
        return [], False, False
    text = share.read_text()
    notes = [
        line[len("Hinweis: ") :]
        for line in text.splitlines()
        if line.startswith("Hinweis: ")
    ]
    return notes, "**Entwurf.**" in text, "**Mit Warnungen erstellt**" in text


def write_aid(akte: Path, filing: tuple[int, int]) -> tuple[Path, list[str]]:
    """Write the aid for all persons; returns its path and what is missing."""
    from lohnbelege import fill_aid, fmt  # late import: lohnbelege calls this module

    akte = Path(akte)
    label = lk.period_label(*filing)
    rows_by_person = {
        p.name: person_rows(p, filing) for p in lohnakte.person_dirs(akte)
    }
    problems: list[str] = []
    for m in months_of(filing):
        try:
            active = la.active_persons(akte, m)
        except InputError as exc:
            problems.append(str(exc))
            continue
        for nr in active:
            if m not in booked_months(rows_by_person.get(nr, [])):
                problems.append(f"Personalnummer {nr}: {m} ist nicht gebucht")
    all_rows = [r for rows in rows_by_person.values() for r in rows]
    in_filing = {nr: filed(rows, filing) for nr, rows in rows_by_person.items()}
    persons = sorted((nr for nr, rows in in_filing.items() if rows), key=int)
    notes: list[str] = []
    warned = drafted = False
    for nr in persons:
        n, d, w = share_lines(akte / lohnakte.PERSONS / nr, filing)
        notes += [f"Personalnummer {nr}: {x}" for x in n]
        drafted |= d
        warned |= w
    sums = lk.filed_sums(all_rows, filing)
    years = sorted({r["abr_jahr"] for r in filed(all_rows, filing)})
    by_year = {
        y: lk.filed_sums([r for r in all_rows if r["abr_jahr"] == y], filing)
        for y in years
    }
    text = fill_aid(
        employer_data(akte, months_of(filing)[-1]),
        label,
        sums,
        any(lk.is_amended(rows, filing) for rows in rows_by_person.values()),
        notes,
        "",
        ["siehe Anteil der Person"] if warned else [],
        by_year,
        persons=len(persons),
    )
    head, _, rest = text.partition("\n\n")
    if problems or drafted:
        why = problems + (["mindestens ein Anteil ist ein Entwurf"] if drafted else [])
        head += (
            "\n\n> **Unvollständig.** Noch nicht übertragen, solange hier etwas fehlt:\n"
            + "\n".join(f"> - {x}" for x in why)
        )
    origin = [
        "",
        "## Herkunft",
        "",
        "| Personalnummer | Buchungen im Zeitraum | Lohnsteuer | Letzte Prüfsumme |",
        "|---|---:|---:|---|",
    ]
    for nr in persons:
        s = lk.filed_sums(in_filing[nr], filing)
        last = rows_by_person[nr][-1] if rows_by_person[nr] else {}
        chain = str(last.get("pruefsumme", ""))
        origin.append(
            f"| {nr} | {len(in_filing[nr])} | {fmt(s['9000'])} | {chain[:12]} |"
        )
    origin += [
        "",
        "Erzeugt von werkzeuge/lohnanmeldung.py aus den Lohnjournalen der Personen (Entscheidung 0014).",
    ]
    folder = akte / "belege" / str(filing[0])
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{aid_name(filing)}_ausfuellhilfe.md"
    path.write_text(head + "\n\n" + rest + "\n".join(origin) + "\n")
    return path, problems


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    akte = Path(argv[0])
    if lohnakte.is_old_akte(akte):
        print(f"Fehler: {lohnakte.OLD_AKTE_HINT}")
        return 1
    if not lohnakte.is_lohnakte(akte):
        print(
            f"Fehler: {akte} ist keine Lohnakte (angaben/arbeitgeber.yaml oder personen/ fehlt)"
        )
        return 1
    try:
        path, problems = write_aid(akte, parse_period(argv[1]))
    except (InputError, lk.LedgerError) as exc:
        print(f"Fehler: {exc}")
        return 1
    print(path)
    for p in problems:
        print(f"Fehlt: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
