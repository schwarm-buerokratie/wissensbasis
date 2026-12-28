"""Tests for lohnbelege.py and lohn_dls.py with the invented example.

Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import csv
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

import pytest
import yaml

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import lohn_dls  # noqa: E402
import lohnbelege  # noqa: E402
import lohnkonto as lk  # noqa: E402

EXAMPLE = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"


def variant(tmp: Path, name: str, **changes) -> Path:
    data = yaml.safe_load(EXAMPLE.read_text())
    data.update(changes)
    path = tmp / f"{name}.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True))
    return path


@pytest.fixture
def booked(tmp_path: Path) -> Path:
    out = tmp_path / "belege"
    assert lohnbelege.main([str(EXAMPLE), str(out)]) == 0
    return out


def test_first_run_books_month(booked: Path):
    rows = lk.read(booked / "lohnjournal-2027.csv")
    assert {r["abr_zahl"] for r in rows} == {"1"}
    assert lk.total(rows, "9000") > 0
    assert (booked / "lohnkonto-2027.md").exists()
    assert not lk.verify(booked / "lohnjournal-2027.csv", lk.JOURNAL_COLUMNS)


def test_rerun_unchanged_appends_nothing(booked: Path):
    before = (booked / "lohnjournal-2027.csv").read_text()
    assert lohnbelege.main([str(EXAMPLE), str(booked)]) == 0
    assert (booked / "lohnjournal-2027.csv").read_text() == before


def test_changed_month_needs_correction_flag(booked: Path, tmp_path: Path):
    raised = variant(tmp_path, "mehr", bruttolohn_monat=5100.00)
    before = (booked / "lohnjournal-2027.csv").read_text()
    assert lohnbelege.main([str(raised), str(booked)]) == 1
    assert (booked / "lohnjournal-2027.csv").read_text() == before


def test_correction_appends_difference(booked: Path, tmp_path: Path):
    raised = variant(tmp_path, "mehr", bruttolohn_monat=5100.00)
    assert (
        lohnbelege.main(
            [str(raised), str(booked), "--korrektur", "--zahltag", "2027-02-26"]
        )
        == 0
    )
    rows = lk.read(booked / "lohnjournal-2027.csv")
    second = [r for r in rows if r["abr_zahl"] == "2"]
    assert lk.total(second, "1000") == Decimal("100.00")
    assert lk.total(rows, "1000") == Decimal("5100.00")
    assert (booked / "2027-01_korrektur-2.md").exists()
    # R 41c.1 Abs. 4 LStR: the difference goes into the next payment's Anmeldung
    assert second[0]["anm_ztr"] == "2"
    assert "ja (1 eintragen)" not in (booked / "2027-02_ausfuellhilfe.md").read_text()


def test_correction_as_amended_filing_only_on_request(booked: Path, tmp_path: Path):
    raised = variant(tmp_path, "mehr", bruttolohn_monat=5100.00)
    args = [str(raised), str(booked), "--korrektur", "--berichtigen", "--zahltag", "2027-02-26"]
    assert lohnbelege.main(args) == 0
    assert "ja (1 eintragen)" in (booked / "2027-01_ausfuellhilfe.md").read_text()


def test_tampering_is_detected(booked: Path):
    path = booked / "lohnjournal-2027.csv"
    text = path.read_text()
    first_tax = next(r["betrag"] for r in lk.read(path) if r["la_nr"] == "9000")
    path.write_text(text.replace(f",{first_tax},", ",1.00,", 1))
    assert lk.verify(path, lk.JOURNAL_COLUMNS)
    assert lohnbelege.main(["--pruefen", str(booked)]) == 1


def test_draft_without_pay_date_books_nothing(tmp_path: Path):
    draft = variant(tmp_path, "entwurf", zahltag="offen")
    out = tmp_path / "entwurf"
    assert lohnbelege.main([str(draft), str(out)]) == 0
    assert not (out / "lohnjournal-2027.csv").exists()
    assert "Entwurf" in (out / "2027-01_verdienstabrechnung.md").read_text()


def test_dls_export_matches_index(booked: Path, tmp_path: Path):
    target = tmp_path / "dls"
    assert lohn_dls.main([str(booked), "2027", str(target)]) == 0
    root = ET.parse(target / "2027" / "index.xml").getroot()
    tables = list(root.iter("Table"))
    assert len(tables) == 7
    for t in tables:
        columns = len(t.find("VariableLength").findall("VariableColumn"))
        raw = (target / "2027" / t.findtext("URL")).read_bytes()
        assert b"\r\n" in raw
        rows = list(csv.reader(raw.decode("cp1252").splitlines(), delimiter=";"))
        assert rows, t.findtext("URL")
        assert {len(r) for r in rows} == {columns}, t.findtext("URL")


def test_dls_wage_account_sums(booked: Path, tmp_path: Path):
    target = tmp_path / "dls"
    lohn_dls.main([str(booked), "2027", str(target)])
    fields = [f["feld"] for f in lohn_dls.load_fields("2027.1")["lohnkontendaten.csv"]]
    raw = (target / "2027" / "lohnkontendaten.csv").read_bytes().decode("cp1252")
    row = dict(zip(fields, next(csv.reader(raw.splitlines(), delimiter=";"))))
    journal = lk.read(booked / "lohnjournal-2027.csv")
    assert row["LSt_vor_JA"] == f"{lk.total(journal, '9000')}".replace(".", ",")
    assert row["St_Brutto"] == "5000,00"
    assert row["Zahl_Datum"] == "28.01.2027"
