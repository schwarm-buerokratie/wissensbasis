# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Move a single-person payroll file into the Lohnakte layout (Entscheidung 0014).

Called through akte.py:
  uv run werkzeuge/akte.py umziehen <alte-akte> [<ziel>]
  uv run werkzeuge/akte.py umziehen <alte-akte> [<ziel>] --bestaetigt

Default target: <aktenort>/lohn/<kurzname of the old file>/.

First call: copies, never moves. The old file stays untouched. The new one
is built beside it:
  angaben/stammdaten.yaml   split per state into angaben/arbeitgeber.yaml and
                            personen/<nr>/angaben/stammdaten.yaml
  angaben/JJJJ-MM.yaml      to personen/<nr>/angaben/
  belege/JJJJ/              to personen/<nr>/belege/JJJJ/, the fill-in aids
                            (*_ausfuellhilfe.md) to belege/JJJJ/ of the employer
  belege/unterlagen/        to belege/unterlagen/ of the employer; move what
                            concerns the person by hand (the tool reads no content)
  everything else           (verlauf, verfahrensdokumentation, siegel, dls,
                            notizen) to the same place in the new file
Then it proves that nothing changed: for every booked month the merged input
(stammdaten plus month file, the basis of every calculation) must be equal
field by field, and every copied file byte for byte. On any difference it
deletes the new file again and writes nothing else.

Second call with --bestaetigt, after the person has looked at the new file:
removes the old file. If both lie in the same git repository, removal and
the new file are committed together, so git sees the moves and the history
stays traceable (git log --follow). Afterwards seal the new file:
uv run werkzeuge/akte.py siegeln <ziel>.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import lohnakte  # noqa: E402
import lohnangaben as la  # noqa: E402
import lohnkonto as lk  # noqa: E402
from lohnsteuer import InputError  # noqa: E402

HEAD_EMPLOYER = (
    "# Stände des Arbeitgebers (Entscheidung 0014), beim Umzug am {day} aus angaben/stammdaten.yaml\n"
    "# der alten Akte geteilt. Kommentare der alten Datei stehen dort.\n"
)
HEAD_PERSON = (
    "# Stammdaten der Person {nr} (Entscheidung 0014), beim Umzug am {day} aus angaben/stammdaten.yaml\n"
    "# der alten Akte geteilt. Angaben zur Gesellschaft stehen in angaben/arbeitgeber.yaml.\n"
)


class UmzugError(ValueError):
    pass


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_root(path: Path) -> Path | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return Path(out.stdout.strip()).resolve()


def default_target(old: Path) -> Path:
    sys.path.insert(0, str(Path(__file__).parent))
    from akte import akten_root

    return akten_root()[0] / "lohn" / old.name


def split_states(states: list[dict]) -> tuple[list[dict], list[dict]]:
    emp, per = [], []
    for st in states:
        e, p = lohnakte.split_state(st)
        if e:
            emp.append(e)
        if p:
            per.append(p)
    if not per or set(per[0]) <= {"ab", "beleg"}:
        raise UmzugError("Die Stammdaten enthalten keine Angaben zur Person")
    # the first state of each level must start at the first month
    first = states[0]["ab"]
    if emp and emp[0]["ab"] != first:
        emp[0]["ab"] = first
    return emp, per


def plan(old: Path, new: Path, nr: str) -> list[tuple[Path, Path]]:
    """Pairs (source, target) of every file to copy unchanged."""
    pairs = []
    for src in sorted(old.rglob("*")):
        if not src.is_file() or ".git" in src.relative_to(old).parts:
            continue
        rel = src.relative_to(old)
        parts = rel.parts
        if rel.as_posix() in ("akte.yaml", "angaben/stammdaten.yaml"):
            continue  # rewritten, not copied
        if parts[0] == "angaben":
            dst = new / "personen" / nr / rel
        elif parts[0] == "belege" and len(parts) > 2 and parts[1].isdigit():
            if src.name.endswith("_ausfuellhilfe.md"):
                dst = new / rel
            else:
                dst = new / "personen" / nr / rel
        else:
            dst = new / rel
        pairs.append((src, dst))
    return pairs


def new_akte_yaml(text: str) -> str:
    lines, out = text.splitlines(), []
    stand = "unbekannt"
    for line in lines:
        if line.startswith("modul_stand:"):
            stand = line.split(":", 1)[1].split("#")[0].strip() or stand
    for line in lines:
        if line.startswith("modul:"):
            out += [
                "art: lohnakte                # Entscheidung 0014",
                "module:",
                f"  - {{id: lohnsteuer-anmeldung, stand: {stand}}}",
            ]
        elif line.startswith("modul_stand:"):
            continue
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def booked_months(belege: Path) -> list[str]:
    months = set()
    for f in belege.glob("*/lohnjournal-*.csv"):
        months |= {f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in lk.read(f)}
    return sorted(months)


def months_to_check(old: Path) -> list[str]:
    """Booked months plus every month file, booked or not."""
    files = {
        f.stem for f in (old / "angaben").glob("*.yaml")
        if len(f.stem) == 7 and f.stem[4] == "-" and f.stem.replace("-", "").isdigit()
    }
    return sorted(files | set(booked_months(old / "belege")))


def compare_inputs(old: Path, new: Path, nr: str) -> list[str]:
    problems = []
    months = months_to_check(old)
    la.ALLOW_OLD_LAYOUT = True
    try:
        for m in months:
            src = old / "angaben" / f"{m}.yaml"
            if not src.exists():
                continue
            try:
                a = la.plain(la.resolve(src, check_booked=False).data)
                b = la.plain(
                    la.resolve(
                        new / "personen" / nr / "angaben" / f"{m}.yaml",
                        check_booked=False,
                    ).data
                )
            except InputError as exc:
                problems.append(f"{m}: {exc}")
                continue
            for d in (a, b):
                (d.get("fall") or {}).pop("weitere_beschaeftigte", None)
            if a != b:
                fa, fb = la.flat_fields(a), la.flat_fields(b)
                diff = sorted(
                    k for k in fa.keys() | fb.keys() if fa.get(k) != fb.get(k)
                )
                problems.append(f"{m}: Angaben weichen ab in {', '.join(diff)}")
    finally:
        la.ALLOW_OLD_LAYOUT = False
    return problems


def build(old: Path, new: Path) -> list[str]:
    """Build the new file and prove it; returns a report. Raises UmzugError."""
    if not lohnakte.is_old_akte(old):
        raise UmzugError(
            f"{old} ist keine Akte im alten Aufbau (akte.yaml und angaben/stammdaten.yaml)"
        )
    if new.exists() and any(new.iterdir()):
        raise UmzugError(f"{new} ist nicht leer")
    raw = yaml.safe_load((old / "angaben" / "stammdaten.yaml").read_text()) or {}
    states = raw.get("staende") or []
    if not states:
        raise UmzugError("angaben/stammdaten.yaml hat keine Stände")
    states = sorted(states, key=lambda s: str(s.get("ab")))
    for st in states:
        st["ab"] = la.month_str(st["ab"], "stammdaten.yaml")
    nr = str((states[0].get("arbeitnehmer") or {}).get("personalnummer") or "1")
    if not nr.isdigit():
        raise UmzugError(
            f"Personalnummer {nr!r} ist keine Zahl, bitte in der alten Akte korrigieren"
        )
    emp, per = split_states(states)
    day = dt.date.today().isoformat()
    try:
        pairs = plan(old, new, nr)
        for src, dst in pairs:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        (new / "akte.yaml").write_text(new_akte_yaml((old / "akte.yaml").read_text()))
        (new / "angaben").mkdir(parents=True, exist_ok=True)
        (new / "angaben" / lohnakte.EMPLOYER_FILE).write_text(
            HEAD_EMPLOYER.format(day=day)
            + yaml.safe_dump({"staende": emp}, allow_unicode=True, sort_keys=False)
        )
        pdir = new / "personen" / nr / "angaben"
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / "stammdaten.yaml").write_text(
            HEAD_PERSON.format(nr=nr, day=day)
            + yaml.safe_dump({"staende": per}, allow_unicode=True, sort_keys=False)
        )
        (new / "personen" / "vergeben.txt").write_text(f"{nr}\n")
        problems = [
            f"{src.relative_to(old)}: Kopie weicht ab"
            for src, dst in pairs
            if sha(src) != sha(dst)
        ]
        problems += compare_inputs(old, new, nr)
        if problems:
            raise UmzugError(
                "Umzug abgebrochen, nichts geändert:\n"
                + "\n".join(f"- {p}" for p in problems)
            )
    except Exception:
        shutil.rmtree(new, ignore_errors=True)
        raise
    unterlagen = [
        p for p in pairs if p[0].relative_to(old).parts[:2] == ("belege", "unterlagen")
    ]
    months = months_to_check(old)
    booked = booked_months(old / "belege")
    report = [
        f"Neue Lohnakte: {new}",
        f"Person {nr}: {len(per)} Stände, Arbeitgeber: {len(emp)} Stände",
        f"Kopiert: {len(pairs)} Dateien, alle byteweise gleich",
        f"Monate geprüft: {len(months)}, davon gebucht {len(booked)}, Angaben überall gleich",
    ]
    if unterlagen:
        report.append(
            f"{len(unterlagen)} Unterlagen liegen jetzt bei der Gesellschaft (belege/unterlagen/). "
            f"Was die Person betrifft (Vertrag, ELStAM, Mitteilungen der Versicherung), bitte nach "
            f"personen/{nr}/belege/unterlagen/ verschieben."
        )
    return report


def confirm(old: Path, new: Path) -> list[str]:
    if not (new / "angaben" / lohnakte.EMPLOYER_FILE).exists():
        raise UmzugError(
            f"{new} ist noch keine Lohnakte. Erst ohne --bestaetigt umziehen."
        )
    if not lohnakte.is_old_akte(old):
        raise UmzugError(f"{old} ist keine Akte im alten Aufbau mehr")
    root_old, root_new = git_root(old), git_root(new)
    day = dt.date.today().isoformat()
    with (new / "verlauf.md").open("a") as f:
        f.write(
            f"\n## {day}\n\nUmzug in die Lohnakte (Entscheidung 0014) aus `{old.name}`. "
            "Angaben aller gebuchten Monate und alle kopierten Dateien vor dem Umzug geprüft. "
            "Danach neu siegeln: `uv run werkzeuge/akte.py siegeln <akte>`.\n"
        )
    if root_old and root_old == root_new:
        rel_old, rel_new = (
            old.resolve().relative_to(root_old),
            new.resolve().relative_to(root_old),
        )
        subprocess.run(
            ["git", "-C", str(root_old), "rm", "-r", "-q", "--", str(rel_old)],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(root_old), "add", "--", str(rel_new)], check=True
        )
        subprocess.run(
            [
                "git",
                "-C",
                str(root_old),
                "commit",
                "-q",
                "-m",
                f"Umzug {rel_old} nach {rel_new} (Entscheidung 0014)",
            ],
            check=True,
        )
        if old.exists():
            shutil.rmtree(old)  # untracked leftovers such as notizen/
        return [
            f"Alte Akte entfernt und Umzug committet in {root_old}.",
            f"Jetzt siegeln: uv run werkzeuge/akte.py siegeln {new}",
        ]
    shutil.rmtree(old)
    msg = [f"Alte Akte entfernt: {old}"]
    if root_new:
        msg.append(
            f"Die neue Akte in {root_new} committen, dann siegeln: uv run werkzeuge/akte.py siegeln {new}"
        )
    else:
        msg.append(f"Jetzt siegeln: uv run werkzeuge/akte.py siegeln {new}")
    return msg


def main(argv: list[str]) -> int:
    confirmed = "--bestaetigt" in argv
    args = [a for a in argv if a != "--bestaetigt"]
    if not 1 <= len(args) <= 2:
        print(__doc__)
        return 2
    old = Path(args[0]).expanduser().resolve()
    new = (
        Path(args[1]).expanduser().resolve() if len(args) == 2 else default_target(old)
    )
    try:
        lines = confirm(old, new) if confirmed else build(old, new)
    except (
        UmzugError,
        InputError,
        lk.LedgerError,
        subprocess.CalledProcessError,
    ) as exc:
        print(f"Fehler: {exc}")
        return 1
    print("\n".join(lines))
    if not confirmed:
        print(
            "Die alte Akte ist unverändert. Neue Akte ansehen, dann mit --bestaetigt "
            "den Umzug abschließen (entfernt die alte Akte)."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
