"""Provenance checks in pruefen.py (entscheidungen/0006).

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import quelle_sichern  # noqa: E402
from pruefen import Module  # noqa: E402

WORDING = "§ 1 Beispiel\n\n(1) [1] Der Arbeitgeber meldet jeden Monat an.\n"


def make_module(
    tmp_path: Path, rules: str, extra: str = "", snapshot: str = WORDING
) -> Module:
    (tmp_path / "modul.yaml").write_text(
        "id: test\ntitel: Test\nart: meldung\nreifegrad: 1\nstand: 2026-12-26\n"
    )
    (tmp_path / "quellen").mkdir()
    (tmp_path / "quellen" / "gesetz-1.txt").write_text(snapshot)
    digest = hashlib.sha256(WORDING.encode()).hexdigest()
    (tmp_path / "quellen.md").write_text(
        "```yaml schwarm:quelle\nid: gesetz-1\ntitel: § 1 Beispielgesetz\nurl: https://example.org\n"
        "fassung: Stand 2026\nart: gesetz\nveroeffentlichung: zuletzt geändert durch G v. 1.1.2026\n"
        f"abgerufen: '2026-12-26'\nschnappschuss: {{pfad: quellen/gesetz-1.txt, sha256: {digest}}}\n```\n"
        "\n```yaml schwarm:quelle\nid: buch\ntitel: Kommentar\nurl: https://example.org/k\n"
        "fassung: 2026\nart: fachliteratur\nabgerufen: '2026-12-26'\n```\n"
    )
    (tmp_path / "fragen.md").write_text(
        "```yaml schwarm:frage\nid: monatlich\ntyp: ja_nein\nebene: stamm\nfrage: Monatlich?\n```\n"
    )
    (tmp_path / "regeln.md").write_text(rules + extra)
    module = Module(tmp_path)
    module.check_references()
    return module


def rule(body: str) -> str:
    return f"```yaml schwarm:regel\nid: r\nwenn:\n  alle:\n    - monatlich == ja\n{body}```\n"


BELEG = '  - {quelle: gesetz-1, fundstelle: "Abs. 1 Satz 1", zitat: "Der Arbeitgeber meldet jeden Monat an."}\n'
REASONING = (
    "\n```yaml schwarm:begruendung\nid: b\nthese: T\nschritte:\n"
    '  - aussage: A\n    beleg: {quelle: gesetz-1, fundstelle: "Abs. 1"}\n'
    "  - aussage: S\n    schluss: true\n```\n"
)


def test_belegt_with_matching_quote_is_clean(tmp_path):
    m = make_module(tmp_path, rule("status: belegt\nbelege:\n" + BELEG))
    assert m.errors == [] and m.hints == []
    assert "1 belegt" in m.provenance_summary()


def test_quote_not_in_snapshot_is_an_error(tmp_path):
    wrong = BELEG.replace("jeden Monat", "jedes Quartal")
    m = make_module(tmp_path, rule("status: belegt\nbelege:\n" + wrong))
    assert any("Zitat steht nicht im Schnappschuss" in e for e in m.errors)


def test_changed_snapshot_is_an_error(tmp_path):
    m = make_module(
        tmp_path,
        rule("status: belegt\nbelege:\n" + BELEG),
        snapshot=WORDING + "geändert\n",
    )
    assert any("passt nicht zu sha256" in e for e in m.errors)


def test_missing_status_is_only_a_hint(tmp_path):
    m = make_module(tmp_path, rule("quellen: [gesetz-1]\n"))
    assert m.errors == []
    assert any("ohne status" in h for h in m.hints)


def test_belegt_on_literature_only_is_an_error(tmp_path):
    beleg = '  - {quelle: buch, fundstelle: "Rn. 3"}\n'
    m = make_module(tmp_path, rule("status: belegt\nbelege:\n" + beleg))
    assert any("höchstens ausgelegt" in e for e in m.errors)


def test_ausgelegt_needs_reasoning(tmp_path):
    m = make_module(tmp_path, rule("status: ausgelegt\nquellen: [gesetz-1]\n"))
    assert any("braucht eine begruendung" in e for e in m.errors)


def test_ausgelegt_with_reasoning_is_clean(tmp_path):
    m = make_module(tmp_path, rule("status: ausgelegt\nbegruendung: b\n"), REASONING)
    assert m.errors == []


def test_vermutet_needs_open_question(tmp_path):
    m = make_module(tmp_path, rule("status: vermutet\nbegruendung: b\n"), REASONING)
    assert any("vermutet braucht eine Begründung mit offen" in e for e in m.errors)


def test_reasoning_cycle_is_an_error(tmp_path):
    cycle = (
        "\n```yaml schwarm:begruendung\nid: x\nthese: T\nschritte:\n  - aussage: A\n    verweis: y\n```\n"
        "\n```yaml schwarm:begruendung\nid: y\nthese: T\nschritte:\n  - aussage: A\n    verweis: x\n```\n"
    )
    m = make_module(tmp_path, rule("status: ausgelegt\nbegruendung: x\n"), cycle)
    assert any("im Kreis" in e for e in m.errors)


@pytest.mark.parametrize(
    "seen, stale", [(None, True), ("0000", True), ("current", False)]
)
def test_review_note_goes_stale_with_new_snapshot(tmp_path, seen, stale):
    digest = hashlib.sha256(WORDING.encode()).hexdigest()
    note = "geprueft:\n  - {von: jemand, am: 2026-12-26, gegen: gesetz-1"
    if seen:
        note += f", schnappschuss: '{digest[:12] if seen == 'current' else seen}'"
    m = make_module(tmp_path, rule("status: belegt\nbelege:\n" + BELEG + note + "}\n"))
    assert any("ältere Fassung" in h for h in m.hints) is stale
    assert "1 von Menschen geprüft" in m.provenance_summary()


def test_short_stand_names_last_and_pending_acts():
    stand = (
        "Neuf Neugefasst durch Bek. v. 8.10.2009 I 3366; Stand zuletzt geändert durch Art. 3 G v. 8.12.2026 I Nr. 371; "
        "Hinweis Änderung durch Art. 1 G v. 21.12.2026 I Nr. 408 mWv 1.1.2027 noch nicht berücksichtigt"
    )
    assert quelle_sichern.short_stand(stand) == (
        "zuletzt geändert durch Art. 3 G v. 8.12.2026 (BGBl. I Nr. 371); "
        "noch nicht eingearbeitet: G v. 21.12.2026 (BGBl. I Nr. 408)"
    )


def test_xml_text_numbers_sentences():
    fragment = '<P>(1) <SUP class="Rec">1</SUP>Erster Satz. <SUP class="Rec">2</SUP>Zweiter.</P>'
    assert quelle_sichern.xml_text(fragment) == "(1) [1] Erster Satz. [2] Zweiter.\n"


def test_documents_carry_provenance(tmp_path):
    import lohnbelege

    example = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"
    out = tmp_path / "belege"
    assert lohnbelege.main([str(example), str(out)]) == 0
    for name in ("2027-01_ausfuellhilfe.md", "2027-01_verdienstabrechnung.md", "lohnkonto-2027.md"):
        text = (out / name).read_text()
        assert "## Herkunft" in text
        assert "| `anmeldung_monatlich` | belegt | § 41a EStG: Abs. 2 Satz 1" in text
        # the note always says whether a human checked the rules, whatever the current state
        assert re.search(r"Kein Mensch hat diese Regeln bisher|\d+ von \d+ Regeln hat ein Mensch", text)
