"""Unknown fields in an input file give warnings (Programmumfang und Grenzen).

The calculator still computes and marks the result as "unter Vorbehalt".
lohnbelege.py books only after an explicit --trotz-warnung. Test cases in
rechenfaelle/ must not have unknown fields at all.

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

from decimal import Decimal
import sys
from pathlib import Path

import pytest
import yaml

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import lohnbelege  # noqa: E402
import lohnsteuer  # noqa: E402
from lohnsteuer import InputError, check_cases, compute, report  # noqa: E402

EXAMPLE = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"


def example(**changes) -> dict:
    data = yaml.safe_load(EXAMPLE.read_text())
    data.update(changes)
    return data


def warnings_of(data: dict) -> list[str]:
    return [w for r in compute(data) for w in r.warnings]


def write(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "angaben.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True))
    return path


def test_example_has_no_warnings():
    assert warnings_of(example()) == []


def test_notes_are_allowed():
    assert warnings_of(example(notizen="Gehalt seit Januar angepasst")) == []


def test_typo_suggests_known_field():
    data = example()
    data["kirchensteur"] = data.pop("kirchensteuer")
    (w,) = warnings_of(data)
    assert "Meintest du 'kirchensteuer'" in w


@pytest.mark.parametrize(
    "field, what",
    [
        ("dienstwagen_listenpreis", "Dienstwagen"),
        ("faktor", "Faktorverfahren"),
    ],
)
def test_unsupported_case_names_limit(field, what):
    (w,) = warnings_of(example(**{field: 1000}))
    assert what in w and "Steuerbüro" in w


def test_unknown_nested_field():
    data = example()
    data["arbeitnehmer"]["steuerid"] = "00000000000"
    (w,) = warnings_of(data)
    assert "arbeitnehmer.steuerid" in w and "arbeitnehmer.steuer_id" in w


def test_group_that_is_no_group_is_an_error():
    with pytest.raises(InputError, match="Gruppe"):
        compute(example(arbeitgeber="Muster GmbH"))


def test_result_with_warnings_is_marked_twice():
    clean = compute(example())
    warned = compute(example(dienstwagen=1, xyz=2))
    assert warned[0].wage_tax == clean[0].wage_tax
    text = report(warned)
    assert text.count("Ergebnis unter Vorbehalt") == 2
    assert "dienstwagen" in text and "xyz" in text
    assert "Vorbehalt" not in report(clean)


def test_calculator_exit_codes(tmp_path: Path, capsys):
    assert lohnsteuer.main([str(write(tmp_path, example()))]) == 0
    assert lohnsteuer.main([str(write(tmp_path, example(xyz=1)))]) == 2
    assert "Zu zahlen an das Finanzamt" in capsys.readouterr().out


def test_payroll_documents_stop_without_confirmation(tmp_path: Path, capsys):
    out = tmp_path / "belege"
    assert (
        lohnbelege.main([str(write(tmp_path, example(tantieme=5000))), str(out)]) == 1
    )
    assert "--trotz-warnung" in capsys.readouterr().out
    assert not out.exists()


def test_payroll_documents_with_confirmation_carry_note(tmp_path: Path):
    out = tmp_path / "belege"
    path = write(tmp_path, example(kostenstelle=4))
    assert lohnbelege.main([str(path), str(out), "--trotz-warnung"]) == 0
    slip = next(out.glob("*_verdienstabrechnung.md")).read_text()
    aid = next(out.glob("*_ausfuellhilfe.md")).read_text()
    journal = (out / "lohnjournal-2027.csv").read_text()
    for text in (slip, aid):
        assert "Mit Warnungen erstellt" in text and "kostenstelle" in text
    assert "mit Warnungen erstellt" in journal


def test_test_cases_must_be_clean(tmp_path: Path):
    module = tmp_path / "modul"
    (module / "rechenfaelle").mkdir(parents=True)
    case = {"abrechnung": example(xyz=1), "erwartet": {}}
    (module / "rechenfaelle" / "fall.yaml").write_text(yaml.safe_dump(case))
    _, failed, errors = check_cases(module)
    assert failed == 1 and "xyz" in errors[0]


@pytest.mark.parametrize("field", ["tantieme", "bonus", "weihnachtsgeld"])
def test_bonus_like_fields_point_to_sonstiger_bezug(field):
    (w,) = warnings_of(example(**{field: 1000}))
    assert "sonstiger_bezug" in w


def test_sonstiger_bezug_is_known_and_taxed_separately():
    data = example(sonstiger_bezug={"bezeichnung": "Tantieme 2025", "betrag": 6000})
    data.pop("monate", None)
    data["monat"] = "2026-11"
    (r,) = compute(data)
    assert not r.warnings
    assert r.bonus == Decimal("6000.00") and r.bonus_wage_tax > 0
    assert r.total_wage_tax == r.wage_tax + r.bonus_wage_tax


def test_sonstiger_bezug_needs_a_single_month():
    data = example(sonstiger_bezug={"bezeichnung": "Tantieme", "betrag": 1})
    data.pop("monat", None)
    data["monate"] = ["2026-10", "2026-11"]
    with pytest.raises(InputError, match="genau einem Monat"):
        compute(data)



def test_bonus_has_its_own_wage_type_and_is_paid_out():
    import lohnkonto as lk

    amounts = lk.amounts_for_month(
        {"bruttolohn_monat": 4000}, Decimal("100"), Decimal("0"), Decimal("0"), Decimal("1000")
    )
    assert amounts["1200"] == Decimal("1000.00")
    assert amounts["9900"] == Decimal("4900.00")
    assert lk.WAGE_TYPES["1200"].tax_key == "3" and lk.WAGE_TYPES["1200"].taxable
