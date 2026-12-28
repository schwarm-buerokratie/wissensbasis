"""Tests for lohnangaben.py (entscheidungen/0010) with invented values.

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
import lohnangaben as la  # noqa: E402
import lohnbelege  # noqa: E402
import lohnkonto as lk  # noqa: E402
import regeln_fuer_fall  # noqa: E402
import vorjahresprobe  # noqa: E402
from lohnsteuer import compute_month  # noqa: E402

EXAMPLE = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"
TEMPLATE = (
    TOOLS.parent
    / "module"
    / "lohnsteuer-anmeldung"
    / "akte-vorlage"
    / "angaben"
    / "stammdaten.yaml"
)
FALL = {
    "rechtsform": "ug",
    "beteiligung_prozent": 100,
    "weitere_beschaeftigte": "nein",
    "rentenversicherungspflichtig": "nein",
    "sonderverguetungen": "nein",
    "tantieme": "ja",
    "tantieme_faelligkeit_monate": 1,
    "lohnsteuer_vorjahr": 9000,
}


def first_state() -> dict:
    data = yaml.safe_load(EXAMPLE.read_text())
    for k in ("monat", "zahltag", "elstam_abruf", "geburtsjahr"):
        data.pop(k)
    return {
        "ab": "2027-01",
        "beleg": "Vertrag, ELStAM-Abruf",
        "fall": dict(FALL),
        **data,
    }


def write_case(tmp: Path, *later: dict, months=("2027-01",)) -> Path:
    angaben = tmp / "akte" / "angaben"
    angaben.mkdir(parents=True)
    (angaben / "stammdaten.yaml").write_text(
        yaml.safe_dump({"staende": [first_state(), *later]}, allow_unicode=True)
    )
    for m in months:
        month(angaben, m)
    return angaben


def month(angaben: Path, m: str, **extra) -> Path:
    path = angaben / f"{m}.yaml"
    path.write_text(
        yaml.safe_dump({"monat": m, "zahltag": f"{m}-28", **extra}, allow_unicode=True)
    )
    return path


def book(angaben: Path, m: str, confirm: bool = True) -> int:
    args = [str(angaben / f"{m}.yaml"), str(angaben.parent / "belege" / m[:4])]
    return lohnbelege.main(args + (["--aenderungen-bestaetigt"] if confirm else []))


def test_merge_equals_flat_example(tmp_path: Path):
    angaben = write_case(tmp_path)
    month(angaben, "2027-01", elstam_abruf="2027-01-07")
    r = la.resolve(angaben / "2027-01.yaml")
    flat = yaml.safe_load(EXAMPLE.read_text())
    assert (
        compute_month(r.data, "2027-01").wage_tax
        == compute_month(flat, "2027-01").wage_tax
    )
    assert r.data["arbeitnehmer"] == flat["arbeitnehmer"]
    assert r.origin["steuerklasse"].startswith("stammdaten ab 2027-01")
    assert r.origin["zahltag"] == "2027-01.yaml"


def test_later_state_changes_one_field_of_a_group(tmp_path: Path):
    angaben = write_case(
        tmp_path,
        {"ab": "2027-04", "beleg": "Umzug", "arbeitnehmer": {"ort": "Leipzig"}},
        months=("2027-03", "2027-04"),
    )
    march = la.resolve(angaben / "2027-03.yaml").data
    april = la.resolve(angaben / "2027-04.yaml")
    assert march["arbeitnehmer"]["ort"] == "Dresden"
    assert april.data["arbeitnehmer"]["ort"] == "Leipzig"
    assert april.data["arbeitnehmer"]["nachname"] == "Muster"
    assert "Umzug" in april.origin["arbeitnehmer.ort"]
    assert april.master_since == "2027-04"


def test_abweichend_only_in_its_month(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-02",))
    month(angaben, "2027-01", abweichend={"bruttolohn_monat": 2500})
    assert la.resolve(angaben / "2027-01.yaml").data["bruttolohn_monat"] == 2500
    assert la.resolve(angaben / "2027-02.yaml").data["bruttolohn_monat"] == 5000


@pytest.mark.parametrize(
    "later, extra, message",
    [
        ({"ab": "2027-03", "steuerklasse": 3}, {}, "beleg"),
        ({"ab": "2027-01", "steuerklasse": 3}, {}, "beleg"),
        ({"ab": "2027-3", "beleg": "x"}, {}, "JJJJ-MM"),
        (None, {"steuerklasse": 3}, "gehört in stammdaten.yaml"),
        (None, {"monate": ["2027-01"]}, "genau einen"),
    ],
)
def test_rejects_what_looks_wrong(tmp_path: Path, later, extra, message):
    angaben = write_case(tmp_path, *([later] if later else []))
    month(angaben, "2027-01", **extra)
    with pytest.raises(la.AngabenError, match=message):
        la.resolve(angaben / "2027-01.yaml")


def test_template_is_rejected_until_filled(tmp_path: Path):
    angaben = tmp_path / "angaben"
    angaben.mkdir()
    (angaben / "stammdaten.yaml").write_text(TEMPLATE.read_text())
    month(angaben, "2027-01")
    with pytest.raises(la.AngabenError):
        la.resolve(angaben / "2027-01.yaml")


def test_flat_file_without_stammdaten_unchanged():
    r = la.resolve(EXAMPLE)
    assert r.flat
    assert r.data == yaml.safe_load(EXAMPLE.read_text())


def test_elstam_retrieval_carries_forward(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-02", "2027-03"))
    month(angaben, "2027-01", elstam_abruf="2027-01-07")
    month(angaben, "2027-03", elstam_abruf="2027-03-04")
    feb = la.resolve(angaben / "2027-02.yaml")
    assert str(feb.data["elstam_abruf"]) == "2027-01-07"
    assert feb.origin["elstam_abruf"] == "2027-01.yaml"
    assert la.resolve(angaben / "2027-03.yaml").master_since == "2027-03"


def test_birth_year_from_birth_date():
    flat = yaml.safe_load(EXAMPLE.read_text())
    without = {k: v for k, v in flat.items() if k != "geburtsjahr"}
    old = {**flat, "geburtsjahr": 1950}
    old_by_date = {
        **without,
        "arbeitnehmer": {**flat["arbeitnehmer"], "geburtsdatum": "1950-05-01"},
    }
    assert (
        compute_month(without, "2027-01").pap_inputs
        == compute_month(flat, "2027-01").pap_inputs
    )
    assert compute_month(old_by_date, "2027-01").pap_inputs.get("ALTER1") == 1
    assert any("geburtsjahr" in w for w in compute_month(old, "2027-01").warnings)


def test_annual_values_from_journal_and_states(tmp_path: Path):
    months = [f"2027-{m:02d}" for m in range(1, 9)]
    angaben = write_case(
        tmp_path,
        {
            "ab": "2027-07",
            "beleg": "Gesellschafterbeschluss",
            "bruttolohn_monat": 5500.00,
        },
        months=months,
    )
    for m in months:
        assert book(angaben, m) == 0
    bonus = month(
        angaben,
        "2027-09",
        sonstiger_bezug={"bezeichnung": "Tantieme 2026", "betrag": 3000},
    )
    sb = la.resolve(bonus).data["sonstiger_bezug"]
    # six months at 5000 and two at 5500 booked, September to December at 5500
    assert sb["jahresarbeitslohn"] == Decimal("63000.00")
    assert sb["bisherige_sonstige_bezuege"] == Decimal("0.00")
    assert book(angaben, "2027-09") == 0
    month(angaben, "2027-10")
    assert book(angaben, "2027-10") == 0
    second = month(
        angaben, "2027-11", sonstiger_bezug={"bezeichnung": "Prämie", "betrag": 500}
    )
    sb2 = la.resolve(second).data["sonstiger_bezug"]
    assert sb2["bisherige_sonstige_bezuege"] == Decimal("3000.00")
    assert sb2["jahresarbeitslohn"] == Decimal("66000.00")


def test_unbooked_months_estimated_with_note(tmp_path: Path):
    angaben = write_case(tmp_path)
    bonus = month(
        angaben, "2027-03", sonstiger_bezug={"bezeichnung": "Tantieme", "betrag": 1000}
    )
    r = la.resolve(bonus)
    assert r.data["sonstiger_bezug"]["jahresarbeitslohn"] == Decimal("60000.00")
    assert any("2027-01, 2027-02 nicht im Lohnjournal" in n for n in r.notes)


def test_explicit_annual_value_wins(tmp_path: Path):
    angaben = write_case(tmp_path)
    bonus = month(
        angaben,
        "2027-03",
        sonstiger_bezug={
            "bezeichnung": "Tantieme",
            "betrag": 1000,
            "jahresarbeitslohn": 40000,
        },
    )
    r = la.resolve(bonus)
    assert r.data["sonstiger_bezug"]["jahresarbeitslohn"] == 40000
    assert "abgeleitet" not in r.origin.get("sonstiger_bezug.jahresarbeitslohn", "")


def test_booking_writes_protocol_and_state_month(tmp_path: Path):
    angaben = write_case(
        tmp_path,
        {"ab": "2027-02", "beleg": "ELStAM-Abruf, Kind", "kinderfreibetraege": 0.5},
        months=("2027-01", "2027-02"),
    )
    belege = angaben.parent / "belege" / "2027"
    assert book(angaben, "2027-01") == 0
    assert book(angaben, "2027-02") == 0
    protocol = yaml.safe_load((belege / "2027-02_angaben.yaml").read_text())
    assert protocol["angaben"]["kinderfreibetraege"] == 0.5
    assert "Kind" in protocol["herkunft"]["kinderfreibetraege"]
    rows = lk.read(belege / "stammdaten-2027.csv")
    assert [r["ab_monat"] for r in rows] == ["2027-01", "2027-02"]


def test_retroactive_state_flags_booked_months(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03"))
    assert book(angaben, "2027-01") == 0
    assert book(angaben, "2027-02") == 0
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"].append(
        {"ab": "2027-02", "beleg": "ELStAM rückwirkend", "steuerklasse": 3}
    )
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    notes = la.resolve(angaben / "2027-03.yaml").notes
    assert any("2027-02" in n and "--korrektur" in n for n in notes)
    assert not any("2027-01" in n for n in notes if "passen nicht" in n)


def test_switch_from_fall_stops_booking(tmp_path: Path):
    angaben = write_case(tmp_path)
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["fall"].update(beteiligung_prozent=30, sperrminoritaet="nein")
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    assert book(angaben, "2027-01") == 1
    assert not (angaben.parent / "belege" / "2027" / "lohnjournal-2027.csv").exists()


def test_rules_read_answers_from_stammdaten(tmp_path: Path):
    angaben = write_case(tmp_path)
    answers = regeln_fuer_fall.load_answers(angaben)
    assert answers["beteiligung_prozent"] == 100
    assert answers["krankenversicherung"] == "privat"
    assert "fall" not in answers


def test_vorjahresprobe_merges_groups_field_by_field():
    base = yaml.safe_load(EXAMPLE.read_text())
    base["aenderungen"] = {"2027-05": {"arbeitnehmer": {"ort": "Leipzig"}}}
    data = vorjahresprobe.inputs_for(base, "2027-06")
    assert data["arbeitnehmer"]["ort"] == "Leipzig"
    assert data["arbeitnehmer"]["nachname"] == "Muster"


def test_routine_month_has_no_changes(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02"))
    r = la.resolve(angaben / "2027-02.yaml")
    assert r.changes == []
    assert any("Unterlage elstam" in x for x in r.reminders)
    assert any("sachbezug_nachweis" in x for x in r.reminders)
    assert not any("pkv_beitragsmitteilung" in x for x in r.reminders)
    assert "keine" in la.summary(r)


def test_changes_name_fields_without_amounts(tmp_path: Path):
    angaben = write_case(
        tmp_path,
        {"ab": "2027-03", "beleg": "Beschluss", "bruttolohn_monat": 5500.00, "arbeitnehmer": {"ort": "Leipzig"}},
        months=("2027-02",),
    )
    month(angaben, "2027-03", elstam_abruf="2027-03-04", abweichend={"steuerfreier_sachbezug_monat": 0})
    r = la.resolve(angaben / "2027-03.yaml")
    text = la.summary(r)
    assert "Neuer Stand ab 2027-03: arbeitnehmer.ort, bruttolohn_monat." in text
    assert "ELStAM-Abruf" in text and "abweichend: steuerfreier_sachbezug_monat" in text
    assert "5500" not in text and "Leipzig" not in text
    month(angaben, "2027-04")
    april = la.resolve(angaben / "2027-04.yaml")
    assert any("gilt nicht mehr: steuerfreier_sachbezug_monat" in c for c in april.changes)


def test_first_month_and_new_year_are_changes(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01",))
    changes = la.resolve(angaben / "2027-01.yaml").changes
    assert any("Erster Abrechnungsmonat" in c for c in changes)
    assert any("Kalenderjahr 2027" in c and "vorläufig" in c for c in changes)




def test_booking_a_changed_month_needs_confirmation(tmp_path: Path, capsys):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02"))
    journal = angaben.parent / "belege" / "2027" / "lohnjournal-2027.csv"
    assert book(angaben, "2027-01", confirm=False) == 1
    assert not journal.exists()
    assert "--aenderungen-bestaetigt" in capsys.readouterr().out
    assert book(angaben, "2027-01") == 0
    # a routine month books without confirmation
    assert book(angaben, "2027-02", confirm=False) == 0
    assert lk.last_count(lk.read(journal), "2027-02") == 1


def test_no_monthly_tantieme_or_pkv_reminder(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-02", "2027-12"))
    for m in ("2027-02", "2027-12"):
        r = la.resolve(angaben / f"{m}.yaml")
        assert not any("Tantieme" in x or "pkv" in x for x in r.reminders)
    assert la.resolve(angaben / "2027-02.yaml").changes == []


def test_december_without_closing_is_a_change(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-12",))
    changes = la.resolve(angaben / "2027-12.yaml").changes
    assert any("kein festgestellter Jahresabschluss 2026" in c for c in changes)
    month(angaben, "2027-11", jahresabschluss={"jahr": 2026, "festgestellt": "2027-11-10", "tantieme": 0})
    changes = la.resolve(angaben / "2027-12.yaml").changes
    assert not any("Jahresabschluss" in c or "Tantieme" in c for c in changes)


def test_closing_sets_due_month_and_amount(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-06",))
    month(angaben, "2027-05", jahresabschluss={"jahr": 2026, "festgestellt": "2027-05-20", "tantieme": 3000})
    may = la.resolve(angaben / "2027-05.yaml")
    assert any("mit Tantieme: fällig 2027-06" in c for c in may.changes)
    assert "jahresabschluss" not in may.data
    june = la.resolve(angaben / "2027-06.yaml")
    assert any("in diesem Monat fällig, sonstiger_bezug fehlt" in c for c in june.changes)
    month(angaben, "2027-06", sonstiger_bezug="tantieme")
    june = la.resolve(angaben / "2027-06.yaml")
    assert june.data["sonstiger_bezug"]["betrag"] == 3000
    assert june.data["sonstiger_bezug"]["bezeichnung"] == "Tantieme 2026"
    assert "jahresabschluss 2026" in june.origin["sonstiger_bezug.betrag"]
    assert not any("fehlt" in c for c in june.changes)


def test_missed_due_month_is_flagged_until_booked(tmp_path: Path):
    months = ["2027-05", "2027-06", "2027-07"]
    angaben = write_case(tmp_path, months=months)
    month(angaben, "2027-05", jahresabschluss={"jahr": 2026, "festgestellt": "2027-05-20", "tantieme": 3000})
    assert book(angaben, "2027-05") == 0
    assert book(angaben, "2027-06") == 0  # confirmed although the Tantieme is missing
    july = la.resolve(angaben / "2027-07.yaml")
    assert any("2027-06 fällig und ist nicht abgerechnet" in c for c in july.changes)
    assert book(angaben, "2027-07", confirm=False) == 1


def test_tantieme_without_closing_is_an_error(tmp_path: Path):
    angaben = write_case(tmp_path)
    month(angaben, "2027-01", sonstiger_bezug="tantieme")
    with pytest.raises(la.AngabenError, match="kein festgestellter Jahresabschluss"):
        la.resolve(angaben / "2027-01.yaml")


# Findings of the review on 28.12.2026, one test each


def closing_may(angaben: Path, amount=3000) -> None:
    month(angaben, "2027-05", jahresabschluss={"jahr": 2026, "festgestellt": "2027-05-20", "tantieme": amount})


def test_review_1_paid_tantieme_is_not_taken_again(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03", "2027-04"))
    closing_may(angaben)
    month(angaben, "2027-06", sonstiger_bezug="tantieme")
    for m in ("2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06"):
        assert book(angaben, m) == 0
    month(angaben, "2027-09", sonstiger_bezug="tantieme")
    with pytest.raises(la.AngabenError, match="noch nicht abgerechneter Tantieme"):
        la.resolve(angaben / "2027-09.yaml")
    month(angaben, "2027-09", sonstiger_bezug={"bezeichnung": "Weihnachtsgeld"})
    with pytest.raises(la.AngabenError, match="braucht bezeichnung und betrag"):
        la.resolve(angaben / "2027-09.yaml")
    # the month that holds the Tantieme can be computed again
    assert la.resolve(angaben / "2027-06.yaml").data["sonstiger_bezug"]["betrag"] == 3000


def test_review_2_unknown_months_stop_the_annual_value(tmp_path: Path):
    stamm_first = first_state()
    stamm_first["ab"] = "2027-07"
    stamm_first["arbeitnehmer"]["eintritt"] = "2020-01-01"
    angaben = tmp_path / "angaben"
    angaben.mkdir()
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump({"staende": [stamm_first]}, allow_unicode=True))
    month(angaben, "2027-09", sonstiger_bezug={"bezeichnung": "Tantieme 2026", "betrag": 3000})
    with pytest.raises(la.AngabenError, match="2027-01, .*2027-06 weder gebucht"):
        la.resolve(angaben / "2027-09.yaml")
    stamm_first["arbeitnehmer"]["eintritt"] = "2027-07-01"
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump({"staende": [stamm_first]}, allow_unicode=True))
    sb = la.resolve(angaben / "2027-09.yaml").data["sonstiger_bezug"]
    assert sb["jahresarbeitslohn"] == Decimal("30000.00")


def test_review_3_booked_bonus_keeps_its_annual_value(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03", "2027-04", "2027-07"))
    closing_may(angaben)
    month(angaben, "2027-06", sonstiger_bezug="tantieme")
    for m in ("2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06"):
        assert book(angaben, m) == 0
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"].append({"ab": "2027-10", "beleg": "Beschluss", "bruttolohn_monat": 9000})
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    june = la.resolve(angaben / "2027-06.yaml")
    assert june.data["sonstiger_bezug"]["jahresarbeitslohn"] == Decimal("60000.00")
    assert "aus der Buchung" in june.origin["sonstiger_bezug.jahresarbeitslohn"]
    assert book(angaben, "2027-06", confirm=False) == 0  # rerun: unchanged
    assert not any("passen nicht" in c for c in la.resolve(angaben / "2027-07.yaml").changes)


def test_review_4_stale_months_are_a_change_and_block(tmp_path: Path, capsys):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03"))
    assert book(angaben, "2027-01") == 0
    assert book(angaben, "2027-02") == 0
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"].append({"ab": "2027-02", "beleg": "ELStAM rückwirkend", "steuerklasse": 3})
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    capsys.readouterr()
    assert book(angaben, "2027-03", confirm=False) == 1
    assert "passen nicht mehr" in capsys.readouterr().out


def test_review_5_deviation_in_master_field_has_its_own_month(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01", "2027-06"))
    month(angaben, "2027-05", abweichend={"freibetrag_monat": 100})
    for m in ("2027-01", "2027-05", "2027-06"):
        assert book(angaben, m) == 0
    rows = lk.read(angaben.parent / "belege" / "2027" / "stammdaten-2027.csv")
    assert [(r["ab_monat"], r["freibetrag_monat"]) for r in rows] == [
        ("2027-01", "0.00"), ("2027-05", "100.00"), ("2027-06", "0.00")
    ]


def test_review_6_other_bonus_does_not_hide_open_tantieme(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-07",))
    closing_may(angaben)
    month(angaben, "2027-08", sonstiger_bezug={"bezeichnung": "Urlaubsgeld", "betrag": 500})
    assert any("nicht abgerechnet" in c for c in la.resolve(angaben / "2027-08.yaml").changes)


def test_review_7_old_flat_month_is_recomputed_as_flat(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-02",))
    flat = yaml.safe_load(EXAMPLE.read_text())
    (angaben / "2027-01.yaml").write_text(yaml.safe_dump(flat, allow_unicode=True))
    (angaben / "stammdaten.yaml").rename(angaben / "x")
    assert book(angaben, "2027-01") == 0
    (angaben / "x").rename(angaben / "stammdaten.yaml")
    assert not any("passen nicht" in c for c in la.resolve(angaben / "2027-02.yaml").changes)


def test_review_8_month_after_exit_is_refused(tmp_path: Path):
    angaben = write_case(
        tmp_path, {"ab": "2027-03", "beleg": "Kündigung", "arbeitnehmer": {"austritt": "2027-03-31"}},
        months=("2027-03", "2027-04"),
    )
    assert la.resolve(angaben / "2027-03.yaml")
    with pytest.raises(la.AngabenError, match="austritt"):
        la.resolve(angaben / "2027-04.yaml")


def test_review_9_same_value_in_other_form_is_no_change(tmp_path: Path):
    angaben = write_case(
        tmp_path, {"ab": "2027-02", "beleg": "Wiederholung", "kinderfreibetraege": "0", "bruttolohn_monat": "5000.00"},
        months=("2027-02",),
    )
    assert la.resolve(angaben / "2027-02.yaml").changes == []


def add_state(angaben: Path, state: dict) -> None:
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"].append(state)
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))


def test_correction_from_first_month_keeps_booked_state(tmp_path: Path, capsys):
    """PKV corrects the basic contribution retroactively from January."""
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03"))
    assert book(angaben, "2027-01") == 0
    assert book(angaben, "2027-02") == 0
    add_state(
        angaben,
        {"ab": "2027-01", "beleg": "PKV-Korrektur, ELStAM-Abruf", "pkv_basisbeitrag_monat": 600},
    )
    states = la.load_states(angaben / "stammdaten.yaml")
    assert [s["ab"] for s in states] == ["2027-01", "2027-01"]
    assert states[0]["pkv_basisbeitrag_monat"] == 520
    r = la.resolve(angaben / "2027-03.yaml", check_booked=False)
    assert r.data["pkv_basisbeitrag_monat"] == 600
    assert "PKV-Korrektur" in r.origin["pkv_basisbeitrag_monat"]
    stale = la.stale_months(angaben, lk.read(angaben.parent / "belege" / "2027" / "lohnjournal-2027.csv"), "2027-03")
    assert stale == ["2027-01", "2027-02"]
    capsys.readouterr()
    assert book(angaben, "2027-03", confirm=False) == 1


def test_late_child_changes_only_church_tax_and_is_found(tmp_path: Path):
    """A child born in February, reported in April: wage tax stays, church tax drops."""
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03", "2027-04"))
    for m in ("2027-01", "2027-02", "2027-03"):
        assert book(angaben, m) == 0
    add_state(angaben, {"ab": "2027-02", "beleg": "ELStAM-Abruf April, Kind", "kinderfreibetraege": 1.0})
    feb_before = compute_month(la.resolve(angaben / "2027-01.yaml", check_booked=False).data, "2027-02")
    feb_now = compute_month(la.resolve(angaben / "2027-02.yaml", check_booked=False).data, "2027-02")
    assert feb_now.total_wage_tax == feb_before.total_wage_tax
    assert feb_now.total_church_tax < feb_before.total_church_tax
    journal = lk.read(angaben.parent / "belege" / "2027" / "lohnjournal-2027.csv")
    assert la.stale_months(angaben, journal, "2027-04") == ["2027-02", "2027-03"]


def dls_keys(path: Path) -> list[str]:
    """First fields (Abr_Jahr, Abr_Mon, Anm_Jahr, Anm_Ztr, ...) of a DLS data file."""
    return [
        ";".join(line.split(";")[:n])
        for line in path.read_text(encoding="cp1252").splitlines()
        for n in [5 if "stammdaten" in path.name else 7]
    ]


def test_dls_retroactive_change_as_in_bzst_example_1_2(tmp_path: Path):
    """One master record per payroll month; the correction adds one with the new counter."""
    import lohn_dls

    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03"))
    belege = angaben.parent / "belege" / "2027"
    assert book(angaben, "2027-01") == 0
    assert book(angaben, "2027-02") == 0
    add_state(angaben, {"ab": "2027-02", "beleg": "ELStAM rückwirkend", "steuerklasse": 3})
    args = [str(angaben / "2027-02.yaml"), str(belege), "--korrektur", "--anmeldung", "2027-03"]
    assert lohnbelege.main(args + ["--aenderungen-bestaetigt"]) == 0
    assert book(angaben, "2027-03") == 0
    assert lohn_dls.main([str(belege), "2027", str(tmp_path / "dls")]) == 0
    out = tmp_path / "dls" / "2027"
    assert dls_keys(out / "arbeitnehmerstammdaten.csv") == [
        "2027;1;2027;1;1", "2027;2;2027;2;1", "2027;2;2027;3;2", "2027;3;2027;3;2"
    ]
    assert dls_keys(out / "lohnkontendaten.csv")[2] == "2027;2;2027;3;28.02.2027;2;2"


def test_correction_across_the_year_in_both_years_and_one_filing(tmp_path: Path):
    """2026 corrected in February 2027 (BZSt example 2, DLS FAQ Nr. 11): after the
    year end as a whole year on the Jahresarbeitslohn, booked to December."""
    import lohn_dls

    year = tuple(f"2026-{i:02d}" for i in range(1, 13))
    angaben = write_case(tmp_path, months=(*year, "2027-01", "2027-02"))
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["ab"] = "2026-01"
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    belege = angaben.parent / "belege"
    for m in (*year, "2027-01"):
        assert book(angaben, m) == 0
    add_state(angaben, {"ab": "2026-01", "beleg": "ELStAM Februar, PKV-Beitrag gesenkt", "pkv_basisbeitrag_monat": 300})
    for m in ("2026-12", "2027-01"):
        args = [str(angaben / f"{m}.yaml"), str(belege / m[:4]), "--korrektur", "--anmeldung", "2027-02"]
        assert lohnbelege.main(args + ["--aenderungen-bestaetigt"]) == 0
    # § 41c Abs. 3 EStG: 2026 is corrected as a year, one slip, and not again
    assert (belege / "2026" / "2026_jahreskorrektur-1.md").exists()
    assert not (belege / "2026" / "2026-12_korrektur-2.md").exists()
    rows = [r for r in lk.read(belege / "2026" / "lohnjournal-2026.csv") if r["bemerkung"].startswith("Jahreskorrektur")]
    assert rows and all(Decimal(r["betrag"]) > 0 for r in rows if r["la_nr"] in lk.TAXES)
    assert la.stale_months(angaben, lk.read(belege / "2026" / "lohnjournal-2026.csv"), "2027-02") == []
    assert book(angaben, "2027-02") == 0
    assert not (belege / "2026" / "2027-02_ausfuellhilfe.md").exists()
    journal = lk.read(belege / "2026" / "lohnjournal-2026.csv") + lk.read(
        belege / "2027" / "lohnjournal-2027.csv"
    )
    sums = lk.filed_sums(journal, (2027, 2))
    aid = (belege / "2027" / "2027-02_ausfuellhilfe.md").read_text()
    church = f"{sums['9020']:.2f}".replace(".", ",")
    assert f"| Evangelische Kirchensteuer | 61 | {church} |" in aid
    assert "| 2026 |" in aid and "| 2027 |" in aid  # tax of both years shown apart
    for y in ("2026", "2027"):
        assert lohn_dls.main([str(belege / y), y, str(tmp_path / "dls")]) == 0
    assert "2026;12;2027;2;2" in dls_keys(tmp_path / "dls" / "2027" / "arbeitnehmerstammdaten.csv")
    assert "2026;12;2027;2;28.12.2026;2;2" in dls_keys(tmp_path / "dls" / "2027" / "lohnkontendaten.csv")


def test_scope_warnings_stop_booking(tmp_path: Path, capsys):
    """Sachbezug over 50 €, other one-off payments, December paid after three weeks."""
    angaben = write_case(tmp_path, months=("2027-11", "2027-12"))
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["steuerfreier_sachbezug_monat"] = 51
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    assert book(angaben, "2027-11") == 1
    assert "Lücke sonderverguetungen" in capsys.readouterr().out
    stamm["staende"][0]["steuerfreier_sachbezug_monat"] = 50
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    month(angaben, "2027-11", sonstiger_bezug={"bezeichnung": "Weihnachtsgeld 2027", "betrag": 2000})
    assert book(angaben, "2027-11") == 1
    assert "keine Tantieme" in capsys.readouterr().out
    month(angaben, "2027-12")
    (angaben / "2027-12.yaml").write_text(yaml.safe_dump({"monat": "2027-12", "zahltag": "2028-02-05"}))
    assert book(angaben, "2027-12") == 1
    assert "lohn-nach-jahreswechsel" in capsys.readouterr().out


def test_retroactive_change_names_fields_even_without_amounts(tmp_path: Path):
    """Decision of the Patin, 28.12.2026: show it, but ask for no correction."""
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03"))
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["kirchensteuer"] = "keine"
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    assert book(angaben, "2027-01") == 0
    assert book(angaben, "2027-02") == 0
    add_state(angaben, {"ab": "2027-02", "beleg": "ELStAM April, Kind", "kinderfreibetraege": 1.0})
    r = la.resolve(angaben / "2027-03.yaml")
    text = " ".join(r.changes)
    assert "Rückwirkend geändert für gebuchte Monate (2027-02): kinderfreibetraege" in text
    assert "Korrektur ist nicht nötig" in text
    add_state(angaben, {"ab": "2027-02", "beleg": "PKV-Nachmeldung", "pkv_basisbeitrag_monat": 600})
    text = " ".join(la.resolve(angaben / "2027-03.yaml").changes)
    assert "(2027-02): kinderfreibetraege, pkv_basisbeitrag_monat" in text
    assert "--korrektur" in text


def test_scenario_runner_on_two_scenarios(capsys):
    import szenarien

    module = TOOLS.parent / "module" / "lohnsteuer-anmeldung"
    args = [str(module), "--id", "kind-spaet-gemeldet", "--id", "falscher-pkv-wert-entdeckt"]
    assert szenarien.main(args) == 0
    assert "FEHLER 0" in capsys.readouterr().out


def test_scenario_runner_checks_exact_wage_tax_without_printing_amounts():
    import tempfile
    from decimal import Decimal

    import szenarien

    module = TOOLS.parent / "module" / "lohnsteuer-anmeldung"
    scenario = next(
        s for s in szenarien.load_blocks(module / "szenarien.md", "szenario")
        if s["id"] == "pkv-rueckwirkend-im-jahr-muss"
    )
    with tempfile.TemporaryDirectory() as tmp:
        run = szenarien.play(scenario, {}, Path(tmp))

        def tax(month, first_only):
            rows = [r for r in szenarien.month_rows(run, month) if r["la_nr"] == "9000"]
            return sum(
                (Decimal(r["betrag"]) for r in rows if not first_only or int(r["abr_zahl"]) == 1),
                Decimal("0"),
            )

        want = {"2027-05": {"alt": tax("2027-05", True), "neu": tax("2027-05", False)},
                "2027-08": tax("2027-08", False)}
        assert want["2027-05"]["alt"] != want["2027-05"]["neu"]
        assert szenarien.c_lohnsteuer_je_monat(want, run, None)[0] == "ok"
        wrong = {"2027-05": {"alt": want["2027-05"]["alt"], "neu": want["2027-05"]["neu"] + 1}}
        status, detail = szenarien.c_lohnsteuer_je_monat(wrong, run, None)
        assert status == "FEHLER" and "2027-05 neu" in detail
        assert str(want["2027-05"]["neu"]) not in detail


def test_scenario_runner_replays_a_new_flow_chart_and_restores_it(capsys):
    import szenarien
    from lohnsteuer import PAP_FOR_YEAR

    latest = PAP_FOR_YEAR[2022]
    module = TOOLS.parent / "module" / "lohnsteuer-anmeldung"
    assert szenarien.main([str(module), "--id", "pap-2022-rueckwirkend-im-jahr"]) == 0
    assert "FEHLER 0" in capsys.readouterr().out
    assert PAP_FOR_YEAR[2022] is latest


def test_flow_chart_2022_inputs_follow_the_old_encoding():
    import lohnsteuer

    data = {"bruttolohn_monat": 5000, "steuerklasse": 1, "krankenversicherung": "privat",
            "pkv_basisbeitrag_monat": 520, "steuerfreier_kv_zuschuss_monat": 200}
    old = lohnsteuer.compute_month(data, "2022-03").pap_inputs
    new = lohnsteuer.compute_month(data, "2026-03").pap_inputs
    assert (old["KRV"], old["PKV"]) == (2, 2) and "PKPVAGZ" not in old and "ALV" not in old
    assert (new["KRV"], new["PKV"]) == (1, 1) and "PKPVAGZ" in new



def test_flow_chart_2023_corrected_and_only_until_june():
    import lohnsteuer

    data = {"bruttolohn_monat": 5000, "steuerklasse": 1, "krankenversicherung": "privat",
            "pkv_basisbeitrag_monat": 520}
    original = lohnsteuer.PAP_VERSIONS[2023][0][1](**lohnsteuer.pap_inputs(data, 2023))
    original.MAIN()
    # Arbeitnehmer-Pauschbetrag 1,230 instead of 1,200 euros lowers the tax a little
    assert lohnsteuer.compute_month(data, "2023-06").wage_tax < lohnsteuer.euro(original.getLstlzz())
    with pytest.raises(lohnsteuer.InputError, match="nur bis 2023-06"):
        lohnsteuer.compute_month(data, "2023-07")


def test_disguised_scenario_rules():
    import pruefen

    ok = {"id": "x", "ausgedacht": False, "herkunft": "verfremdet", "zugestimmt": True,
          "ablauf": [{"stand": {"ab": "2026-01", "bruttolohn_monat": 4500, "pkv_basisbeitrag_monat": 0}},
                     {"neuer_pap": {"jahr": 2027}}, {"abrechnen": "2026-07"}],
          "erwartet": {"lohnsteuer_je_monat": {"2026-07": 612.33}}}
    assert pruefen.disguise_problems(ok) == []
    bad = {**ok, "ablauf": [{"stand": {"ab": "2026-01", "bruttolohn_monat": 4512.5,
                                       "pkv_basisbeitrag_monat": 395,
                                       "beleg": "ELStAM-Abruf vom 05.07.2026"}}]}
    problems = " ".join(pruefen.disguise_problems(bad))
    assert "Betrag mit Cent" in problems and "nicht auf 10" in problems and "Tagesdatum" in problems


def test_year_end_refund_certificate_and_changed_wage(tmp_path: Path, capsys):
    """§ 41c Abs. 3 und 4 EStG: no refund after the year end, nothing after the
    Lohnsteuerbescheinigung, a changed wage only if it was paid in the year."""
    year = tuple(f"2026-{i:02d}" for i in range(1, 13))
    angaben = write_case(tmp_path, months=(*year, "2027-01"))
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["ab"] = "2026-01"
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    belege = angaben.parent / "belege"
    for m in year:
        assert book(angaben, m) == 0
    journal = belege / "2026" / "lohnjournal-2026.csv"
    before = len(lk.read(journal))
    correct = [str(angaben / "2026-03.yaml"), str(belege / "2026"), "--korrektur",
               "--anmeldung", "2027-01", "--aenderungen-bestaetigt"]

    add_state(angaben, {"ab": "2026-01", "beleg": "PKV höher", "pkv_basisbeitrag_monat": 900})
    capsys.readouterr()
    assert lohnbelege.main(correct) == 0
    assert "§ 42b" in capsys.readouterr().out
    assert len(lk.read(journal)) == before  # nothing refunded
    assert la.stale_months(angaben, lk.read(journal), "2027-01") == []  # settled as computed

    add_state(angaben, {"ab": "2026-01", "beleg": "PKV niedriger", "pkv_basisbeitrag_monat": 100})
    (belege / "2026" / "lohnsteuerbescheinigung-2026.yaml").write_text("uebermittelt: 2027-01-20\n")
    assert lohnbelege.main(correct) == 1
    assert "§ 41c Abs. 4" in capsys.readouterr().out
    (belege / "2026" / "lohnsteuerbescheinigung-2026.yaml").unlink()

    add_state(angaben, {"ab": "2026-01", "beleg": "Zuschuss fehlte", "steuerpflichtiger_kv_zuschuss_monat": 100})
    assert lohnbelege.main(correct) == 1
    assert "--lohn-im-jahr-gezahlt" in capsys.readouterr().out
    assert lohnbelege.main(correct + ["--lohn-im-jahr-gezahlt"]) == 0
    rows = [r for r in lk.read(journal) if r["bemerkung"].startswith("Jahreskorrektur")]
    assert {"1010", "9000"} <= {r["la_nr"] for r in rows}


def test_year_end_uses_class_of_last_month_but_stops_at_church(tmp_path: Path, capsys):
    """Rule jahreslohnsteuer_letzter_monat (§ 42b Abs. 2 Satz 3 EStG analog)."""
    import lohnsteuer

    year = tuple(f"2026-{i:02d}" for i in range(1, 13))
    angaben = write_case(
        tmp_path,
        {"ab": "2026-10", "beleg": "ELStAM Oktober", "steuerklasse": 1},
        months=(*year, "2027-01"),
    )
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0].update({"ab": "2026-01", "steuerklasse": 3})
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    belege = angaben.parent / "belege"
    for m in year:
        assert book(angaben, m) == 0
    datas = {m: la.resolve(angaben / f"{m}.yaml", check_booked=False).data for m in year}
    annual = lohnsteuer.compute_year(datas, 2026)
    assert annual.from_last == ["STKL"]
    last = {m: {**datas["2026-12"], "monat": m} for m in year}
    assert annual.wage_tax == lohnsteuer.compute_year(last, 2026).wage_tax

    add_state(angaben, {"ab": "2026-01", "beleg": "PKV niedriger", "pkv_basisbeitrag_monat": 100})
    correct = [str(angaben / "2026-05.yaml"), str(belege / "2026"), "--korrektur",
               "--anmeldung", "2027-01", "--aenderungen-bestaetigt"]
    capsys.readouterr()
    assert lohnbelege.main(correct) == 0
    out = capsys.readouterr().out
    assert "Im Jahr geändert: Steuerklasse" in out and "Nachträglich einzubehalten" in out

    add_state(angaben, {"ab": "2026-11", "beleg": "Kirchenaustritt", "kirchensteuer": "keine"})
    assert lohnbelege.main(correct) == 1
    assert "Steuermerkmale ändern sich" in capsys.readouterr().out


# Patin decisions of 29.12.2026


def test_wage_paid_next_month_is_filed_there_and_stays_in_its_year(tmp_path: Path):
    """§ 38 Abs. 3, § 41a Abs. 1: filed in the payment month; § 38a Abs. 1 Satz 2: year of the wage."""
    year = tuple(f"2026-{i:02d}" for i in range(1, 12))
    angaben = write_case(tmp_path, months=year)
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["ab"] = "2026-01"
    stamm["staende"][0]["fall"]["tantieme"] = "nein"
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    month(angaben, "2026-12")
    (angaben / "2026-12.yaml").write_text(yaml.safe_dump({"monat": "2026-12", "zahltag": "2027-01-12"}))
    month(angaben, "2027-01")
    for m in (*year, "2026-12", "2027-01"):
        assert book(angaben, m) == 0
    belege = angaben.parent / "belege"
    december = [r for r in lk.read(belege / "2026" / "lohnjournal-2026.csv") if r["abr_mon"] in ("12", "012")]
    assert december and all((r["abr_jahr"], r["anm_jahr"], int(r["anm_ztr"])) == ("2026", "2027", 1) for r in december)
    assert not (belege / "2026" / "2026-12_ausfuellhilfe.md").exists()
    aid = (belege / "2027" / "2027-01_ausfuellhilfe.md").read_text()
    assert "| 2026 |" in aid and "| 2027 |" in aid


def test_waiver_after_closing_flows_in_its_month(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-01", "2027-02", "2027-03", "2027-04"))
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["fall"]["tantieme_faelligkeit_monate"] = 3
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    closing_may(angaben)
    month(angaben, "2027-06", tantieme_verzicht={"jahr": 2026, "am": "2027-06-10"})
    june = la.resolve(angaben / "2027-06.yaml")
    assert any("Verzicht auf die festgestellte Tantieme 2026" in c and "sonstiger_bezug fehlt" in c for c in june.changes)
    assert "tantieme_verzicht" not in june.data
    month(angaben, "2027-06", tantieme_verzicht={"jahr": 2026, "am": "2027-06-10"}, sonstiger_bezug="tantieme")
    assert la.resolve(angaben / "2027-06.yaml").data["sonstiger_bezug"]["betrag"] == 3000
    for m in ("2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06"):
        assert book(angaben, m) == 0
    month(angaben, "2027-08")  # contractual due month: nothing asked twice
    assert not any("Tantieme" in c for c in la.resolve(angaben / "2027-08.yaml").changes)
    # before the closing the waiver is only reported; the date must lie in its month file
    month(angaben, "2027-09", tantieme_verzicht={"jahr": 2027, "am": "2027-09-01"})
    assert any("vor Ende des Geschäftsjahres" in c for c in la.resolve(angaben / "2027-09.yaml").changes)
    month(angaben, "2027-10", tantieme_verzicht={"jahr": 2027, "am": "2027-09-01"})
    with pytest.raises(la.AngabenError, match="nicht in diesem Monat"):
        la.resolve(angaben / "2027-10.yaml")


def test_tantieme_not_shown_flows_only_when_paid_and_mid_year_start(tmp_path: Path):
    angaben = write_case(tmp_path, months=("2027-05",))
    month(angaben, "2027-05", jahresabschluss={"jahr": 2026, "festgestellt": "2027-05-20", "tantieme": 3000, "ausgewiesen": "nein"})
    may = la.resolve(angaben / "2027-05.yaml")
    assert any("nicht ausgewiesen" in c for c in may.changes)
    month(angaben, "2027-06")  # due month: nothing asked
    assert not any("Tantieme" in c for c in la.resolve(angaben / "2027-06.yaml").changes)
    month(angaben, "2027-09", sonstiger_bezug="tantieme")
    sept = la.resolve(angaben / "2027-09.yaml")
    assert sept.data["sonstiger_bezug"]["betrag"] == 3000
    assert any("fließt mit dieser Zahlung zu" in c for c in sept.changes)
    # the first state starts in January; a later first month names the gap
    stamm = yaml.safe_load((angaben / "stammdaten.yaml").read_text())
    stamm["staende"][0]["ab"] = "2027-05"
    (angaben / "stammdaten.yaml").write_text(yaml.safe_dump(stamm, allow_unicode=True))
    assert any("uebernahme-im-jahr" in c for c in la.resolve(angaben / "2027-05.yaml").changes)
