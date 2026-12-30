"""Selecting rules for a case and checks for switches (entscheidungen/0008).

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import regeln_fuer_fall  # noqa: E402
from pruefen import Module  # noqa: E402

MODULE_DIR = TOOLS.parent / "module" / "lohnsteuer-anmeldung"
FULL = {
    "rechtsform": "ug",
    "beteiligung_prozent": 100,
    "weitere_beschaeftigte": "nein",
    "rentenversicherungspflichtig": "nein",
    "sonderverguetungen": "nein",
    "tantieme": "nein",
    "lohnsteuer_vorjahr": 4200,
    "elster_zertifikat": "ja",
    "elstam_angemeldet": "ja",
    "krankenversicherung": "privat",
    "steuerpflichtiger_kv_zuschuss_monat": 0,
}


def test_full_case_lists_branch_rules():
    result = regeln_fuer_fall.select(Module(MODULE_DIR), FULL)
    assert [s["zustand"] for s in result["weichen"]] == ["trifft zu", "trifft zu"]
    applies = {e["id"] for e in result["zutreffend"]}
    assert "anmeldung_vierteljaehrlich" in applies
    assert "zertifikat_beantragen" in result["nicht_zutreffend"]
    assert result["offen"] == []
    assert result["naechste_frage"] is None


def test_half_asked_case_asks_for_blocking_minority():
    module = Module(MODULE_DIR)
    answers = {"rechtsform": "ug", "beteiligung_prozent": 30}
    assert module.state("beherrschend", answers) is None
    result = regeln_fuer_fall.select(module, answers)
    assert "zutreffend" not in result  # branch rules wait for the switches
    assert result["naechste_frage"]["id"] == "sperrminoritaet"


def test_question_skipped_by_nur_wenn_counts_as_empty():
    module = Module(MODULE_DIR)
    # sperrminoritaet is only asked below 50 %, so with 60 % it is not missing
    assert module.state("beherrschend", {"beteiligung_prozent": 60}) is True
    assert (
        module.missing_fields(
            module.rules["beherrschend"]["wenn"], {"beteiligung_prozent": 60}
        )
        == []
    )


def test_case_ends_at_switch_and_hides_values(capsys):
    case = MODULE_DIR / "testfaelle" / "minderheit-ohne-sperrminoritaet.yaml"
    assert regeln_fuer_fall.main([str(MODULE_DIR), str(case)]) == 3
    out = capsys.readouterr().out
    assert "endet an der Weiche beherrschend" in out
    assert (
        regeln_fuer_fall.main(
            [
                str(MODULE_DIR),
                str(MODULE_DIR / "testfaelle" / "alleingesellschafter-privat.yaml"),
            ]
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "4200" not in out and "250" not in out


def _module_with(tmp_path: Path, old: str, new: str) -> Module:
    target = tmp_path / "modul"
    shutil.copytree(
        MODULE_DIR, target, ignore=shutil.ignore_patterns("lesefassung.html")
    )
    rules = target / "regeln.md"
    text = rules.read_text()
    assert old in text
    rules.write_text(text.replace(old, new, 1))
    module = Module(target)
    module.check_references()
    module.run_tests()
    return module


def test_switch_needs_else_text_and_no_guess(tmp_path):
    module = _module_with(
        tmp_path,
        "id: zertifikat_beantragen\n",
        "id: zertifikat_beantragen\nrolle: weiche\n",
    )
    errors = "\n".join(module.errors)
    assert "regel zertifikat_beantragen: Weiche braucht wenn_nein" in errors


def test_switch_needs_test_cases_for_yes_and_no(tmp_path):
    target = tmp_path / "modul"
    shutil.copytree(MODULE_DIR, target, ignore=shutil.ignore_patterns("lesefassung.html"))
    # the only test case where beherrschend is no
    (target / "testfaelle" / "minderheit-ohne-sperrminoritaet.yaml").unlink()
    module = Module(target)
    module.check_references()
    module.run_tests()
    assert "regel beherrschend: Weiche ohne Testfall mit Ergebnis nein" in module.errors


def test_unknown_role_is_an_error(tmp_path):
    module = _module_with(
        tmp_path, "id: korrektur_2027\n", "id: korrektur_2027\nrolle: wichtig\n"
    )
    assert any("rolle 'wichtig'" in e for e in module.errors)


def test_tantieme_rules_apply():
    answers = {**FULL, "tantieme": "ja"}
    result = regeln_fuer_fall.select(Module(MODULE_DIR), answers)
    applies = {e["id"] for e in result["zutreffend"]}
    assert {"tantieme_zufluss", "tantieme_sonstiger_bezug", "tantieme_jahresablauf"} <= applies


def test_true_and_false_mean_ja_and_nein():
    """Small models write false instead of nein; the case must not be turned away."""
    module = Module(MODULE_DIR)
    plain = {k: {"ja": True, "nein": False}.get(v, v) if isinstance(v, str) else v for k, v in FULL.items()}
    assert plain != FULL
    assert regeln_fuer_fall.select(module, plain) == regeln_fuer_fall.select(module, FULL)


def test_answer_outside_the_options_is_open_not_no():
    result = regeln_fuer_fall.select(Module(MODULE_DIR), {**FULL, "sonderverguetungen": 0})
    assert "ende" not in result and result["naechste_frage"]["id"] == "sonderverguetungen"
    text = regeln_fuer_fall.render(result)
    assert "Ungültige Antwort bei sonderverguetungen" in text and "ja, nein" in text


def test_unreadable_answers_give_a_message(tmp_path, capsys):
    folder = tmp_path / "personen/1/angaben"
    folder.mkdir(parents=True)
    (folder / "stammdaten.yaml").write_text("staende:\n  - ab: 2027-01\n    steuerklasse: 1\n")
    (tmp_path / "liste.yaml").write_text("- a\n")
    (tmp_path / "kaputt.yaml").write_text("a: [\n")
    for path in (folder, tmp_path / "liste.yaml", tmp_path / "kaputt.yaml", tmp_path / "fehlt.yaml"):
        assert regeln_fuer_fall.main([str(MODULE_DIR), str(path)]) == 1
        assert "Angaben nicht lesbar" in capsys.readouterr().out
