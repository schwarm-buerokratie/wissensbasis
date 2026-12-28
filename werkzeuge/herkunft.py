"""Provenance note for generated documents (entscheidungen/0006, section 6).

Tools that write documents a person files or keeps (fill-in aid, pay slip,
wage account) append this note: module version, the rules applied with their
status and basis, and the sources with their fixed version. The person can
follow every amount back to the wording of the law.
"""

from __future__ import annotations

from pathlib import Path

from lohnkonto import program_version
from pruefen import REPO_ROOT, Module, module_cached

MATURITY = {0: "Idee", 1: "Entwurf", 2: "erprobt", 3: "bewährt"}


def _basis(module: Module, rule: dict) -> str:
    if rule.get("belege"):
        by_source: dict[str, list[str]] = {}
        for b in rule["belege"]:
            src = module.blocks["quelle"].get(b["quelle"], {})
            name = src.get("titel", b["quelle"]).split(" (")[0].split(", ")[0]
            by_source.setdefault(name, []).append(b["fundstelle"])
        return "; ".join(f"{name}: {', '.join(spots)}" for name, spots in by_source.items())
    if rule.get("begruendung"):
        return f"Begründung `{rule['begruendung']}` in begruendungen.md"
    return "Quellen " + ", ".join(rule.get("quellen", []))


def _sources_of(module: Module, rule: dict) -> list[str]:
    ids = [b["quelle"] for b in rule.get("belege") or []]
    reasoning = module.blocks["begruendung"].get(rule.get("begruendung") or "", {})
    for step in reasoning.get("schritte") or []:
        if isinstance(step, dict) and isinstance(step.get("beleg"), dict):
            ids.append(step["beleg"]["quelle"])
    return ids + list(rule.get("quellen") or [])


def provenance(
    module_dir: Path, rule_ids: list[str], extra_sources: list[str] | None = None
) -> list[str]:
    """Markdown lines of the note. Unknown rule or source ids are skipped."""
    module = module_cached(module_dir)
    rules = [(rid, module.rules[rid]) for rid in rule_ids if rid in module.rules]
    source_ids = list(extra_sources or [])
    for _, rule in rules:
        source_ids += _sources_of(module, rule)
    sources = [
        (sid, module.blocks["quelle"][sid])
        for sid in dict.fromkeys(source_ids)
        if sid in module.blocks["quelle"]
    ]
    meta = module.meta
    level = int(meta.get("reifegrad", 0))
    reviewed = sum(1 for _, r in rules if r.get("geprueft"))
    lines = [
        "## Herkunft",
        "",
        f"Erstellt mit {program_version()}, Modul `{meta.get('id', module_dir.name)}` vom {meta.get('stand', '?')}, "
        f"Reifegrad {level} ({MATURITY.get(level, '?')}). "
        f"Regeln und Quellen: `{module_dir.resolve().relative_to(REPO_ROOT)}/`.",
        "",
        "| Regel | Status | Grundlage |",
        "|---|---|---|",
        *[
            f"| `{rid}` | {r.get('status', 'ohne Status')} | {_basis(module, r)} |"
            for rid, r in rules
        ],
        "",
        "`belegt`: steht so in der Quelle. `ausgelegt`: aus Quellen abgeleitet, nicht amtlich bestätigt. "
        + (
            f"{reviewed} von {len(rules)} Regeln hat ein Mensch gegen die Quelle geprüft."
            if reviewed
            else "Kein Mensch hat diese Regeln bisher gegen die Quellen geprüft."
        ),
        "",
        "Quellen in dieser Fassung:",
        "",
    ]
    for _sid, src in sources:
        version = src.get("veroeffentlichung") or src.get("fassung", "")
        snap = (src.get("schnappschuss") or {}).get("sha256") or src.get("abruf_sha256")
        fixed = (
            f", Wortlaut abgerufen {src['abgerufen']} (SHA-256 {snap[:12]}…)"
            if snap and src.get("abgerufen")
            else ""
        )
        lines.append(f"- {src['titel']}: {version}{fixed}")
    return lines
