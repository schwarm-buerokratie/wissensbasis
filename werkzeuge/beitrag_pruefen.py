# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Check a contributed case before it is handed in or taken over (entscheidungen/0013).

Usage: uv run werkzeuge/beitrag_pruefen.py module/<id> <datei.md>

The file holds one block schwarm:abdeckung (result without amounts, 0007) or
schwarm:szenario (disguised course of events). The rules are those of
pruefen.py, plus what only matters for a contribution: no unknown keys in a
result, and no amounts with cents in a scenario. The project adds the expected
amounts itself, so a contributor's real ones never get in.

Exit codes: 0 ok, 1 not acceptable yet, 2 usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pruefen import BLOCK, CENTS, DAY_DATE, REQUIRED_KEYS, Module, walk  # noqa: E402

# 11.05. or 11. Mai: a day is as telling without the year
SHORT_DAY = re.compile(
    r"(?<![\d.])(?:0?[1-9]|[12]\d|3[01])\.(?:(?:0?[1-9]|1[0-2])\.(?!\d)| ?(?:Jan|Feb|März|Apr|Mai|Jun|Jul|Aug|Sep|Okt|Nov|Dez))"
)
ANY_AMOUNT = re.compile(r"\d ?(?:€|Euro\b|EUR\b)")
KINDS = ("abdeckung", "szenario")
COVERAGE_KEYS = {*REQUIRED_KEYS["abdeckung"], "eingaben_aus_ergebnis", "luecken", "gelesen", "erkenntnisse"}


def problems(module: Module, text: str) -> list[str]:
    found = [(kind, body) for kind, body in BLOCK.findall(text) if kind in KINDS]
    if len(found) != 1:
        return [f"genau ein Block schwarm:abdeckung oder schwarm:szenario erwartet, gefunden: {len(found)}"]
    kind, body = found[0]
    try:
        block = yaml.safe_load(body)
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        return [f"YAML nicht lesbar{f', Zeile {mark.line + 1} des Blocks' if mark else ''}"]
    if not isinstance(block, dict):
        return ["Block enthält keine Felder"]
    missing = [k for k in REQUIRED_KEYS[kind] if block.get(k) is None]
    if missing:
        return [f"es fehlt: {', '.join(missing)}"]
    open_fields = [path for path, value in walk(block) if isinstance(value, str) and value.startswith("<")]
    if open_fields:
        return [f"noch auszufüllen: {', '.join(open_fields)}"]
    shape = {"abdeckung": {"merkmale": dict, "ergebnis": dict}, "szenario": {"ablauf": list, "erwartet": dict}}
    wrong = [k for k, t in shape[kind].items() if not isinstance(block[k], t)]
    if wrong:
        return [f"falscher Aufbau: {', '.join(wrong)}"]

    days = [f"{p}: genauer Tag, nur den Monat nennen" for p, v in walk(block) if SHORT_DAY.search(str(v))]
    module.errors.clear()  # only the contribution counts, not the module
    module.blocks[kind] = {str(block["id"]): block}
    if kind == "abdeckung":
        module._check_coverage()
        unknown = set(block) - COVERAGE_KEYS
        extra = [f"unbekanntes Feld: {', '.join(sorted(unknown))}"] if unknown else []
        extra += [f"{p}: Tagesdatum oder Betrag" for p, v in walk(block) if DAY_DATE.search(str(v)) or CENTS.search(str(v))]
        if ANY_AMOUNT.search(text):
            extra.append("Betrag im Text: ein Ergebnis nennt keine Beträge, auch keine ersetzten. Lass sie weg")
        return module.errors + extra + days
    module._check_scenarios()
    extra = [] if block["ausgedacht"] is False else ["ausgedacht: false und herkunft: verfremdet angeben"]
    extra += ["ablauf: je Schritt genau ein Eintrag" for step in block["ablauf"] if not isinstance(step, dict) or len(step) != 1]
    for path, value in walk({k: v for k, v in block.items() if k != "ablauf"}):  # ablauf: _check_scenarios
        if (isinstance(value, float) and value != int(value)) or CENTS.search(str(value)):
            extra.append(f"{path}: Betrag mit Cent, bitte weglassen, erwartete Beträge ergänzt das Projekt")
    return module.errors + extra + days


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not (Path(argv[0]) / "modul.yaml").is_file() or not Path(argv[1]).is_file():
        print(__doc__)
        return 2
    found = problems(Module(Path(argv[0])), Path(argv[1]).read_text(encoding="utf-8"))
    for problem in found:
        print(f"FORMAT  {problem}")
    if not found:
        print("OK   Der Fall entspricht dem Format des Projekts.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
