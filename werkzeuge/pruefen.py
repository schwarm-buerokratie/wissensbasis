# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Validate a module and run its test cases.

Usage: uv run werkzeuge/pruefen.py [--hinweise] [--protokoll [--anlass TEXT]] module/<id> [...]

With --protokoll a test record is written to module/<id>/pruefprotokolle/
(section 87c para. 3 AO, see konzepte/open-source-werkzeuge-und-haftung.md).
Run it for every release of a module and commit the file.

Reads all ```yaml schwarm:<type>``` blocks from the module's Markdown files,
checks references (fields, rules, sources) and evaluates every rule against
every test case in testfaelle/. Exit code 0 only if everything passes.
Format: entscheidungen/0001-modulformat-erster-entwurf.md

Provenance (entscheidungen/0006): status of rules, reasonings, fixed source
versions with snapshot and human review notes. Missing fields are reported as
hints ("Hinweise") and do not fail the check yet; wrong ones are errors.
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
    # not inside hashes or other letter-digit strings
    "Steuer-ID": re.compile(r"(?<![\w/])\d{11}(?![\w/])"),
    "IBAN": re.compile(r"\b[A-Z]{2}\d{2}(?: ?\d{4}){4,7}(?: ?\d{1,3})?\b"),
    "Steuernummer": re.compile(r"\b\d{2,3}/\d{3}/\d{4,5}\b"),
    "Versicherungsnummer": re.compile(
        r"\b\d{2}/\d{2}/\d\.\d{6}\.\d\b|\b\d{8}[A-Z]\d{3}\b"
    ),
}
# Inputs of a disguised scenario (0013 Abschnitt 4): day dates and amounts
# with cents would carry real values; money is rounded to whole tens.
DAY_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\.\d{1,2}\.(?:\d{4}|\d{2})\b")
CENTS = re.compile(r"\d,\d{2}\b")
ROUND_TO = 10
# field names that hold money (rechner.md), not years or counts
MONEY_KEY = re.compile(r"betrag|lohn|beitrag|zuschuss|tantieme|vorjahr|freibetrag|_monat$")


def walk(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, value


def disguise_problems(block: dict) -> list[str]:
    """Day dates anywhere, cents and unround money in the steps (ablauf).

    Expected amounts (erwartet) may have cents: they come from the BMF interface
    for the replaced inputs, not from the case.
    """
    out = []
    for path, value in walk(block):
        # YAML reads an unquoted day as a date
        if isinstance(value, (str, int, float, dt.date)) and not isinstance(value, bool):
            text = str(value)
            if DAY_DATE.search(text):
                out.append(f"{path}: Tagesdatum, nur Monat erlaubt")
    for path, value in walk(block.get("ablauf", []), "ablauf"):
        if isinstance(value, bool):
            continue
        if isinstance(value, float) and value != int(value):
            out.append(f"{path}: Betrag mit Cent")
        elif isinstance(value, str) and CENTS.search(value) and not re.search(r"\d,00\b", value):
            out.append(f"{path}: Betrag mit Cent")
        elif isinstance(value, (int, float)) and MONEY_KEY.search(path.rsplit(".", 1)[-1]) and value % ROUND_TO:
            out.append(f"{path}: Betrag nicht auf {ROUND_TO} € gerundet")
    return out


BLOCK = re.compile(r"^```yaml schwarm:(\w+)\n(.*?)^```", re.M | re.S)
CONDITION = re.compile(r"^(\w+)\s*(<=|>=|==|!=|<|>|\bin\b)\s*(.+)$")
REQUIRED_META = ["id", "titel", "art", "reifegrad", "stand"]
REQUIRED_KEYS = {
    "frage": ["id", "typ", "frage"],
    "regel": ["id", "wenn"],  # plus quellen, belege or begruendung, see _check_rule
    "frist": ["id", "was", "quellen"],
    "nachweis": ["id", "was"],
    "quelle": ["id", "titel", "url", "fassung"],
    "variante": ["id", "status", "stand", "quellen"],
    # Result of a Vorjahresprobe without amounts (konzepte/validierung-mit-altfaellen.md)
    "abdeckung": ["id", "jahr", "art", "quelle_ergebnis", "merkmale", "ergebnis", "zugestimmt"],
    # Known or suspected gap (entscheidungen/0006, section 4)
    "luecke": ["id", "art", "wann", "was", "folge"],
    # Reasoning behind a rule that is not literally in the source (entscheidungen/0006, section 1)
    "begruendung": ["id", "these", "schritte"],
    # Document the agent needs from the person or a source (entscheidungen/0011)
    "unterlage": ["id", "was", "gilt_fuer", "zufuehrung", "takt"],
    # Scenario catalogue (entscheidungen/0012). Only required keys are checked so far;
    # coverage counting and running against the tools follow with the scenario runner.
    "dimension": ["id", "quelle", "klassen"],
    "szenario": ["id", "ausgedacht", "zone", "ablauf", "erwartet"],
}
RULE_STATUS = {"belegt", "ausgelegt", "vermutet"}
# Where an answer lives in the case file: stammdaten.yaml or the month file (entscheidungen/0010)
FIELD_LEVELS = {"stamm", "monat"}
# Documents (entscheidungen/0011): who it applies to, how it arrives, how often
DOC_FOR = {"alle", "ggf", "beschaeftigte"}
DOC_SUPPLY = {"person", "abruf_persoenlich", "abruf_offen"}
DOC_RHYTHM = {"einmalig", "monatlich", "jaehrlich", "anlass"}
DOC_ORIGIN = {"erfahrung", "recherche"}
# A switch decides the branch; checked more strictly (entscheidungen/0008)
RULE_ROLES = {"weiche"}
# Kinds of sources, ranked as in entscheidungen/0006 section 2, plus technical ones
SOURCE_KINDS = {
    "gesetz", "verordnung", "aenderungsgesetz", "rechtsprechung", "verwaltungsanweisung",
    "amtliche-vorgabe", "formular", "merkblatt", "behoerdenseite", "fachliteratur", "werkzeug",
}
# Kinds where a fixed version is named by the last amending act (veroeffentlichung)
STATUTE_KINDS = {"gesetz", "verordnung"}
# Wording stored as snapshot (public domain, section 5 UrhG) or only the hash of
# the fetched page; the rest is only cited (werkzeug/quelle_sichern.py)
SNAPSHOT_KINDS = {"gesetz", "verordnung", "aenderungsgesetz", "rechtsprechung", "verwaltungsanweisung"}
HASH_ONLY_KINDS = {"behoerdenseite", "merkblatt", "formular", "amtliche-vorgabe"}
GAP_KINDS = {"bekannt", "vermutet"}
# Coverage from real cases (entscheidungen/0007)
COVERAGE_KINDS = {"vorjahresprobe", "praxisabgleich"}
COVERAGE_SOURCES = {"steuerbuero", "lohnprogramm", "bescheid", "selbst"}
COVERAGE_RESULT = {"gleich", "abweichung_erklaert", "offen", "nicht_abgedeckt"}


def module_cached(path: Path) -> "Module":
    """Read-only Module for tools that load it on every call (lohnangaben, lohnbelege).

    Cached per path and modification time of its Markdown files, so a changed
    module is read again.
    """
    stamp = tuple(sorted((f.name, f.stat().st_mtime_ns) for f in Path(path).glob("*.md")))
    key = (str(Path(path).resolve()), stamp)
    if key not in _MODULE_CACHE:
        _MODULE_CACHE.clear()
        _MODULE_CACHE[key] = Module(Path(path))
    return _MODULE_CACHE[key]


_MODULE_CACHE: dict = {}


class Module:
    def __init__(self, path: Path):
        self.path = path
        self.errors: list[str] = []
        self.hints: list[str] = []  # missing provenance, does not fail (entscheidungen/0006)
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
            text = md.read_text()
            found = BLOCK.findall(text)
            opened = len(re.findall(r"^```yaml schwarm:", text, re.M))
            if opened != len(found):
                # e.g. a missing closing fence swallows the next block
                self.errors.append(
                    f"{rel}: {opened} Blöcke begonnen, {len(found)} gelesen (schließender Codezaun fehlt?)"
                )
            for kind, body in found:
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
        self._check_sources()
        for rid, rule in self.rules.items():
            self._check_rule(rid, rule)
        self._check_reasonings()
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
        self._check_scenarios()
        self._check_documents()
        for fid, field in self.fields.items():
            if field["typ"] == "auswahl" and not field.get("optionen"):
                self.errors.append(f"frage {fid}: auswahl ohne optionen")
            # Level of the answer in the case file (entscheidungen/0010)
            if "ebene" not in field:
                self.hints.append(f"frage {fid}: ohne ebene (stamm oder monat)")
            elif field["ebene"] not in FIELD_LEVELS:
                self.errors.append(
                    f"frage {fid}: ebene '{field['ebene']}' nicht in {sorted(FIELD_LEVELS)}"
                )

    def _check_documents(self) -> None:
        for did, doc in self.blocks["unterlage"].items():
            where = f"unterlage {did}"
            for key, allowed in (
                ("gilt_fuer", DOC_FOR),
                ("zufuehrung", DOC_SUPPLY),
                ("takt", DOC_RHYTHM),
                ("herkunft", DOC_ORIGIN),
            ):
                if key in doc and doc[key] not in allowed:
                    self.errors.append(f"{where}: {key} '{doc[key]}' nicht in {sorted(allowed)}")
            if "herkunft" not in doc:
                self.hints.append(f"{where}: ohne herkunft (erfahrung oder recherche)")
            for key, kind in (("nachweis", "nachweis"), ("luecke", "luecke")):
                if key in doc and doc[key] not in self.blocks[kind]:
                    self.errors.append(f"{where}: {kind} '{doc[key]}' gibt es nicht")
            for src in doc.get("quellen") or []:
                if src not in self.blocks["quelle"]:
                    self.errors.append(f"{where}: Quelle '{src}' nicht in quellen.md")
            if not isinstance(doc.get("wofuer", []), list):
                self.errors.append(f"{where}: wofuer muss eine Liste sein")
            month = doc.get("faellig_monat")
            if month is not None and (not isinstance(month, int) or not 1 <= month <= 12):
                self.errors.append(f"{where}: faellig_monat muss 1 bis 12 sein")
            if month is not None and doc.get("takt") != "jaehrlich":
                self.errors.append(f"{where}: faellig_monat nur bei takt: jaehrlich")
            if "nur_wenn" in doc:
                # may name calculator fields that are no question, so only the form is checked
                try:
                    for cond in iter_conditions(doc["nur_wenn"]):
                        if CONDITION.match(str(cond)) is None:
                            self.errors.append(f"{where}: nur_wenn nicht lesbar: {cond}")
                except ValueError as exc:
                    self.errors.append(f"{where}: nur_wenn {exc}")

    def _check_sources(self) -> None:
        for qid, src in self.blocks["quelle"].items():
            where = f"quelle {qid}"
            kind = src.get("art")
            if not kind:
                self.hints.append(f"{where}: ohne art")
            elif kind not in SOURCE_KINDS:
                self.errors.append(f"{where}: art '{kind}' nicht in {sorted(SOURCE_KINDS)}")
            if kind in STATUTE_KINDS and not src.get("veroeffentlichung"):
                self.hints.append(f"{where}: ohne veroeffentlichung (letztes Änderungsgesetz)")
            if not src.get("abgerufen"):
                self.hints.append(f"{where}: ohne abgerufen")
            snap = src.get("schnappschuss")
            if kind in HASH_ONLY_KINDS and not snap:
                if not src.get("abruf_sha256"):
                    self.hints.append(f"{where}: ohne abruf_sha256")
                continue
            if not snap:
                if kind in SNAPSHOT_KINDS:
                    self.hints.append(f"{where}: ohne schnappschuss")
                continue
            if not isinstance(snap, dict) or not {"pfad", "sha256"} <= set(snap):
                self.errors.append(f"{where}: schnappschuss braucht pfad und sha256")
                continue
            file = self.path / snap["pfad"]
            if not file.is_file():
                self.errors.append(f"{where}: Schnappschuss {snap['pfad']} fehlt")
            elif sha256(file) != snap["sha256"]:
                self.errors.append(
                    f"{where}: Schnappschuss {snap['pfad']} passt nicht zu sha256, "
                    "neu ablegen mit werkzeuge/quelle_sichern.py"
                )

    def _check_evidence(self, where: str, beleg) -> str | None:
        """Check one piece of evidence; return the kind of its source."""
        if not isinstance(beleg, dict) or "quelle" not in beleg:
            self.errors.append(f"{where}: Beleg braucht quelle")
            return None
        src = self.blocks["quelle"].get(beleg["quelle"])
        if src is None:
            self.errors.append(f"{where}: Quelle '{beleg['quelle']}' nicht in quellen.md")
            return None
        if not beleg.get("fundstelle"):
            self.errors.append(f"{where}: Beleg aus {beleg['quelle']} ohne fundstelle")
        if not beleg.get("zitat"):
            self.hints.append(f"{where}: Beleg aus {beleg['quelle']} ohne zitat")
        elif not quote_in_snapshot(self.path, src, str(beleg["zitat"])):
            self.errors.append(
                f"{where}: Zitat steht nicht im Schnappschuss von {beleg['quelle']}: "
                f"'{str(beleg['zitat'])[:60]}...'"
            )
        return src.get("art")

    def _check_review(self, where: str, block: dict) -> None:
        for note in block.get("geprueft") or []:
            if not isinstance(note, dict) or not {"von", "am", "gegen"} <= set(note):
                self.errors.append(f"{where}: geprueft braucht von, am und gegen")
                continue
            src = self.blocks["quelle"].get(note["gegen"])
            if src is None:
                self.errors.append(f"{where}: geprueft gegen unbekannte Quelle '{note['gegen']}'")
                continue
            current = (src.get("schnappschuss") or {}).get("sha256", "")
            seen = str(note.get("schnappschuss", ""))
            if current and not (seen and current.startswith(seen)):
                self.hints.append(
                    f"{where}: Prüfvermerk von {note['von']} bezieht sich auf eine ältere "
                    f"Fassung von {note['gegen']}, neu prüfen"
                )

    def _check_rule(self, rid: str, rule: dict) -> None:
        where = f"regel {rid}"
        if not any(k in rule for k in ("quellen", "belege", "begruendung")):
            self.errors.append(f"{where}: braucht quellen, belege oder begruendung")
        status = rule.get("status")
        kinds = [self._check_evidence(where, b) for b in rule.get("belege") or []]
        reasoning = rule.get("begruendung")
        if reasoning and reasoning not in self.blocks["begruendung"]:
            self.errors.append(f"{where}: Begründung '{reasoning}' nicht gefunden")
            reasoning = None
        if status is None:
            self.hints.append(f"{where}: ohne status, gilt als ausgelegt")
        elif status not in RULE_STATUS:
            self.errors.append(f"{where}: status '{status}' nicht in {sorted(RULE_STATUS)}")
        elif status == "belegt":
            if not kinds:
                self.errors.append(f"{where}: belegt braucht belege mit Fundstelle")
            elif all(k == "fachliteratur" for k in kinds):
                self.errors.append(f"{where}: nur Fachliteratur, höchstens ausgelegt")
        elif not reasoning and "begruendung" not in rule:
            self.errors.append(f"{where}: {status} braucht eine begruendung")
        elif status == "vermutet" and reasoning and not self.blocks["begruendung"][reasoning].get("offen"):
            self.errors.append(f"{where}: vermutet braucht eine Begründung mit offen")
        self._check_review(where, rule)
        self._check_role(where, rule)

    def _check_role(self, where: str, rule: dict) -> None:
        role = rule.get("rolle")
        if role is None:
            return
        if role not in RULE_ROLES:
            self.errors.append(f"{where}: rolle '{role}' nicht in {sorted(RULE_ROLES)}")
            return
        if not rule.get("wenn_nein"):
            self.errors.append(f"{where}: Weiche braucht wenn_nein")
        if rule.get("status") == "vermutet":
            self.errors.append(f"{where}: Weiche darf nicht vermutet sein")
        if int(self.meta.get("reifegrad", 0)) >= 2 and not rule.get("geprueft"):
            self.errors.append(f"{where}: ab Reifegrad 2 muss ein Mensch die Weiche geprüft haben")

    @property
    def switches(self) -> list[str]:
        return [rid for rid, rule in self.rules.items() if rule.get("rolle") == "weiche"]

    def _check_reasonings(self) -> None:
        reasonings = self.blocks["begruendung"]
        for bid, block in reasonings.items():
            where = f"begruendung {bid}"
            steps = block["schritte"]
            if not isinstance(steps, list) or not steps:
                self.errors.append(f"{where}: schritte muss eine Liste sein")
                continue
            evidence = 0
            for n, step in enumerate(steps, 1):
                at = f"{where}, Schritt {n}"
                if not isinstance(step, dict) or "aussage" not in step:
                    self.errors.append(f"{at}: braucht aussage")
                    continue
                kinds = [k for k in ("beleg", "verweis", "schluss") if k in step]
                if len(kinds) != 1:
                    self.errors.append(f"{at}: braucht genau eines von beleg, verweis, schluss")
                elif "beleg" in step:
                    evidence += 1
                    self._check_evidence(at, step["beleg"])
                elif "verweis" in step and step["verweis"] not in reasonings:
                    self.errors.append(f"{at}: Verweis auf unbekannte Begründung '{step['verweis']}'")
            if not evidence and not block.get("offen"):
                self.hints.append(f"{where}: kein Schritt mit Beleg und nichts unter offen")
            self._check_review(where, block)
        for bid in reasonings:
            self._check_cycle(bid, ())

    def _check_cycle(self, bid: str, seen: tuple) -> None:
        if bid in seen:
            self.errors.append(f"Begründungen im Kreis: {' -> '.join(seen + (bid,))}")
            return
        for step in self.blocks["begruendung"].get(bid, {}).get("schritte") or []:
            if isinstance(step, dict) and step.get("verweis") in self.blocks["begruendung"]:
                self._check_cycle(step["verweis"], seen + (bid,))

    def provenance_summary(self) -> str:
        """Counts for the status line: rules by status and reviewed rules."""
        by = {s: 0 for s in ("belegt", "ausgelegt", "vermutet", "ohne status")}
        for rule in self.rules.values():
            by[rule.get("status") if rule.get("status") in RULE_STATUS else "ohne status"] += 1
        reviewed = sum(1 for r in self.rules.values() if r.get("geprueft"))
        parts = [f"{n} {s}" for s, n in by.items() if n]
        return f"Regeln: {', '.join(parts)}, {reviewed} von Menschen geprüft"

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

    def _check_scenarios(self) -> None:
        """Real cases may enter the repository only disguised (entscheidungen/0013)."""
        for sid, block in self.blocks["szenario"].items():
            where = f"szenario {sid}"
            made_up = block.get("ausgedacht")
            origin = block.get("herkunft")
            if made_up is True:
                if origin is not None:
                    self.errors.append(f"{where}: herkunft nur bei ausgedacht: false")
                continue
            if made_up is not False:
                self.errors.append(f"{where}: ausgedacht muss true oder false sein")
                continue
            if origin != "verfremdet":
                self.errors.append(
                    f"{where}: ausgedacht: false nur mit herkunft: verfremdet, echte Werte bleiben in der Akte"
                )
                continue
            if block.get("zugestimmt") is not True:
                self.errors.append(f"{where}: ohne Zustimmung der Person (zugestimmt: true)")
            self.errors += [f"{where}: {e}" for e in disguise_problems(block)]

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

    def state(self, rule_id: str, answers: dict, seen: tuple = ()) -> bool | None:
        """Three-valued evaluation while a case is still being asked (entscheidungen/0008).

        True or False if the known answers decide the rule, None if it depends on
        a field that is still missing. A field whose question falls away through
        nur_wenn counts as answered and empty, as in evaluate().
        """
        if rule_id in seen:
            raise ValueError(f"Zirkelbezug: {' -> '.join(seen + (rule_id,))}")
        return eval_node3(
            self.rules[rule_id]["wenn"],
            lambda n: self._value3(n, answers, seen + (rule_id,)),
        )

    def _value3(self, name: str, answers: dict, seen: tuple = ()):
        if name in self.rules:
            result = self.state(name, answers, seen)
            return UNKNOWN if result is None else ("ja" if result else "nein")
        if name in answers:
            return UNKNOWN if self.invalid_answer(name, answers) else self.answer(name, answers)
        condition = self.fields.get(name, {}).get("nur_wenn")
        if condition is None:
            return UNKNOWN
        asked = eval_node3(condition, lambda n: self._value3(n, answers, seen))
        return UNKNOWN if asked is not False else None

    def answer(self, name: str, answers: dict):
        """The answer as the rules spell it: YAML true and false mean ja and nein."""
        value = answers.get(name)
        options = self.fields.get(name, {}).get("optionen") or []
        if isinstance(value, bool) and "ja" in options:
            return "ja" if value else "nein"
        return next((o for o in options if str(o) == str(value).strip().lower()), value)

    def invalid_answer(self, name: str, answers: dict) -> bool:
        """An answer outside the options decides nothing, it must not count as no."""
        options = self.fields.get(name, {}).get("optionen")
        value = self.answer(name, answers)
        return bool(options) and value is not None and value not in options

    def missing_fields(self, node, answers: dict, seen: tuple = ()) -> list[str]:
        """Fields still missing below a condition, through referenced rules."""
        found: list[str] = []
        for cond in iter_conditions(node):
            name = CONDITION.match(str(cond)).group(1)
            if name in self.rules:
                if name not in seen and self.state(name, answers) is None:
                    found += self.missing_fields(self.rules[name]["wenn"], answers, seen + (name,))
            elif self._value3(name, answers) is UNKNOWN:
                found.append(name)
        return list(dict.fromkeys(found))

    def _value(self, name: str, answers: dict, seen: tuple):
        if name in self.rules:
            return "ja" if self.evaluate(name, answers, seen) else "nein"
        return self.answer(name, answers)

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
        outcomes: dict[str, set] = {}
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
            for rid, expected in case.get("erwartet", {}).items():
                outcomes.setdefault(rid, set()).add(expected)
        for rid in self.switches:
            missing = {"ja", "nein"} - outcomes.get(rid, set())
            if missing:
                self.errors.append(
                    f"regel {rid}: Weiche ohne Testfall mit Ergebnis {' und '.join(sorted(missing))}"
                )
        return passed, failed


def _squash(text: str) -> str:
    text = re.sub(r"\[\d+\]", "", text)  # sentence numbers in snapshots
    return re.sub(r"\s+", "", text.replace("\u00ad", ""))


def quote_in_snapshot(module_dir: Path, src: dict, quote: str) -> bool:
    """True if the quote occurs in the stored wording, or if there is none to compare."""
    snap = src.get("schnappschuss")
    file = module_dir / snap["pfad"] if isinstance(snap, dict) and "pfad" in snap else None
    if file is None or not file.is_file():
        return True
    text = file.read_text()
    needle = _squash(quote)
    # PDFs split words at line ends with a hyphen
    return needle in _squash(text) or needle in _squash(re.sub(r"-\n\s*", "", text))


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
    shared = module.meta.get("akte")
    if shared:
        # the module works in a shared case file (Entscheidung 0014), e.g. akte: lohnakte
        if not (REPO_ROOT / "vorlagen" / str(shared) / "akte.yaml").exists():
            module.errors.append(f"modul.yaml: akte: {shared}, aber vorlagen/{shared}/akte.yaml fehlt (Entscheidung 0014)")
    elif not (module.path / "akte-vorlage" / "akte.yaml").exists():
        module.errors.append("akte-vorlage/akte.yaml fehlt (Entscheidung 0003)")


def iter_conditions(node):
    if isinstance(node, dict):
        for child in node.get("alle", []) + node.get("eine", []):
            yield from iter_conditions(child)
    else:
        yield node


# Returned by a lookup for a field that is still missing (entscheidungen/0008)
UNKNOWN = object()


def eval_node(node, lookup) -> bool:
    return eval_node3(node, lookup) is True


def eval_node3(node, lookup) -> bool | None:
    """Kleene logic: None if the result depends on a field the lookup marks UNKNOWN."""
    if isinstance(node, dict):
        if "alle" in node:
            results = [eval_node3(c, lookup) for c in node["alle"]]
            return False if False in results else (None if None in results else True)
        if "eine" in node:
            results = [eval_node3(c, lookup) for c in node["eine"]]
            return True if True in results else (None if None in results else False)
        raise ValueError(f"Knoten ohne alle/eine: {node}")
    match = CONDITION.match(str(node))
    if match is None:
        raise ValueError(f"Bedingung nicht lesbar: {node}")
    name, op, raw = match.groups()
    actual = lookup(name)
    if actual is UNKNOWN:
        return None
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
    lines += ["", "## Herkunft (Entscheidung 0006)", "", module.provenance_summary() + ".", ""]
    lines += [f"- {h}" for h in module.hints] or ["Keine fehlenden Angaben."]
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
        if arg in ("--protokoll", "--hinweise"):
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
        hints = f", {len(module.hints)} Hinweise zur Herkunft" if module.hints else ""
        print(f"  {module.provenance_summary()}{hints}")
        if module.hints and "--hinweise" in argv:
            for hint in module.hints:
                print(f"  ! {hint}")
        elif module.hints:
            print("  (einzeln mit --hinweise)")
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
