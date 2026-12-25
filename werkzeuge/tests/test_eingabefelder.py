"""Unknown fields in an input file stop the calculation (Programmumfang und Grenzen).

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import lohnbelege  # noqa: E402
from lohnsteuer import InputError, compute  # noqa: E402

EXAMPLE = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"


def example(**changes) -> dict:
    data = yaml.safe_load(EXAMPLE.read_text())
    data.update(changes)
    return data


def test_example_passes():
    assert compute(example())


def test_notes_are_allowed():
    assert compute(example(notizen="Gehalt seit Januar angepasst"))


def test_typo_suggests_known_field():
    data = example()
    data["kirchensteur"] = data.pop("kirchensteuer")
    with pytest.raises(InputError, match="Meintest du 'kirchensteuer'"):
        compute(data)


@pytest.mark.parametrize(
    "field, what",
    [
        ("dienstwagen_listenpreis", "Dienstwagen"),
        ("tantieme", "Tantiemen"),
        ("weihnachtsgeld", "Einmalzahlungen"),
        ("faktor", "Faktorverfahren"),
    ],
)
def test_unsupported_case_names_limit(field, what):
    with pytest.raises(InputError, match=what) as exc:
        compute(example(**{field: 1000}))
    assert "Steuerbüro" in str(exc.value)


def test_unknown_nested_field():
    data = example()
    data["arbeitnehmer"]["steuerid"] = "00000000000"
    with pytest.raises(InputError, match=r"arbeitnehmer\.steuerid.*arbeitnehmer\.steuer_id"):
        compute(data)


def test_all_problems_reported_at_once():
    with pytest.raises(InputError) as exc:
        compute(example(dienstwagen=1, xyz=2))
    assert "dienstwagen" in str(exc.value) and "xyz" in str(exc.value)


def test_payroll_documents_stop_too(tmp_path: Path):
    path = tmp_path / "angaben.yaml"
    path.write_text(yaml.safe_dump(example(tantieme=5000), allow_unicode=True))
    out = tmp_path / "belege"
    assert lohnbelege.main([str(path), str(out)]) != 0
    assert not (out / "lohnjournal-2027.csv").exists()
