"""Checks for schwarm:unterlage blocks and unread blocks in pruefen.py (entscheidungen/0011).

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
from pruefen import Module  # noqa: E402

LOHN = TOOLS.parent / "module" / "lohnsteuer-anmeldung"
GOOD = (
    "id: vertrag\nwas: Arbeitsvertrag\ngilt_fuer: alle\nzufuehrung: person\ntakt: anlass\n"
    "herkunft: erfahrung\nnachweis: vertrag\nwofuer: [bruttolohn_monat]\n"
)


def make_module(tmp_path: Path, documents: str) -> Module:
    (tmp_path / "modul.yaml").write_text(
        "id: test\ntitel: Test\nart: meldung\nreifegrad: 1\nstand: 2026-12-28\n"
    )
    (tmp_path / "fristen-nachweise.md").write_text(
        "```yaml schwarm:nachweis\nid: vertrag\nwas: Vertrag\n```\n"
    )
    (tmp_path / "unterlagen.md").write_text(documents)
    module = Module(tmp_path)
    module.check_references()
    return module


def block(body: str) -> str:
    return f"```yaml schwarm:unterlage\n{body}```\n"


def test_good_document_is_clean(tmp_path: Path):
    m = make_module(tmp_path, block(GOOD))
    assert m.errors == [] and m.hints == []


@pytest.mark.parametrize(
    "change, message",
    [
        (("gilt_fuer: alle", "gilt_fuer: chefin"), "gilt_fuer"),
        (("zufuehrung: person", "zufuehrung: post"), "zufuehrung"),
        (("takt: anlass", "takt: woechentlich"), "takt"),
        (("nachweis: vertrag", "nachweis: fehlt"), "nachweis 'fehlt'"),
        (("wofuer: [bruttolohn_monat]", "wofuer: bruttolohn_monat"), "Liste"),
    ],
)
def test_wrong_values_are_errors(tmp_path: Path, change, message):
    m = make_module(tmp_path, block(GOOD.replace(*change)))
    assert any(message in e for e in m.errors), m.errors


def test_missing_origin_is_a_hint(tmp_path: Path):
    m = make_module(tmp_path, block(GOOD.replace("herkunft: erfahrung\n", "")))
    assert m.errors == [] and any("herkunft" in h for h in m.hints)


def test_missing_closing_fence_is_reported(tmp_path: Path):
    text = (
        "```yaml schwarm:unterlage\n"
        + GOOD
        + block(GOOD.replace("vertrag\nwas", "zwei\nwas"))
    )
    m = make_module(tmp_path, text)
    assert any("Codezaun" in e for e in m.errors), m.errors


def test_payroll_module_documents():
    m = Module(LOHN)
    m.check_references()
    docs = m.blocks["unterlage"]
    assert not m.errors
    assert {"arbeitsvertrag", "jahresabschluss", "elstam"} <= set(docs)
    assert {d["gilt_fuer"] for d in docs.values()} == {"alle", "ggf", "beschaeftigte"}
    # the nachweis that a missing fence used to hide is read again
    assert "geschaeftsfuehrervertrag" in m.blocks["nachweis"]
