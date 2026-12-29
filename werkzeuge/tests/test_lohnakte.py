"""Lohnakte per employer (Entscheidung 0014): layout, merge, fill-in aid, move, DLS, seal."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

import akte  # noqa: E402
import akte_sichern  # noqa: E402
import lohn_dls  # noqa: E402
import lohnakte  # noqa: E402
import lohnakte_umzug  # noqa: E402
import lohnangaben as la  # noqa: E402
import lohnanmeldung  # noqa: E402
import lohnbelege  # noqa: E402
import lohnkonto as lk  # noqa: E402
from lohnsteuer import compute_month  # noqa: E402

EXAMPLE = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"
FALL = {
    "rechtsform": "ug",
    "beteiligung_prozent": 100,
    "rentenversicherungspflichtig": "nein",
    "sonderverguetungen": "nein",
    "tantieme": "nein",
    "elster_zertifikat": "ja",
    "elstam_angemeldet": "ja",
    "lohnsteuer_vorjahr": 9000,
}


def single_state() -> dict:
    data = yaml.safe_load(EXAMPLE.read_text())
    for k in ("monat", "zahltag", "elstam_abruf", "geburtsjahr"):
        data.pop(k)
    return {
        "ab": "2027-01",
        "beleg": "Vertrag, ELStAM-Abruf",
        "fall": dict(FALL),
        "anmeldezeitraum": "monat",
        **data,
    }


def month(angaben: Path, m: str, **extra) -> Path:
    path = angaben / f"{m}.yaml"
    path.write_text(
        yaml.safe_dump({"monat": m, "zahltag": f"{m}-28", **extra}, allow_unicode=True)
    )
    return path


def make_lohnakte(root: Path, months=("2027-01",)) -> Path:
    emp, per = lohnakte.split_state(single_state())
    (root / "angaben").mkdir(parents=True)
    (root / "angaben" / "arbeitgeber.yaml").write_text(
        yaml.safe_dump({"staende": [emp]}, allow_unicode=True)
    )
    angaben = root / "personen" / "1" / "angaben"
    angaben.mkdir(parents=True)
    (angaben / "stammdaten.yaml").write_text(
        yaml.safe_dump({"staende": [per]}, allow_unicode=True)
    )
    for m in months:
        month(angaben, m)
    return root


def book(person: Path, m: str) -> int:
    return lohnbelege.main(
        [
            str(person / "angaben" / f"{m}.yaml"),
            str(person / "belege" / m[:4]),
            "--aenderungen-bestaetigt",
        ]
    )


def add_second_person(root: Path, ab: str = "2027-01") -> Path:
    angaben = root / "personen" / "2" / "angaben"
    angaben.mkdir(parents=True)
    _, per = lohnakte.split_state(single_state())
    per = {
        **per,
        "ab": ab,
        "arbeitnehmer": {**per["arbeitnehmer"], "personalnummer": "2"},
    }
    (angaben / "stammdaten.yaml").write_text(
        yaml.safe_dump({"staende": [per]}, allow_unicode=True)
    )
    return root / "personen" / "2"


def test_neu_lohn_and_person_numbers_are_not_reused(tmp_path: Path):
    target = tmp_path / "akten" / "lohn" / "beispiel"
    assert akte.cmd_neu("lohn", str(target)) == 0
    assert (target / "angaben" / "arbeitgeber.yaml").exists()
    assert not (target / "personen" / "_vorlage").exists()
    assert "art: lohnakte" in (target / "akte.yaml").read_text()
    assert akte.cmd_person(str(target)) == 0
    assert akte.cmd_person(str(target)) == 0
    stamm = (target / "personen" / "2" / "angaben" / "stammdaten.yaml").read_text()
    assert 'personalnummer: "2"' in stamm and "{personalnummer}" not in stamm
    shutil.rmtree(target / "personen" / "2")
    assert akte.cmd_person(str(target)) == 0
    assert (target / "personen" / "3").is_dir() and not (
        target / "personen" / "2"
    ).exists()


def test_neu_for_a_payroll_module_points_to_the_lohnakte(tmp_path: Path, capsys):
    assert akte.cmd_neu("lohnsteuer-anmeldung", str(tmp_path / "x")) == 1
    assert "neu lohn" in capsys.readouterr().out


def test_resolve_merges_employer_and_person(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte")
    r = la.resolve(root / "personen" / "1" / "angaben" / "2027-01.yaml")
    assert r.origin["arbeitgeber.name"].startswith("arbeitgeber ab 2027-01")
    assert r.origin["anmeldezeitraum"].startswith("arbeitgeber ab")
    assert r.origin["steuerklasse"].startswith("stammdaten ab 2027-01")
    assert r.data["fall"]["weitere_beschaeftigte"] == "nein"
    assert r.origin["fall.weitere_beschaeftigte"].startswith("abgeleitet")
    flat = yaml.safe_load(EXAMPLE.read_text())
    assert (
        compute_month(r.data, "2027-01").wage_tax
        == compute_month(flat, "2027-01").wage_tax
    )


def test_field_on_both_levels_stops(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte")
    stamm = root / "personen" / "1" / "angaben" / "stammdaten.yaml"
    raw = yaml.safe_load(stamm.read_text())
    raw["staende"][0]["anmeldezeitraum"] = "quartal"
    stamm.write_text(yaml.safe_dump(raw, allow_unicode=True))
    with pytest.raises(la.AngabenError, match="arbeitgeber.yaml"):
        la.resolve(root / "personen" / "1" / "angaben" / "2027-01.yaml")


def test_employer_file_rejects_person_fields(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte")
    path = root / "angaben" / "arbeitgeber.yaml"
    raw = yaml.safe_load(path.read_text())
    raw["staende"][0]["steuerklasse"] = 1
    path.write_text(yaml.safe_dump(raw, allow_unicode=True))
    with pytest.raises(la.AngabenError, match="gehört nicht zum Arbeitgeber"):
        la.resolve(root / "personen" / "1" / "angaben" / "2027-01.yaml")


def test_entered_weitere_beschaeftigte_is_refused(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte")
    stamm = root / "personen" / "1" / "angaben" / "stammdaten.yaml"
    raw = yaml.safe_load(stamm.read_text())
    raw["staende"][0]["fall"]["weitere_beschaeftigte"] = "nein"
    stamm.write_text(yaml.safe_dump(raw, allow_unicode=True))
    with pytest.raises(la.AngabenError, match="abgeleitet"):
        la.resolve(root / "personen" / "1" / "angaben" / "2027-01.yaml")


def test_second_person_makes_weitere_beschaeftigte_ja(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte", months=("2027-01", "2027-03"))
    add_second_person(root, ab="2027-03")
    angaben = root / "personen" / "1" / "angaben"
    assert (
        la.resolve(angaben / "2027-01.yaml").data["fall"]["weitere_beschaeftigte"]
        == "nein"
    )
    assert (
        la.resolve(angaben / "2027-03.yaml").data["fall"]["weitere_beschaeftigte"]
        == "ja"
    )


def test_old_layout_is_refused_with_move_hint(tmp_path: Path):
    old = tmp_path / "alt"
    (old / "angaben").mkdir(parents=True)
    (old / "akte.yaml").write_text("modul: lohnsteuer-anmeldung\n")
    (old / "angaben" / "stammdaten.yaml").write_text(
        yaml.safe_dump({"staende": [single_state()]}, allow_unicode=True)
    )
    month(old / "angaben", "2027-01")
    with pytest.raises(la.AngabenError, match="umziehen"):
        la.resolve(old / "angaben" / "2027-01.yaml")


def test_booking_writes_share_and_employer_aid(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte")
    assert book(root / "personen" / "1", "2027-01") == 0
    share = root / "personen" / "1" / "belege" / "2027" / "2027-01_anteil.md"
    aid = root / "belege" / "2027" / "2027-01_ausfuellhilfe.md"
    assert share.exists() and aid.exists()
    assert not (
        root / "personen" / "1" / "belege" / "2027" / "2027-01_ausfuellhilfe.md"
    ).exists()
    assert "| 86 |" not in share.read_text()
    text = aid.read_text()
    assert "| Zahl der Arbeitnehmer | 86 | 1 |" in text
    assert "Unvollständig" not in text
    assert "## Herkunft" in text


def two_booked_persons(tmp_path: Path) -> tuple[Path, Path]:
    """Lohnakte with two persons booked for January (the second copied from a twin file)."""
    root = make_lohnakte(tmp_path / "akte")
    twin = make_lohnakte(tmp_path / "twin")
    assert book(root / "personen" / "1", "2027-01") == 0
    assert book(twin / "personen" / "1", "2027-01") == 0
    second = add_second_person(root)
    shutil.copytree(twin / "personen" / "1" / "belege", second / "belege")
    return root, twin


def test_aid_sums_all_persons(tmp_path: Path):
    root, twin = two_booked_persons(tmp_path)
    path, problems = lohnanmeldung.write_aid(root, (2027, 1))
    assert problems == []
    single = lk.filed_sums(
        lk.read(twin / "personen" / "1" / "belege" / "2027" / "lohnjournal-2027.csv"),
        (2027, 1),
    )
    text = path.read_text()
    assert "| Zahl der Arbeitnehmer | 86 | 2 |" in text
    assert f"| 42 | {lohnbelege.fmt(single['9000'] * 2)} |" in text


def test_aid_is_incomplete_when_a_person_is_not_booked(tmp_path: Path, capsys):
    root = make_lohnakte(tmp_path / "akte")
    assert book(root / "personen" / "1", "2027-01") == 0
    add_second_person(root)
    assert lohnanmeldung.main([str(root), "2027-01"]) == 1
    assert "Personalnummer 2: 2027-01 ist nicht gebucht" in capsys.readouterr().out
    assert (
        "Unvollständig"
        in (root / "belege" / "2027" / "2027-01_ausfuellhilfe.md").read_text()
    )


def test_quarter_period_is_parsed():
    assert lohnanmeldung.parse_period("2027-Q2") == (2027, 42)
    assert lohnanmeldung.parse_period("2027") == (2027, 19)
    assert lohnanmeldung.months_of((2027, 42)) == ["2027-04", "2027-05", "2027-06"]


def test_dls_over_all_persons(tmp_path: Path):
    root, twin = two_booked_persons(tmp_path)
    assert (
        lohn_dls.main(
            [
                str(twin / "personen" / "1" / "belege" / "2027"),
                "2027",
                str(tmp_path / "eins"),
            ]
        )
        == 0
    )
    assert lohn_dls.main([str(root), "2027"]) == 0
    one = (
        (tmp_path / "eins" / "2027" / "arbeitnehmerstammdaten.csv")
        .read_bytes()
        .count(b"\r\n")
    )
    both = (
        (root / "dls" / "2027" / "arbeitnehmerstammdaten.csv")
        .read_bytes()
        .count(b"\r\n")
    )
    assert both == 2 * one
    assert (root / "dls" / "2027" / "arbeitgeberstammdaten.csv").read_bytes().count(
        b"\r\n"
    ) == 1


def test_seal_covers_person_belege(tmp_path: Path):
    root = make_lohnakte(tmp_path / "akte")
    assert book(root / "personen" / "1", "2027-01") == 0
    dirs = akte_sichern.belege_dirs(SimpleNamespace(dir=root))
    assert root / "personen" / "1" / "belege" in dirs
    paths = akte_sichern.sealed_paths(SimpleNamespace(dir=root))
    assert root / "personen" / "1" / "belege" / "2027" / "lohnjournal-2027.csv" in paths
    assert root / "belege" / "2027" / "2027-01_ausfuellhilfe.md" in paths


def old_akte(tmp_path: Path) -> Path:
    """Single-person file in the layout before 0014, two months booked."""
    old = tmp_path / "akten" / "lohnsteuer-anmeldung" / "beispiel"
    angaben = old / "angaben"
    angaben.mkdir(parents=True)
    later = {"ab": "2027-02", "beleg": "Gehaltserhöhung", "bruttolohn_monat": 5500}
    state = {**single_state(), "fall": {**FALL, "weitere_beschaeftigte": "nein"}}
    (angaben / "stammdaten.yaml").write_text(
        yaml.safe_dump({"staende": [state, later]}, allow_unicode=True)
    )
    for m in ("2027-01", "2027-02"):
        month(angaben, m)
        assert (
            lohnbelege.main(
                [
                    str(angaben / f"{m}.yaml"),
                    str(old / "belege" / "2027"),
                    "--aenderungen-bestaetigt",
                ]
            )
            == 0
        )
    (old / "akte.yaml").write_text(
        "modul: lohnsteuer-anmeldung\nmodul_stand: abc1234\nstatus: laufend\n"
    )
    (old / "verlauf.md").write_text("# Verlauf\n")
    (old / "belege" / "unterlagen").mkdir(parents=True)
    (old / "belege" / "unterlagen" / "vertrag.pdf").write_bytes(b"%PDF-1.4 ausgedacht")
    return old


def test_move_proves_copies_and_confirms(tmp_path: Path):
    old = old_akte(tmp_path)
    new = tmp_path / "akten" / "lohn" / "beispiel"
    assert lohnakte_umzug.main([str(old), str(new)]) == 0
    assert old.exists() and lohnakte.is_old_akte(old)
    j_old = old / "belege" / "2027" / "lohnjournal-2027.csv"
    j_new = new / "personen" / "1" / "belege" / "2027" / "lohnjournal-2027.csv"
    assert j_old.read_bytes() == j_new.read_bytes()
    assert (new / "belege" / "2027" / "2027-01_ausfuellhilfe.md").exists()
    assert (new / "belege" / "unterlagen" / "vertrag.pdf").exists()
    meta = (new / "akte.yaml").read_text()
    assert "art: lohnakte" in meta and "stand: abc1234" in meta and "modul:" not in meta
    emp = yaml.safe_load((new / "angaben" / "arbeitgeber.yaml").read_text())["staende"]
    per = yaml.safe_load(
        (new / "personen" / "1" / "angaben" / "stammdaten.yaml").read_text()
    )["staende"]
    assert "arbeitgeber" in emp[0] and "arbeitgeber" not in per[0]
    assert len(per) == 2 and len(emp) == 1
    # booking continues in the new file
    month(new / "personen" / "1" / "angaben", "2027-03")
    assert book(new / "personen" / "1", "2027-03") == 0
    assert (new / "belege" / "2027" / "2027-03_ausfuellhilfe.md").exists()
    assert lohnakte_umzug.main([str(old), str(new), "--bestaetigt"]) == 0
    assert not old.exists()
    assert "Umzug in die Lohnakte" in (new / "verlauf.md").read_text()


def test_move_aborts_and_leaves_nothing_on_difference(tmp_path: Path, monkeypatch):
    old = old_akte(tmp_path)
    new = tmp_path / "akten" / "lohn" / "beispiel"
    real = lohnakte.split_state

    def lossy(state):
        e, p = real(state)
        p.pop("kirchensteuer", None)
        return e, p

    monkeypatch.setattr(lohnakte, "split_state", lossy)
    assert lohnakte_umzug.main([str(old), str(new)]) == 1
    assert not new.exists()
    assert lohnakte.is_old_akte(old)


def test_move_checks_unbooked_month_files(tmp_path: Path, capsys):
    old = old_akte(tmp_path)
    month(old / "angaben", "2027-03")  # draft month, not booked yet
    assert lohnakte_umzug.months_to_check(old) == ["2027-01", "2027-02", "2027-03"]
    new = tmp_path / "akten" / "lohn" / "beispiel"
    assert lohnakte_umzug.main([str(old), str(new)]) == 0
    assert "Monate geprüft: 3, davon gebucht 2" in capsys.readouterr().out
