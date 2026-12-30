# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Build the release files for users: the package, its status file, nothing else.

Usage: uv run werkzeuge/paket_bauen.py <version> <zielordner> [--aenderung TEXT]... [--warnung TEXT]...

Writes schwarm-<version>.zip, status.json and schwarm-skill.zip (the skill folder
for the installation, INSTALLATION.md). Takes only files tracked by git
and leaves out what users do not need. The zip is reproducible: same content,
same checksum. Publishing is a separate, manual step.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
INCLUDE = ("module/", "werkzeuge/", "vorlagen/", "entscheidungen/", "LICENSE", "README.md")
SKIP_PARTS = {"testfaelle", "rechenfaelle", "pruefprotokolle", "tests"}
SKIP_NAMES = {"szenarien.md", "lesefassung.html", "szenarien.py", "paket_bauen.py", "lauf_begrenzen.py"}


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True)
    return [n for n in out.stdout.decode("utf-8").split("\0") if n]


def package_files() -> list[str]:
    return sorted(
        n for n in tracked_files()
        if n.startswith(INCLUDE) and not SKIP_PARTS & set(Path(n).parts) and Path(n).name not in SKIP_NAMES
    )


def write_zip(target: Path, contents: dict[str, bytes]) -> None:
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(contents):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, contents[name])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("version")
    parser.add_argument("ziel", type=Path)
    parser.add_argument("--aenderung", action="append", default=[])
    parser.add_argument("--warnung", action="append", default=[])
    args = parser.parse_args()
    args.ziel.mkdir(parents=True, exist_ok=True)

    entries, calculators = [], {}
    for path in sorted((ROOT / "module").glob("*/modul.yaml")):
        meta = yaml.safe_load(path.read_text(encoding="utf-8"))
        if meta.get("rechner"):
            calculators[meta["id"]] = Path(meta["rechner"]).stem
        entries.append({
            "id": meta["id"],
            "titel": meta["titel"],
            "fuer": "; ".join(meta["zielgruppe"]),
            "nicht_fuer": meta.get("nicht_fuer", "siehe Grenzen im Modul"),
            "reifegrad": meta["reifegrad"],
            "fachlich_begleitet": bool(meta.get("fachbegleitung")),
            "rechtsstand_bis": str(meta.get("rechtsstand_bis", meta["stand"])),
            "warnungen": args.warnung,
        })

    target = args.ziel / f"schwarm-{args.version}.zip"
    contents = {n: (ROOT / n).read_bytes() for n in package_files()}
    contents["VERSION"] = f"{args.version}\n".encode()
    contents["befehle.json"] = json.dumps({"rechnen": calculators}).encode()
    write_zip(target, contents)
    skill = {n.removeprefix("skills/"): (ROOT / n).read_bytes() for n in tracked_files() if n.startswith("skills/schwarm/")}
    skill["schwarm/LICENSE"] = (ROOT / "LICENSE").read_bytes()
    write_zip(args.ziel / "schwarm-skill.zip", skill)

    status = {
        "version": args.version,
        "skill": re.search(r'version: "([\d.]+)"', (ROOT / "skills/schwarm/SKILL.md").read_text(encoding="utf-8"))[1],
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "aenderungen": args.aenderung,
        "module": entries,
    }
    text = json.dumps(status, ensure_ascii=False, separators=(",", ":"))
    (args.ziel / "status.json").write_text(text, encoding="utf-8")
    print(f"{target}: {target.stat().st_size / 1000:.0f} KB, {len(contents)} Dateien; status.json: {len(text.encode())} Bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
