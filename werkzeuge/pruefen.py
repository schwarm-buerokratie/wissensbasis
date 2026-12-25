# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Validate a module and run its test cases.

Usage: uv run werkzeuge/pruefen.py [--protokoll [--anlass TEXT]] module/<id> [...]

With --protokoll a test record is written to module/<id>/pruefprotokolle/
(section 87c para. 3 AO, see konzepte/open-source-werkzeuge-und-haftung.md).
Run it for every release of a module and commit the file.

Reads all ```yaml schwarm:<type>``` blocks from the module's Markdown files,
checks references (fields, rules, sources) and evaluates every rule against
every test case in testfaelle/. Exit code 0 only if everything passes.
Format: entscheidungen/0001-modulformat-erster-entwurf.md
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import platform
import re
import subprocess
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
# Patterns that look like real personal data (entscheidungen/0003). Placeholders
# made of zeros are allowed, see looks_personal().
PERSONAL_PATTERNS = {
    "Steuer-ID": re.compile(r"(?<![\d/])\d{11}(?![\d/])"),
    "IBAN": re.compile(r"\b[A-Z]{2}\d{2}(?: ?\d{4}){4,7}(?: ?\d{1,3})?\b"),
    "Steuernummer": re.compile(r"\b\d{2,3}/\d{3}/\d{4,5}\b"),
    "Versicherungsnummer": re.compile(
        r"\b\d{2}/\d{2}/\d\.\d{6}\.\d\b|\b\d{8}[A-Z]\d{3}\b"
    ),
}
BLOCK = re.compile(r"^```yaml schwarm:(\w+)\n(.*?)^```", re.M | re.S)
CONDITION = re.compile(r"^(\w+)\s*(<=|>=|==|!=|<|>|\bin\b)\s*(.+)$")
REQUIRED_META = ["id", "titel", "art", "reifegrad", "stand"]
REQUIRED_KEYS = {
    "frage": ["id", "typ", "frage"],
    "regel": ["id", "wenn", "quellen"],
    "frist": ["id", "was", "quellen"],
    "nachweis": ["id", "was"],
    "quelle": ["id", "titel", "url", "fassung"],
    "variante": ["id", "status", "stand", "quellen"],
    # Result of a Vorjahresprobe without amounts (konzepte/validierung-mit-altfaellen.md)
    "abdeckung": ["id", "jahr", "art", "quelle_ergebnis", "merkmale", "ergebnis", "zugestimmt"],
    # Known or suspected gap (entscheidungen/0006, section 4)
    "luecke": ["id", "art", "wann", "was", "folge"],
}
GAP_KINDS = {"bekannt", "vermutet"}
# Coverage from real cases (entscheidungen/0007)
COVERAGE_KINDS = {"vorjahresprobe", "praxisabgleich"}
COVERAGE_SOURCES = {"steuerbuero", "lohnprogramm", "bescheid", "selbst"}
COVERAGE_RESULT = {"gleich", "abweichung_erklaert", "offen", "nicht_abgedeckt"}


class Module:
    def __init__(self, path: Path):
        self.path = path
        self.errors: list[str] = []
        self.blocks: dict[str, dict[str, dict]] = {t: {} for t in REQUIRED_KEYS}
        self._load()

    def _load(self) -> None:
        meta_file = self.path / "modul.yaml"
        if not meta_file.exists():
            self.errors.append("modul.yaml fehlt")
            self.meta = {}
        else:
            self.meta = yaml.safe_load(meta_file.read_text()) or {}
            for key in REQUIRED_META:
                if key not in self.meta:
                    self.errors.append(f"modul.yaml: Feld '{key}' fehlt")
            # From maturity level 2 on a module needs a human sponsor (KONZEPT.md, MODULWEG.md).
            if int(self.meta.get("reifegrad", 0)) >= 2 and not self.meta.get("patin"):
                self.errors.append("modul.yaml: ab Reifegrad 2 ist 'patin' Pflicht")
            if not isinstance(self.meta.get("fachbegleitung", []), list):
                self.errors.append("modul.yaml: 'fachbegleitung' muss eine Liste sein")
        for md in sorted(self.path.rglob("*.md")):
            rel = md.relative_to(self.path)
            for kind, body in BLOCK.findall(md.read_text()):
                if kind not in self.blocks:
                    self.errors.append(f"{rel}: unbekannter Blocktyp '{kind}'")
                    continue
                try:
                    data = yaml.safe_load(body)
                except yaml.YAMLError as exc:
                    self.errors.append(f"{rel}: YAML-Fehler in schwarm:{kind}: {exc}")
                    continue
                missing = [k for k in REQUIRED_KEYS[kind] if k not in data]
                if missing:
                    self.errors.append(
                        f"{rel}: schwarm:{kind} {data.get('id', '?')} ohne {missing}"
                    )
                    continue
                if data["id"] in self.blocks[kind]:
                    self.errors.append(f"{rel}: doppelte id '{data['id']}' ({kind})")
                self.blocks[kind][data["id"]] = data

    @property
    def fields(self) -> dict:
        return self.blocks["frage"]

    @property
    def rules(self) -> dict:
        return self.blocks["regel"]

    def known_name(self, name: str) -> bool:
        return name in self.fields or name in self.rules

    def check_references(self) -> None:
        sources = self.blocks["quelle"]
        for kind in ("regel", "frist", "variante"):
            for bid, block in self.blocks[kind].items():
                for src in block.get("quellen", []):
                    if src not in sources:
                        self.errors.append(
                            f"{kind} {bid}: Quelle '{src}' nicht in quellen.md"
                        )
        for rid, rule in self.rules.items():
            for cond in iter_conditions(rule["wenn"]):
                self._check_condition(f"regel {rid}", cond)
        for kind in ("frage", "nachweis"):
            for bid, block in self.blocks[kind].items():
                if "nur_wenn" in block:
                    self._check_condition(f"{kind} {bid}", block["nur_wenn"])
        for gid, gap in self.blocks["luecke"].items():
            if gap["art"] not in GAP_KINDS:
                self.errors.append(
                    f"luecke {gid}: art '{gap['art']}' nicht in {sorted(GAP_KINDS)}"
                )
            if gap["wann"] != "immer":
                for cond in iter_conditions(gap["wann"]):
                    self._check_condition(f"luecke {gid}", cond)
        self._check_coverage()
        for fid, field in self.fields.items():
            if field["typ"] == "auswahl" and not field.get("optionen"):
                self.errors.append(f"frage {fid}: auswahl ohne optionen")

    def _check_coverage(self) -> None:
        """Coverage blocks carry no amounts, only features the module allows."""
        blocks = self.blocks["abdeckung"]
        allowed = self.meta.get("abdeckung_merkmale")
        if blocks and not isinstance(allowed, dict):
            self.errors.append("modul.yaml: 'abdeckung_merkmale' fehlt (Entscheidung 0007)")
            allowed = {}
        for cid, block in blocks.items():
            where = f"abdeckung {cid}"
            if block["art"] not in COVERAGE_KINDS:
                self.errors.append(f"{where}: art '{block['art']}' nicht in {sorted(COVERAGE_KINDS)}")
            if block["quelle_ergebnis"] not in COVERAGE_SOURCES:
                self.errors.append(
                    f"{where}: quelle_ergebnis '{block['quelle_ergebnis']}' nicht in {sorted(COVERAGE_SOURCES)}"
                )
            if block["zugestimmt"] is not True:
                self.errors.append(f"{where}: ohne Zustimmung der Person (zugestimmt: true)")
            for key, value in (block["merkmale"] or {}).items():
                if key not in allowed:
                    self.errors.append(f"{where}: Merkmal '{key}' nicht in abdeckung_merkmale")
                elif value not in allowed[key]:
                    self.errors.append(f"{where}: Wert '{value}' für '{key}' nicht erlaubt")
            result = block["ergebnis"] or {}
            if set(result) != COVERAGE_RESULT or not all(
                isinstance(v, int) and v >= 0 for v in result.values()
            ):
                self.errors.append(
                    f"{where}: ergebnis braucht genau {sorted(COVERAGE_RESULT)} als ganze Zahlen"
                )
            for name in block.get("eingaben_aus_ergebnis") or []:
                if name not in self.fields:
                    self.errors.append(f"{where}: eingaben_aus_ergebnis '{name}' ist keine Frage")
            for gid in block.get("luecken") or []:
                if gid not in self.blocks["luecke"]:
                    self.errors.append(f"{where}: Lücke '{gid}' nicht in luecken.md")

    def _check_condition(self, where: str, cond: str) -> None:
        match = CONDITION.match(str(cond))
        if not match:
            self.errors.append(f"{where}: Bedingung nicht lesbar: '{cond}'")
        elif not self.known_name(match.group(1)):
            self.errors.append(f"{where}: unbekanntes Feld '{match.group(1)}'")

    def evaluate(self, rule_id: str, answers: dict, seen: tuple = ()) -> bool:
        if rule_id in seen:
            raise ValueError(f"Zirkelbezug: {' -> '.join(seen + (rule_id,))}")
        return eval_node(
            self.rules[rule_id]["wenn"],
            lambda n: self._value(n, answers, seen + (rule_id,)),
        )

    def _value(self, name: str, answers: dict, seen: tuple):
        if name in self.rules:
            return "ja" if self.evaluate(name, answers, seen) else "nein"
        return answers.get(name)

    def gaps_for(self, answers: dict) -> list[str]:
        """Ids of gaps whose condition holds for these answers ('immer' excluded)."""
        return [
            gid
            for gid, gap in self.blocks["luecke"].items()
            if gap["wann"] != "immer"
            and eval_node(gap["wann"], lambda n: self._value(n, answers, ()))
        ]

    def run_tests(self) -> tuple[int, int]:
        passed = failed = 0
        for case_file in sorted((self.path / "testfaelle").glob("*.yaml")):
            case = yaml.safe_load(case_file.read_text())
            name = case_file.stem
            for key in case.get("angaben", {}):
                if key not in self.fields:
                    self.errors.append(f"testfall {name}: unbekannte Angabe '{key}'")
            for rid, expected in case.get("erwartet", {}).items():
                if rid not in self.rules:
                    self.errors.append(f"testfall {name}: unbekannte Regel '{rid}'")
                    continue
                got = "ja" if self.evaluate(rid, case["angaben"]) else "nein"
                if got == expected:
                    passed += 1
                else:
                    failed += 1
                    self.errors.append(
                        f"testfall {name}: {rid} erwartet {expected}, ergibt {got}"
                    )
            if "luecken" in case:
                got_gaps = sorted(self.gaps_for(case["angaben"]))
                for gid in case["luecken"]:
                    if gid not in self.blocks["luecke"]:
                        self.errors.append(f"testfall {name}: unbekannte Lücke '{gid}'")
                if got_gaps == sorted(case["luecken"]):
                    passed += 1
                else:
                    failed += 1
                    self.errors.append(
                        f"testfall {name}: Lücken erwartet {sorted(case['luecken'])}, ergibt {got_gaps}"
                    )
        return passed, failed


def run_calculator(module: Module) -> tuple[int, int]:
    """Run the module's calculator cases if modul.yaml names a calculator."""
    script = module.meta.get("rechner")
    if not script:
        return 0, 0
    path = REPO_ROOT / script
    if not path.exists():
        module.errors.append(f"modul.yaml: rechner '{script}' nicht gefunden")
        return 0, 0
    spec = importlib.util.spec_from_file_location("calculator", path)
    assert spec and spec.loader
    calculator = importlib.util.module_from_spec(spec)
    sys.modules["calculator"] = calculator  # dataclasses need the module registered
    spec.loader.exec_module(calculator)
    passed, failed, errors = calculator.check_cases(module.path)
    module.errors.extend(errors)
    return passed, failed


def looks_personal(match: str) -> bool:
    digits = [c for c in match if c.isdigit()]
    return any(c != "0" for c in digits[-5:])  # trailing zeros mark a placeholder


def check_privacy(module: Module) -> None:
    """Flag strings that look like real personal data, and test cases not marked as invented."""
    for path in sorted(module.path.rglob("*")):
        if not path.is_file() or path.suffix not in {".md", ".yaml", ".yml", ".csv"}:
            continue
        if "pruefprotokolle" in path.parts:
            continue  # generated, hashes would trigger false alarms
        rel = path.relative_to(module.path)
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            for label, pattern in PERSONAL_PATTERNS.items():
                for m in pattern.finditer(line):
                    if looks_personal(m.group(0)):
                        module.errors.append(
                            f"{rel}:{lineno}: sieht aus wie eine echte {label} ('{m.group(0)}'), gehört in die Fallakte"
                        )
    for folder in ("testfaelle", "rechenfaelle"):
        for case_file in sorted((module.path / folder).glob("*.yaml")):
            case = yaml.safe_load(case_file.read_text()) or {}
            if case.get("ausgedacht") is not True:
                module.errors.append(
                    f"{folder}/{case_file.name}: 'ausgedacht: true' fehlt"
                )
    if not (module.path / "akte-vorlage" / "akte.yaml").exists():
        module.errors.append("akte-vorlage/akte.yaml fehlt (Entscheidung 0003)")


def iter_conditions(node):
    if isinstance(node, dict):
        for child in node.get("alle", []) + node.get("eine", []):
            yield from iter_conditions(child)
    else:
        yield node


def eval_node(node, lookup) -> bool:
    if isinstance(node, dict):
        if "alle" in node:
            return all(eval_node(c, lookup) for c in node["alle"])
        if "eine" in node:
            return any(eval_node(c, lookup) for c in node["eine"])
        raise ValueError(f"Knoten ohne alle/eine: {node}")
    match = CONDITION.match(str(node))
    if match is None:
        raise ValueError(f"Bedingung nicht lesbar: {node}")
    name, op, raw = match.groups()
    actual = lookup(name)
    if actual is None:
        return False  # unasked field: condition not met
    expected = yaml.safe_load(raw)
    if op == "in":
        return actual in expected
    if op == "==":
        return actual == expected
    if op == "!=":
        return actual != expected
    try:
        return {
            "<=": actual <= expected,
            ">=": actual >= expected,
            "<": actual < expected,
            ">": actual > expected,
        }[op]
    except TypeError:
        return False


def git(*args: str) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(REPO_ROOT), *args],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def program_files(module: Module) -> list[Path]:
    """Files that make up the program: calculator, its generated PAP code, the module files."""
    files: list[Path] = []
    script = module.meta.get("rechner")
    if script and (REPO_ROOT / script).exists():
        calc = REPO_ROOT / script
        files.append(calc)
        files += sorted((calc.parent / "pap").glob("*.py"))
        files += sorted((calc.parent / "pap").glob("*.xml"))
    files.append(Path(__file__).resolve())
    files += sorted(
        f for f in module.path.rglob("*")
        if f.is_file() and "pruefprotokolle" not in f.parts and "__pycache__" not in f.parts
    )
    return files


def write_record(module: Module, results: dict, reason: str) -> Path:
    """Write the test record for a release as Markdown (section 87c para. 3 AO)."""
    now = dt.datetime.now().astimezone()
    commit = git("rev-parse", "HEAD") or "unbekannt"
    dirty = bool(git("status", "--porcelain", "--", str(module.path.resolve().relative_to(REPO_ROOT)), "werkzeuge"))
    rel = lambda f: f.resolve().relative_to(REPO_ROOT)  # noqa: E731
    lines = [
        f"# Prüfprotokoll {module.meta.get('id', module.path.name)}",
        "",
        "| | |",
        "|---|---|",
        f"| Zeitpunkt | {now.isoformat(timespec='seconds')} |",
        f"| Anlass | {reason or 'Freigabe'} |",
        f"| Modulstand | {module.meta.get('stand', '?')}, Reifegrad {module.meta.get('reifegrad', '?')} |",
        f"| Commit | `{commit}`{' mit nicht committeten Änderungen' if dirty else ''} |",
        f"| Umgebung | Python {platform.python_version()}, {platform.system()} {platform.machine()} |",
        f"| Ergebnis | {'bestanden' if not module.errors else 'NICHT bestanden'} |",
        "",
        "## Ergebnisse",
        "",
        "| Prüfung | bestanden | fehlgeschlagen |",
        "|---|---|---|",
        f"| Regeln gegen Testfälle (`testfaelle/`) | {results['passed']} | {results['failed']} |",
    ]
    if module.meta.get("rechner"):
        lines.append(
            f"| Rechner gegen Rechenfälle (`rechenfaelle/`) | {results['calc_passed']} | {results['calc_failed']} |"
        )
    lines += ["", "Geprüfte Fälle:", ""]
    for folder in ("testfaelle", "rechenfaelle"):
        for case in sorted((module.path / folder).glob("*.yaml")):
            lines.append(f"- `{folder}/{case.name}`")
    lines += ["", "## Fehler", ""]
    lines += [f"- {e}" for e in module.errors] or ["keine"]
    lines += [
        "",
        "## Programmauflistung",
        "",
        "SHA-256 jeder Datei, die zum geprüften Stand gehört.",
        "",
        "| Datei | SHA-256 |",
        "|---|---|",
    ]
    lines += [f"| `{rel(f)}` | `{sha256(f)}` |" for f in program_files(module)]
    lines.append("")
    folder = module.path.resolve() / "pruefprotokolle"
    folder.mkdir(exist_ok=True)
    target = folder / f"{now:%Y-%m-%d_%H%M%S}_{commit[:7]}.md"
    target.write_text("\n".join(lines))
    return target


def main(argv: list[str]) -> int:
    record = "--protokoll" in argv
    reason = ""
    paths: list[str] = []
    args = iter(argv)
    for arg in args:
        if arg == "--protokoll":
            continue
        if arg == "--anlass":
            reason = next(args, "")
            continue
        paths.append(arg)
    if not paths:
        print(__doc__)
        return 2
    ok = True
    for p in paths:
        module = Module(Path(p))
        module.check_references()
        check_privacy(module)
        passed, failed = module.run_tests() if not module.errors else (0, 0)
        calc_passed, calc_failed = run_calculator(module)
        counts = ", ".join(f"{len(v)} {k}" for k, v in module.blocks.items() if v)
        calc = (
            f"; Rechenfälle: {calc_passed} bestanden, {calc_failed} fehlgeschlagen"
            if module.meta.get("rechner")
            else ""
        )
        status = "OK" if not module.errors else "FEHLER"
        print(
            f"{status}  {p}  ({counts}; Testfälle: {passed} bestanden, {failed} fehlgeschlagen{calc})"
        )
        for err in module.errors:
            print(f"  - {err}")
        if record:
            target = write_record(
                module,
                {"passed": passed, "failed": failed,
                 "calc_passed": calc_passed, "calc_failed": calc_failed},
                reason,
            )
            print(f"  Protokoll: {target.relative_to(REPO_ROOT)}")
        ok &= not module.errors
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
