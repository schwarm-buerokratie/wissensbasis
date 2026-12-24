# /// script
# requires-python = ">=3.11"
# ///
"""Create a case file (Fallakte) for a module, outside the repository.

Usage:
  uv run werkzeuge/akte.py neu <modul-id> <ordner> [--kurzname NAME]

Copies module/<modul-id>/akte-vorlage/ to <ordner> and fills in module id,
module commit and date. Refuses to write inside this repository or into a
non-empty folder. Format: entscheidungen/0003-modul-und-fallakte.md
"""

from __future__ import annotations

import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def module_commit() -> str:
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


def create(module_id: str, target: Path, short_name: str) -> int:
    template = REPO_ROOT / "module" / module_id / "akte-vorlage"
    if not template.is_dir():
        print(f"Fehler: Modul '{module_id}' hat keine akte-vorlage/")
        return 1
    target = target.expanduser().resolve()
    if target == REPO_ROOT or REPO_ROOT in target.parents:
        print("Fehler: Die Fallakte darf nicht im öffentlichen Repository liegen.")
        return 1
    if target.exists() and any(target.iterdir()):
        print(f"Fehler: {target} ist nicht leer. Bestehende Akte weiterverwenden.")
        return 1
    shutil.copytree(template, target, dirs_exist_ok=True)
    values = {
        "{modul}": module_id,
        "{stand}": module_commit(),
        "{angelegt}": dt.date.today().isoformat(),
        "{kurzname}": short_name,
    }
    for path in target.rglob("*"):
        if path.is_file() and path.suffix in {".yaml", ".md"}:
            text = path.read_text()
            for key, value in values.items():
                text = text.replace(key, value)
            path.write_text(text)
    print(f"Fallakte angelegt: {target}")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[0] == "neu":
        short_name = Path(argv[2]).name
        if "--kurzname" in argv:
            short_name = argv[argv.index("--kurzname") + 1]
        return create(argv[1], Path(argv[2]), short_name)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
