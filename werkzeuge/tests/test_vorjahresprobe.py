"""Tests for vorjahresprobe.py with invented documents in the ADDISON layout.

The texts under vorjahresprobe/ are pdftotext output of a payroll program with
all names, numbers and amounts replaced by invented ones (3,000 EUR, tax class
1, private health insurance with a basic contribution of 300 EUR).

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import pytest
import yaml

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import vorjahresprobe as vp  # noqa: E402

FIXTURES = Path(__file__).parent / "vorjahresprobe"
MONTHS = [f"2026-{m:02d}" for m in range(1, 13)]
ANGABEN = {
    "monate": MONTHS,
    "bruttolohn_monat": 3000.00,
    "steuerklasse": 1,
    "kinderfreibetraege": 0,
    "kirchensteuer": "keine",
    "krankenversicherung": "privat",
    "pkv_basisbeitrag_monat": 300,
    "geburtsjahr": 1990,
}


def probe(tmp_path: Path, **changes) -> Path:
    folder = tmp_path / "akte" / "vorjahresprobe" / "2026"
    assert vp.cmd_read(FIXTURES, folder, "addison-lohn") == 0
    (folder / "angaben.yaml").write_text(
        yaml.safe_dump({**ANGABEN, **changes}, allow_unicode=True)
    )
    return folder


def test_reads_all_documents_without_model(tmp_path):
    folder = tmp_path / "p"
    assert vp.cmd_read(FIXTURES, folder, "addison-lohn") == 0
    alt = yaml.safe_load((folder / "alt.yaml").read_text())
    assert alt["jahr"] == 2026
    month = alt["monate"]["2026-03"]
    assert month["steuerklasse"] == 1
    assert month["kirchensteuer_merkmal"] == "keine"
    assert month["steuerbrutto"] == "3000.00"
    assert month["lohnsteuer"] == "378.25"
    assert month["steuerabzuege"] == "378.25"
    assert month["netto"] == "2671.75"
    assert alt["anmeldungen"]["2026-03"]["kz42"] == "378.25"
    assert alt["anmeldungen"]["2026-03"]["kz86"] == 1
    sums = {s["quelle"]: s for s in alt["jahressummen"]}
    assert sums["lohnjournal-kumuliert-2026-03.txt"]["lohnsteuer"] == "1134.75"
    assert sums["verdienstabrechnung-2026-03.txt"]["steuerbrutto"] == "9000.00"
    assert all(c["ok"] for c in alt["plausibilitaet"])
    assert alt["gelesen"]["bestaetigt"] is False


def test_matching_case_has_no_deviation(tmp_path, capsys):
    folder = probe(tmp_path)
    assert vp.cmd_compare(folder, None) == 0
    out = capsys.readouterr().out
    assert "6 von 6 gleich" in out
    # The status for the agent carries no amounts.
    for amount in ("378", "3000", "3.000", "1134", "1.134"):
        assert amount not in out
    view = tmp_path / "akte" / "ansichten" / "vorjahresprobe-2026.html"
    assert "378,25" in view.read_text()
    proposal = yaml.safe_load((folder / "abdeckung-vorschlag.yaml").read_text())
    assert proposal["ergebnis"]["gleich"] == 1
    assert "378" not in (folder / "abdeckung-vorschlag.yaml").read_text()


def test_wrong_tax_class_is_flagged_as_input_error(tmp_path, capsys):
    folder = probe(tmp_path, steuerklasse=3)
    assert vp.cmd_compare(folder, None) == 1
    ergebnis = yaml.safe_load((folder / "ergebnis.yaml").read_text())
    assert ergebnis["abweichungen"]["2026-03"] == {
        "vermutung": "erfassung",
        "eingaben": ["steuerklasse"],
    }


def test_wrong_contribution_stays_open(tmp_path):
    folder = probe(tmp_path, pkv_basisbeitrag_monat=400)
    assert vp.cmd_compare(folder, None) == 1
    ergebnis = yaml.safe_load((folder / "ergebnis.yaml").read_text())
    assert ergebnis["abweichungen"]["2026-03"]["vermutung"] == "offen"


def test_inputs_from_result_are_reported(tmp_path, capsys):
    folder = probe(tmp_path, aus_ergebnis={"pkv_basisbeitrag_monat": "zurückgerechnet"})
    vp.cmd_compare(folder, None)
    assert "nicht unabhängig geprüft: pkv_basisbeitrag_monat" in capsys.readouterr().out


def test_change_during_year_applies_from_its_month():
    base = {**ANGABEN, "aenderungen": {"2026-07": {"steuerklasse": 3}}}
    assert vp.inputs_for(base, "2026-06")["steuerklasse"] == 1
    assert vp.inputs_for(base, "2026-07")["steuerklasse"] == 3
    assert "aenderungen" not in vp.inputs_for(base, "2026-12")


def rows(diffs: dict[str, str]) -> list:
    return [
        vp.Row(m, "lohnsteuer", Decimal("100.00"), Decimal("100.00") + Decimal(d), "x")
        for m, d in diffs.items()
    ]


def test_classify_change_rounding_and_open():
    change = {"2026-10": "0", "2026-11": "-3.40", "2026-12": "-3.40"}
    assert vp.classify(rows(change), {}) == {
        "2026-11": "aenderung_im_jahr",
        "2026-12": "aenderung_im_jahr",
    }
    assert vp.classify(rows({"2026-10": "0.01"}), {}) == {"2026-10": "rundung"}
    jumping = {"2026-10": "1.00", "2026-11": "2.00"}
    assert set(vp.classify(rows(jumping), {}).values()) == {"offen"}


def test_total_line_must_match_person_rows(tmp_path):
    text = (FIXTURES / "lohnjournal-kumuliert-2026-03.txt").read_text()
    broken = text.replace(
        "Summen:" + text.split("Summen:")[1].split("\n")[0],
        "Summen:"
        + text.split("Summen:")[1].split("\n")[0].replace("1.134,75", "1.134,76"),
    )
    with pytest.raises(vp.LeseFehler):
        vp.read_journal_cumulated(broken)


def test_unknown_document_is_listed_not_guessed(tmp_path):
    (tmp_path / "brief.txt").write_text("Sehr geehrte Damen und Herren,\n" * 5)
    docs, skipped = vp.read_sources(tmp_path, "addison-lohn")
    assert docs == []
    assert "Dokumentart nicht in der Vorlage" in skipped[0]


def test_waiver_counts_only_with_clean_plausibility():
    ok = {"gelesen": {"bestaetigt": "verzichtet"}, "plausibilitaet": [{"ok": True}]}
    bad = {"gelesen": {"bestaetigt": "verzichtet"}, "plausibilitaet": [{"ok": False}]}
    assert vp.confirmation(ok) == "verzichtet"
    assert vp.confirmation(bad) == "nein"
    assert vp.confirmation({"gelesen": {"bestaetigt": True}}) == "ja"


def test_month_under_known_gap_is_not_covered(tmp_path, capsys):
    folder = probe(tmp_path, pkv_basisbeitrag_monat=400, sonderverguetungen="ja")
    assert vp.cmd_compare(folder, None) == 1
    out = capsys.readouterr().out
    assert "Lücke sonderverguetungen (bekannt)" in out
    ergebnis = yaml.safe_load((folder / "ergebnis.yaml").read_text())
    assert ergebnis["abweichungen"]["2026-03"]["vermutung"] == "nicht_abgedeckt"
    assert ergebnis["luecken"] == {"sonderverguetungen": MONTHS}
    proposal = yaml.safe_load((folder / "abdeckung-vorschlag.yaml").read_text())
    assert proposal["ergebnis"]["offen"] == 0
    assert proposal["ergebnis"]["nicht_abgedeckt"] == 1
    assert proposal["luecken"] == ["sonderverguetungen"]


def test_gap_is_named_even_when_amounts_match(tmp_path, capsys):
    folder = probe(tmp_path, sonderverguetungen="ja")
    assert vp.cmd_compare(folder, None) == 0
    assert "zählt nicht als Abdeckung" in capsys.readouterr().out
    view = tmp_path / "akte" / "ansichten" / "vorjahresprobe-2026.html"
    assert "sonderverguetungen" in view.read_text()


def test_gap_from_a_change_applies_from_its_month():
    module = vp.Module(vp.DEFAULT_MODULE)
    base = {**ANGABEN, "aenderungen": {"2026-10": {"weitere_beschaeftigte": "ja"}}}
    gaps = vp.gaps_by_month(module, base, MONTHS)
    assert sorted(gaps) == ["2026-10", "2026-11", "2026-12"]
    assert gaps["2026-10"] == ["weitere-beschaeftigte"]


def module_with_coverage(tmp_path: Path, block: dict) -> list[str]:
    import shutil

    import pruefen

    target = tmp_path / "modul"
    shutil.copytree(vp.DEFAULT_MODULE, target)
    with (target / "abdeckung.md").open("a") as f:
        f.write("\n```yaml schwarm:abdeckung\n" + yaml.safe_dump(block, allow_unicode=True) + "```\n")
    module = pruefen.Module(target)
    module.check_references()
    return module.errors


def test_proposal_needs_consent_before_it_passes_the_check(tmp_path):
    folder = probe(tmp_path)
    assert vp.cmd_compare(folder, None) == 0
    proposal = yaml.safe_load((folder / "abdeckung-vorschlag.yaml").read_text())
    assert proposal["zugestimmt"] is False
    proposal["id"] = "probe-2026-99"
    errors = module_with_coverage(tmp_path / "a", proposal)
    assert any("ohne Zustimmung" in e for e in errors)
    proposal["zugestimmt"] = True
    assert module_with_coverage(tmp_path / "b", proposal) == []


def test_coverage_rejects_features_the_module_does_not_allow(tmp_path):
    folder = probe(tmp_path)
    vp.cmd_compare(folder, None)
    proposal = yaml.safe_load((folder / "abdeckung-vorschlag.yaml").read_text())
    proposal.update(id="probe-2026-98", zugestimmt=True)
    proposal["merkmale"]["bundesland"] = "sachsen"
    proposal["merkmale"]["kirchensteuer"] = "ev"
    errors = module_with_coverage(tmp_path / "c", proposal)
    assert any("'bundesland' nicht in abdeckung_merkmale" in e for e in errors)
    assert any("Wert 'ev'" in e for e in errors)
