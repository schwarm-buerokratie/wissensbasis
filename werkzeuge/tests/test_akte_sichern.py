"""Tests for akte_sichern.py with an invented case file and a folder target.

No network: time stamps are switched off, S3 is not touched.
Run: uv run --with pytest --with pyyaml pytest werkzeuge/tests
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import akte_sichern as ak  # noqa: E402
import lohnbelege  # noqa: E402

EXAMPLE = TOOLS.parent / "module" / "lohnsteuer-anmeldung" / "beispiel-abrechnung.yaml"

pytestmark = pytest.mark.skipif(
    not (shutil.which("age") and shutil.which("age-keygen")), reason="age fehlt"
)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    ).stdout


def write_yaml(
    akte: Path, *, testakte: bool, modus: str, platte: Path, pub: str
) -> None:
    (akte / "akte.yaml").write_text(
        "modul: lohnsteuer-anmeldung\n"
        "kurzname: beispiel\n"
        + ("testakte: true\n" if testakte else "")
        + "sicherung:\n"
        "  weg: standard\n"
        "  ziele:\n"
        "    - name: platte\n"
        f"      ordner: {platte}\n"
        f"      modus: {modus}\n"
        f"  empfaenger: {pub}\n"
        "  letzte_sicherung: null\n"
        "  letzte_pruefung: null\n"
    )


@pytest.fixture
def case(tmp_path: Path) -> dict:
    repo = tmp_path / "akten"
    akte = repo / "lohnsteuer-anmeldung" / "beispiel"
    (akte / "belege").mkdir(parents=True)
    git(repo.parent, "init", "-q", str(repo))
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "config", "user.name", "Test")
    key = tmp_path / "test.key"
    subprocess.run(["age-keygen", "-o", str(key)], capture_output=True, check=True)
    pub = subprocess.run(
        ["age-keygen", "-y", str(key)], capture_output=True, text=True, check=True
    ).stdout.strip()
    platte = tmp_path / "platte"
    platte.mkdir()
    write_yaml(akte, testakte=True, modus="test", platte=platte, pub=pub)
    (akte / "verfahrensdokumentation.md").write_text("# Verfahrensdokumentation\n")
    assert lohnbelege.main([str(EXAMPLE), str(akte / "belege" / "2027")]) == 0
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "Testakte")
    return {"repo": repo, "akte": akte, "key": key, "platte": platte, "pub": pub}


def events(akte: Path, art: str) -> list[dict]:
    lines = (akte / "siegel.log").read_text().splitlines()
    return [e for e in map(json.loads, lines) if e["art"] == art]


def sichern(akte: Path) -> int:
    return ak.main(["sichern", str(akte), "--ohne-zeitstempel"])


def test_seal_lists_belege_and_procedure(case):
    assert ak.main(["siegeln", str(case["akte"])]) == 0
    seal = events(case["akte"], "siegel")[-1]
    listed = (case["akte"] / seal["liste"]).read_text()
    assert "verfahrensdokumentation.md" in listed
    assert "belege/2027/lohnjournal-2027.csv" in listed
    assert "belege/2027/lohnjournal-2027.csv" in seal["ketten"]
    assert git(case["repo"], "status", "--porcelain") == ""


def test_seal_refuses_uncommitted_belege(case):
    (case["akte"] / "belege" / "2027" / "neu.md").write_text("x\n")
    assert ak.main(["siegeln", str(case["akte"])]) == 1
    assert not (case["akte"] / "siegel.log").exists()


def test_backup_to_folder_and_restore(case, tmp_path):
    assert sichern(case["akte"]) == 0
    up = events(case["akte"], "upload")[-1]
    copy = Path(up["ort"])
    assert copy.exists() and not copy.stat().st_mode & 0o222
    assert "letzte_sicherung: 20" in (case["akte"] / "akte.yaml").read_text()
    out = tmp_path / "zurueck"
    assert (
        ak.main(
            [
                "wiederherstellen",
                str(case["akte"]),
                "--schluessel",
                str(case["key"]),
                "--nach",
                str(out),
            ]
        )
        == 0
    )
    assert (
        out
        / "lohnsteuer-anmeldung"
        / "beispiel"
        / "belege"
        / "2027"
        / "lohnjournal-2027.csv"
    ).exists()
    assert events(case["akte"], "pruefung")[-1]["ergebnis"] == "ok"


def test_second_run_uploads_nothing(case):
    assert sichern(case["akte"]) == 0
    assert sichern(case["akte"]) == 0
    assert len(events(case["akte"], "upload")) == 1
    assert len(list(case["platte"].iterdir())) == 1


def test_new_beleg_leads_to_new_bundle(case):
    assert sichern(case["akte"]) == 0
    (case["akte"] / "belege" / "2027" / "bescheid.md").write_text("Bescheid\n")
    git(case["repo"], "add", "-A")
    git(case["repo"], "commit", "-q", "-m", "Bescheid")
    assert sichern(case["akte"]) == 0
    assert len(events(case["akte"], "upload")) == 2
    assert len(events(case["akte"], "siegel")) == 2


def test_check_finds_changed_beleg_even_after_new_seal(case):
    assert ak.main(["siegeln", str(case["akte"])]) == 0
    slip = case["akte"] / "belege" / "2027" / "2027-01_ausfuellhilfe.md"
    slip.write_text(slip.read_text() + "nachträglich\n")
    git(case["repo"], "commit", "-q", "-am", "still geändert")
    assert ak.main(["siegeln", str(case["akte"])]) == 0
    assert ak.main(["pruefen", str(case["akte"])]) == 1


def test_procedure_may_get_a_new_version(case, capsys):
    assert ak.main(["siegeln", str(case["akte"])]) == 0
    doc = case["akte"] / "verfahrensdokumentation.md"
    doc.write_text(doc.read_text() + "\n## Neue Fassung\n")
    git(case["repo"], "commit", "-q", "-am", "Verfahrensdokumentation überarbeitet")
    assert ak.main(["pruefen", str(case["akte"])]) == 1  # unsealed change
    assert ak.main(["siegeln", str(case["akte"])]) == 0
    capsys.readouterr()
    assert ak.main(["pruefen", str(case["akte"])]) == 0
    assert "2 gesiegelte Fassungen" in capsys.readouterr().out


def test_test_target_refuses_real_case_files(case):
    other = case["repo"] / "lohnsteuer-anmeldung" / "echt"
    other.mkdir()
    (other / "akte.yaml").write_text("modul: lohnsteuer-anmeldung\nkurzname: echt\n")
    git(case["repo"], "add", "-A")
    git(case["repo"], "commit", "-q", "-m", "echte Akte daneben")
    assert sichern(case["akte"]) == 1
    assert list(case["platte"].iterdir()) == []


def test_productive_target_refuses_test_case_file(case):
    write_yaml(
        case["akte"],
        testakte=True,
        modus="produktiv",
        platte=case["platte"],
        pub=case["pub"],
    )
    git(case["repo"], "commit", "-q", "-am", "produktiv")
    assert sichern(case["akte"]) == 1
    assert list(case["platte"].iterdir()) == []


def test_productive_lock_runs_to_end_of_tenth_year(case):
    akte = ak.Akte(case["akte"])
    mode, until, klasse = ak.lock_for(akte, {"modus": "produktiv"})
    assert (mode, until, klasse) == (
        "COMPLIANCE",
        "2037-12-31T23:59:59Z",
        "DEEP_ARCHIVE",
    )
