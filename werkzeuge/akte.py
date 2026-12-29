# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Manage case files (Fallakten) outside the repository.

Usage:
  uv run werkzeuge/akte.py ort                          show where case files live
  uv run werkzeuge/akte.py ort <ordner>                 set that place for this computer
  uv run werkzeuge/akte.py liste                        list case files with status and next deadline
  uv run werkzeuge/akte.py neu <modul-id> <kurzname>    create <ort>/<modul-id>/<kurzname>/
  uv run werkzeuge/akte.py neu <modul-id> <pfad>        create at an explicit path (contains a /)
  uv run werkzeuge/akte.py neu lohn <kurzname>          payroll file of an employer, <ort>/lohn/<kurzname>/
                                                        (Entscheidung 0014, template vorlagen/lohnakte)
  uv run werkzeuge/akte.py person <akte>                add a person with the next free Personalnummer
  uv run werkzeuge/akte.py umziehen <alte-akte> [<ziel>] [--bestaetigt]
                                                        move a single-person payroll file into a Lohnakte,
                                                        details in werkzeuge/lohnakte_umzug.py
  uv run werkzeuge/akte.py siegeln <akte>               seal belege/ and verfahrensdokumentation.md
  uv run werkzeuge/akte.py sichern <akte> [--ziel <n>]  seal, bundle, encrypt, time stamp, copy to targets
  uv run werkzeuge/akte.py pruefen <akte>               check seals, journal chains, time stamps, git
  uv run werkzeuge/akte.py wiederherstellen <akte> --schluessel <age-datei>
                                                        fetch, decrypt and verify the last bundle
  Details to these four: werkzeuge/akte_sichern.py, Entscheidung 0005

Where case files live, first match wins:
  1. environment variable SCHWARM_AKTEN
  2. ~/.config/schwarm-buerokratie/akten  (one line with the path, written by "ort <ordner>")
  3. ../akten next to this repository (recommended default)

Case files never live inside this repository. Format:
entscheidungen/0003-modul-und-fallakte.md
"""

from __future__ import annotations

import datetime as dt
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG = Path.home() / ".config" / "schwarm-buerokratie" / "akten"


def akten_root() -> tuple[Path, str]:
    if os.environ.get("SCHWARM_AKTEN"):
        return Path(
            os.environ["SCHWARM_AKTEN"]
        ).expanduser().resolve(), "Umgebungsvariable SCHWARM_AKTEN"
    if CONFIG.exists() and CONFIG.read_text().strip():
        return Path(CONFIG.read_text().strip()).expanduser().resolve(), str(CONFIG)
    return (REPO_ROOT.parent / "akten").resolve(), "Standard: neben dem Repository"


def inside_repo(path: Path) -> bool:
    return path == REPO_ROOT or REPO_ROOT in path.parents


def module_commit() -> str:
    # a released package has a version instead of a git history
    if (REPO_ROOT / "VERSION").exists():
        return (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    try:
        out = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unbekannt"


def cmd_ort(argv: list[str]) -> int:
    if argv:
        target = Path(argv[0]).expanduser().resolve()
        if inside_repo(target):
            print("Fehler: Die Akten dürfen nicht im öffentlichen Repository liegen.")
            return 1
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(f"{target}\n")
        print(f"Aktenort für diesen Rechner gesetzt: {target}")
        return 0
    root, source = akten_root()
    print(f"{root}  ({source}{', existiert noch nicht' if not root.exists() else ''})")
    return 0


def read_meta(akte_yaml: Path) -> dict[str, str]:
    meta = {}
    for line in akte_yaml.read_text().splitlines():
        m = re.match(r"^(\w+):\s*([^#]*?)\s*(#.*)?$", line)
        if m:
            meta[m.group(1)] = m.group(2)
    return meta


def cmd_liste() -> int:
    root, _ = akten_root()
    files = sorted(root.glob("*/*/akte.yaml")) if root.exists() else []
    if not files:
        print(f"Keine Akten unter {root}")
        return 0
    print("| Akte | Status | Nächste Frist |\n|---|---|---|")
    for f in files:
        meta = read_meta(f)
        rel = f.parent.relative_to(root)
        persons = [p for p in (f.parent / "personen").glob("*") if p.is_dir() and p.name.isdigit()]
        if persons:
            rel = f"{rel} ({len(persons)} Person{'en' if len(persons) != 1 else ''})"
        print(
            f"| {rel} | {meta.get('status', '?')} | {meta.get('naechste_frist', '') or '-'} |"
        )
    return 0


# Modules whose case file is the employer's Lohnakte (Entscheidung 0014).
LOHN_MODULES = {"lohnsteuer-anmeldung", "sozialabgaben", "unfallversicherung"}
LOHN_TEMPLATE = REPO_ROOT / "vorlagen" / "lohnakte"


def cmd_neu(module_id: str, where: str) -> int:
    if module_id in LOHN_MODULES:
        print(
            f"Fehler: Das Modul '{module_id}' arbeitet in der Lohnakte des Arbeitgebers "
            f"(Entscheidung 0014). Anlegen mit: uv run werkzeuge/akte.py neu lohn {where}"
        )
        return 1
    template = LOHN_TEMPLATE if module_id == "lohn" else REPO_ROOT / "module" / module_id / "akte-vorlage"
    if not template.is_dir():
        print(f"Fehler: Modul '{module_id}' hat keine akte-vorlage/")
        return 1
    if "/" in where:
        target = Path(where).expanduser().resolve()
    else:
        target = akten_root()[0] / module_id / where
    if inside_repo(target):
        print("Fehler: Die Fallakte darf nicht im öffentlichen Repository liegen.")
        return 1
    if target.exists() and any(target.iterdir()):
        print(f"Fehler: {target} ist nicht leer. Bestehende Akte weiterverwenden.")
        return 1
    shutil.copytree(
        template,
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("_vorlage") if module_id == "lohn" else None,
    )
    values = {
        "{modul}": module_id,
        "{stand}": module_commit(),
        "{angelegt}": dt.date.today().isoformat(),
        "{kurzname}": target.name,
    }
    for path in target.rglob("*"):
        if path.is_file() and path.suffix in {".yaml", ".md"}:
            text = path.read_text()
            for key, value in values.items():
                text = text.replace(key, value)
            path.write_text(text)
    print(f"Fallakte angelegt: {target}")
    if module_id == "lohn":
        print(f"Erste Person anlegen: uv run werkzeuge/akte.py person {target}")
    return 0


def cmd_person(where: str) -> int:
    """Add personen/<nr>/ from the template; numbers are never reused."""
    akte = Path(where).expanduser().resolve()
    if not (akte / "angaben" / "arbeitgeber.yaml").exists():
        print(f"Fehler: {akte} ist keine Lohnakte (angaben/arbeitgeber.yaml fehlt)")
        return 1
    base = akte / "personen"
    used = [int(p.name) for p in base.glob("*") if p.is_dir() and p.name.isdigit()] if base.is_dir() else []
    # personen/vergeben.txt lists every number given out, so a number is never reused
    taken = set(used)
    log = base / "vergeben.txt"
    if log.exists():
        taken |= {int(x) for x in log.read_text().split() if x.isdigit()}
    nr = str(max(taken, default=0) + 1)
    target = base / nr
    shutil.copytree(LOHN_TEMPLATE / "personen" / "_vorlage", target)
    for path in target.rglob("*"):
        if path.is_file() and path.suffix in {".yaml", ".md"}:
            path.write_text(path.read_text().replace("{personalnummer}", nr))
    with log.open("a") as f:
        f.write(f"{nr}\n")
    print(f"Person angelegt: {target}  (Personalnummer {nr})")
    print(f"Stammdaten ausfüllen: {target / 'angaben' / 'stammdaten.yaml'}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["ort"]:
        return cmd_ort(argv[1:])
    if argv[:1] == ["liste"]:
        return cmd_liste()
    if len(argv) == 3 and argv[0] == "neu":
        return cmd_neu(argv[1], argv[2])
    if len(argv) == 2 and argv[0] == "person":
        return cmd_person(argv[1])
    if argv[:1] == ["umziehen"]:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import lohnakte_umzug

        return lohnakte_umzug.main(argv[1:])
    if argv[:1] and argv[0] in {"siegeln", "sichern", "pruefen", "wiederherstellen"}:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import akte_sichern

        return akte_sichern.main(argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
