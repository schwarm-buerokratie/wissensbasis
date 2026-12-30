# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Select the rules of a module that matter for one case (entscheidungen/0008).

Usage: uv run werkzeuge/regeln_fuer_fall.py module/<id> [angaben.yaml | <akte>/angaben] [--json]

Reads the answers known so far (the newest state in <akte>/angaben/stammdaten.yaml,
with the group fall, or a file from the case file, a partial file while
asking, or a test case with `angaben:`) and evaluates every rule three-valued:
applies, does not apply, or open because a field is missing. Switches
(`rolle: weiche`) come first; the rules of the branch are listed only once all
switches are yes. Prints the next question to ask and the gaps that apply.

The output carries no values from the answers, only ids, texts from the module
and field names, so an agent can read it without seeing amounts.
Exit code 0, 3 if a switch ends the module, or 1 if the answers cannot be read.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pruefen import Module, eval_node3  # noqa: E402

STATE_WORDS = {True: "trifft zu", False: "trifft nicht zu", None: "offen"}


def load_answers(path: Path | None) -> dict:
    if path is None:
        return {}
    if path.is_dir() or path.name == "stammdaten.yaml":
        # newest state of the case file's master data (entscheidungen/0010)
        from lohnangaben import latest_answers

        return latest_answers(path if path.is_dir() else path.parent)
    data = yaml.safe_load(path.read_text()) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} enthält keine Felder")
    if isinstance(data.get("angaben"), dict):
        data = data["angaben"]
    return data


def rule_entry(module: Module, rid: str, answers: dict) -> dict:
    rule = module.rules[rid]
    state = module.state(rid, answers)
    entry = {
        "id": rid,
        "titel": rule.get("titel"),
        "status": rule.get("status", "ausgelegt"),
        "zustand": STATE_WORDS[state],
    }
    if state is None:
        entry["fehlt"] = module.missing_fields(rule["wenn"], answers, (rid,))
    elif state and rule.get("wenn_ja"):
        entry["text"] = rule["wenn_ja"].strip()
    elif not state and rule.get("wenn_nein"):
        entry["text"] = rule["wenn_nein"].strip()
    return entry


def askable(module: Module, name: str, answers: dict) -> bool:
    condition = module.fields.get(name, {}).get("nur_wenn")
    return (
        condition is None
        or eval_node3(condition, lambda n: module._value3(n, answers)) is True
    )


def next_question(
    module: Module, open_entries: list[dict], answers: dict
) -> dict | None:
    """The missing field that decides most open rules, in the order of fragen.md."""
    order = list(module.fields)
    counts: dict[str, int] = {}
    for entry in open_entries:
        for name in entry["fehlt"]:
            counts[name] = counts.get(name, 0) + 1
    candidates = [n for n in counts if askable(module, n, answers)] or list(counts)
    if not candidates:
        return None
    best = min(
        candidates,
        key=lambda n: (-counts[n], order.index(n) if n in order else len(order)),
    )
    return {
        "id": best,
        "frage": module.fields.get(best, {}).get("frage", ""),
        "entscheidet": counts[best],
    }


def select(module: Module, answers: dict) -> dict:
    switches = [rule_entry(module, rid, answers) for rid in module.switches]
    result: dict = {
        "modul": module.meta.get("id", module.path.name),
        "regeln_gesamt": len(module.rules),
        "weichen": switches,
        "ungueltige_angaben": {
            k: module.fields[k]["optionen"]
            for k in answers
            if k in module.fields and module.invalid_answer(k, answers)
        },
        "unbekannte_angaben": sorted(k for k in answers if k not in module.fields),
    }
    ended = next((s for s in switches if s["zustand"] == "trifft nicht zu"), None)
    if ended:
        result["ende"] = ended["id"]
        return result
    open_switches = [s for s in switches if s["zustand"] == "offen"]
    if open_switches:
        result["naechste_frage"] = next_question(module, open_switches, answers)
        return result
    others = [
        rule_entry(module, rid, answers)
        for rid in module.rules
        if rid not in module.switches
    ]
    result["zutreffend"] = [e for e in others if e["zustand"] == "trifft zu"]
    result["offen"] = [e for e in others if e["zustand"] == "offen"]
    result["nicht_zutreffend"] = [
        e["id"] for e in others if e["zustand"] == "trifft nicht zu"
    ]
    result["naechste_frage"] = next_question(module, result["offen"], answers)
    gaps: dict[str, list[str]] = {"zutreffend": [], "offen": [], "immer": []}
    for gid, gap in module.blocks["luecke"].items():
        if gap["wann"] == "immer":
            gaps["immer"].append(gid)
            continue
        state = eval_node3(gap["wann"], lambda n: module._value3(n, answers))
        if state is not False:
            gaps["zutreffend" if state else "offen"].append(gid)
    result["luecken"] = gaps
    return result


def label(entry: dict) -> str:
    title = f" „{entry['titel']}“" if entry.get("titel") else ""
    return f"{entry['id']}{title} ({entry['status']})"


def render(result: dict) -> str:
    lines = [
        f"Modul {result['modul']}: {result['regeln_gesamt']} Regeln, {len(result['weichen'])} Weichen."
    ]
    lines.append("Weichen:")
    for s in result["weichen"]:
        extra = f", fehlt: {', '.join(s['fehlt'])}" if s.get("fehlt") else ""
        lines.append(f"  {s['zustand']:<15} {label(s)}{extra}")
    if "ende" in result:
        text = next(s for s in result["weichen"] if s["id"] == result["ende"]).get(
            "text", ""
        )
        lines += [
            "",
            f"Das Modul endet an der Weiche {result['ende']}. Rechne nichts weiter.",
            f"  {text}",
        ]
    elif "zutreffend" in result:
        others = result["regeln_gesamt"] - len(result["weichen"])
        lines += [
            "",
            f"Trifft zu ({len(result['zutreffend'])} von {others} Regeln im Zweig):",
        ]
        lines += [
            f"  - {label(e)}: {e.get('text', '')}" for e in result["zutreffend"]
        ] or ["  keine"]
        if result["offen"]:
            lines.append("Offen:")
            lines += [
                f"  - {label(e)}, fehlt: {', '.join(e['fehlt'])}"
                for e in result["offen"]
            ]
        lines.append(
            f"Trifft nicht zu: {', '.join(result['nicht_zutreffend']) or 'keine'}"
        )
        gaps = result["luecken"]
        lines.append(
            f"Lücken: zutreffend {', '.join(gaps['zutreffend']) or 'keine'}; "
            f"offen {', '.join(gaps['offen']) or 'keine'}; "
            f"beim Benutzen nennen {', '.join(gaps['immer']) or 'keine'}"
        )
    question = result.get("naechste_frage")
    if question:
        lines += ["", f"Nächste Frage: {question['id']}, {question['frage']}"]
        lines.append("Frag die Person. Weiß sie es nicht, lass das Feld weg und nenn in der Antwort, was davon abhängt. Nichts annehmen, auch keine 0.")
    elif "ende" not in result:
        lines += ["", "Alle Regeln sind entschieden."]
    for name, options in result["ungueltige_angaben"].items():
        lines.append(f"Ungültige Antwort bei {name}, zählt als offen. Erlaubt: {', '.join(map(str, options))}")
    if result["unbekannte_angaben"]:
        lines.append(
            f"Nicht in fragen.md, ignoriert: {', '.join(result['unbekannte_angaben'])}"
        )
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    if not args or len(args) > 2:
        print(__doc__)
        return 2
    module = Module(Path(args[0]))
    if module.errors:
        print("Modul fehlerhaft, zuerst pruefen.py ausführen:")
        print("\n".join(f"  - {e}" for e in module.errors))
        return 1
    try:
        answers = load_answers(Path(args[1]) if len(args) == 2 else None)
    except (ValueError, OSError, yaml.YAMLError) as error:
        reason = "YAML nicht lesbar" if isinstance(error, yaml.YAMLError) else error
        print(f"Angaben nicht lesbar: {reason}")
        print("Für die Fallprüfung reicht eine einzelne YAML-Datei mit den Feldern aus fragen.md, eine Akte ist nicht nötig.")
        return 1
    result = select(module, answers)
    print(
        json.dumps(result, ensure_ascii=False, indent=2) if as_json else render(result)
    )
    return 3 if "ende" in result else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
