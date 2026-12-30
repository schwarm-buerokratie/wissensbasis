# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "pytest>=8"]
# ///
"""The skill's launcher against a local release: uv run werkzeuge/tests/test_schwarm.py"""

import functools
import http.server
import json
import os
import time
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "skills/schwarm/scripts"))
import melden  # noqa: E402

MODULE = "lohnsteuer-anmeldung"
EXAMPLE = ROOT / "module" / MODULE / "beispiel-abrechnung.yaml"


class Handler(http.server.SimpleHTTPRequestHandler):
    seen: list = []

    def log_request(self, code="-", size="-"):
        self.seen.append((self.path, int(code)))


def build(folder, version, *args):
    subprocess.run(
        [
            "uv",
            "run",
            str(ROOT / "werkzeuge/paket_bauen.py"),
            version,
            str(folder),
            *args,
        ],
        check=True,
    )


@pytest.fixture(scope="session")
def release(tmp_path_factory):
    folder = tmp_path_factory.mktemp("release")
    build(folder, "0.1.0")
    # Last-Modified counts whole seconds, a newer version must not fall into the same one
    earlier = time.time() - 60
    for path in folder.iterdir():
        os.utime(path, (earlier, earlier))
    return folder


@pytest.fixture
def env(tmp_path, release):
    source = tmp_path / "quelle"
    shutil.copytree(release, source)
    Handler.seen = []
    handler = functools.partial(Handler, directory=str(source))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(
        target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
    ).start()
    skill = tmp_path / "mit leerzeichen" / "schwarm"
    shutil.copytree(
        ROOT / "skills/schwarm",
        skill,
        ignore=shutil.ignore_patterns("einstellungen.json"),
    )
    settings = {
        "quelle": f"http://127.0.0.1:{server.server_port}/",
        "daten": str(tmp_path / "daten"),
        "akten": str(tmp_path / "akten"),
        "browser": "aus",
    }
    (skill / "scripts/einstellungen.json").write_text(json.dumps(settings))

    def run(*args):
        result = subprocess.run(
            ["uv", "run", "-q", str(skill / "scripts/schwarm.py"), *map(str, args)],
            capture_output=True,
            encoding="utf-8",
            cwd=tmp_path,
        )
        return result.returncode, result.stdout + result.stderr

    def go_offline():
        server.shutdown()
        server.server_close()

    run.source, run.go_offline, run.data = source, go_offline, tmp_path / "daten"
    yield run
    go_offline()


def test_status_is_small(release):
    assert (release / "status.json").stat().st_size < 2000


def test_skill_archive_is_complete(release, tmp_path):
    shutil.unpack_archive(release / "schwarm-skill.zip", tmp_path)
    files = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    assert {"schwarm/SKILL.md", "schwarm/scripts/schwarm.py",
        "schwarm/scripts/melden.py",
        "schwarm/references/melden.md", "schwarm/references/fall.md", "schwarm/references/akte.md", "schwarm/LICENSE"} == files


def test_find_load_calculate(env):
    code, out = env("finden")
    assert code == 0 and MODULE in out and "Reifegrad 1" in out
    code, out = env("laden", MODULE)
    assert code == 0 and "aktuell" in out
    code, out = env("rechnen", MODULE, EXAMPLE)
    direct = subprocess.run(
        ["uv", "run", str(ROOT / "werkzeuge/lohnsteuer.py"), str(EXAMPLE)],
        capture_output=True,
        encoding="utf-8",
    )
    assert code == direct.returncode and direct.stdout.strip() in out


def test_checked_once_a_day_then_conditional(env):
    env("finden")
    env("finden")
    env("stand")
    assert Handler.seen == [("/status.json", 200)]
    env("stand", "--jetzt")
    assert Handler.seen[-1] == ("/status.json", 304)


def test_offline_keeps_working_and_says_so(env):
    env("laden", MODULE)
    env.go_offline()
    code, out = env("stand", "--jetzt")
    assert code == 0 and "Nachsehen nicht möglich" in out
    assert env("rechnen", MODULE, EXAMPLE)[0] == 0


def test_offline_first_start_explains(env):
    env.go_offline()
    code, out = env("finden")
    assert code == 1 and "Netzzugriff" in out and "Traceback" not in out


def test_damaged_package_is_refused(env):
    with (env.source / "schwarm-0.1.0.zip").open("ab") as f:
        f.write(b"x")
    code, out = env("laden", MODULE)
    assert code == 1 and "Prüfsumme" in out
    assert not (env.data / "aktiv.json").exists()


def test_new_version_waits_for_consent(env):
    env("laden", MODULE)
    build(
        env.source,
        "0.2.0",
        "--aenderung",
        "Rechner für 2027 ergänzt",
        "--warnung",
        "Regel X ändert sich",
    )
    _, out = env("stand", "--jetzt")
    assert (
        "geladen 0.1.0, freigegeben 0.2.0" in out
        and "Rechner für 2027" in out
        and "WARNUNG" in out
    )
    assert json.loads((env.data / "aktiv.json").read_text())["version"] == "0.1.0"
    env("laden", MODULE)
    assert json.loads((env.data / "aktiv.json").read_text())["version"] == "0.2.0"


def test_rules_stop_a_case_outside_the_module(env, tmp_path):
    env("laden", MODULE)
    answers = tmp_path / "antworten.yaml"
    answers.write_text(
        "rechtsform: ug\nbeteiligung_prozent: 100\nweitere_beschaeftigte: ja\n"
    )
    assert env("regeln", MODULE, answers)[0] == 3


def test_calculation_warns_without_case_check(env, tmp_path):
    _, out = env("laden", MODULE)
    assert "Verantwortung" in out
    assert "noch nicht geprüft" in env("rechnen", MODULE, EXAMPLE)[1]
    env("regeln", MODULE)  # without answers nothing is checked
    assert "noch nicht geprüft" in env("rechnen", MODULE, EXAMPLE)[1]
    answers = tmp_path / "antworten.yaml"
    answers.write_text("rechtsform: ug\nbeteiligung_prozent: 100\nweitere_beschaeftigte: ja\n")
    env("regeln", MODULE, answers)
    assert "passt nicht zum Modul" in env("rechnen", MODULE, EXAMPLE)[1]
    answers.write_text((ROOT / "module" / MODULE / "testfaelle/alleingesellschafter-privat.yaml").read_text())
    env("regeln", MODULE, answers)
    out = env("rechnen", MODULE, EXAMPLE)[1]
    assert "WARNUNG" not in out and "selbst prüfen" in out


def test_case_file_records_version(env, tmp_path):
    env("laden", MODULE)
    code, out = env("akte", "neu", "lohn", "muster-ug")
    assert code == 0 and "werkzeug akte person" in out
    assert "stand: 0.1.0" in (tmp_path / "akten/lohn/muster-ug/akte.yaml").read_text(
        encoding="utf-8"
    )


def test_unknown_names(env):
    assert env("laden", "gibt-es-nicht")[0] == 1
    assert "Noch kein Modul geladen" in env("werkzeug", "akte", "liste")[1]
    env("laden", MODULE)
    assert env("werkzeug", "../akte")[0] == 1
    assert env("quatsch")[0] == 2


REPORT = """# Stolperstein: Frage zur Krankenversicherung unklar

## Modul

lohnsteuer-anmeldung

## Wo hat es gehakt?

{was}

## Was hätte geholfen?

Ein Beispiel & ein Bild.

## Umgebung

Module 0.1.0, macOS
"""


def report(tmp_path, was):
    path = tmp_path / "meldung.md"
    path.write_text(REPORT.format(was=was), encoding="utf-8")
    return path


def test_report_opens_prefilled_form(env, tmp_path):
    code, out = env("melden", report(tmp_path, "Der Begriff war unklar."))
    assert code == 0, out
    url = next(line for line in out.splitlines() if line.startswith("https://"))
    query = parse_qs(urlparse(url).query)
    assert query["template"] == ["stolperstein.yml"] and query["was"] == ["Der Begriff war unklar."]
    assert query["hilfe"] == ["Ein Beispiel & ein Bild."] and "labels" not in query


@pytest.mark.parametrize(
    "was",
    [
        "Meine ID 12 345 678 911 ging nicht.",
        "DE12 3456 7890 1234 5678 90",
        "Steuernummer 201/123/12345",
        "schreib an max@example.org",
        "Tel. 0351 1234567",
        "Datei /Users/maxmuster/akte",
        "Frau Musterfrau kam nicht weiter",
        "bei 6.543 Euro Lohn",
        "bei 6543 Euro Lohn",
    ],
)
def test_report_with_personal_data_stays_here(env, tmp_path, was):
    person = tmp_path / "akten/lohn/x/personen/1/angaben"
    person.mkdir(parents=True)
    (person / "stammdaten.yaml").write_text(
        "staende:\n  - ab: 2027-01\n    arbeitnehmer:\n      nachname: Musterfrau  # x\n    bruttolohn_monat: 6543\n"
    )
    path = report(tmp_path, was)
    code, out = env("melden", path)
    assert code == 1 and "FUND  Zeile 9" in out and "https://github" not in out
    assert was not in out and "Musterfrau" not in out and "6543" not in out
    code, out = env("melden", path, "--trotzdem")
    assert code == 0 and "https://github" in out


def test_report_placeholders_and_hints_do_not_stop(env, tmp_path):
    code, out = env("melden", report(tmp_path, "Mit ID 00000000000 und 952,83 € am 10.02.2027."))
    assert code == 0 and "HINWEIS  Zeile 9: Betrag mit Cent" in out


def test_report_template_must_be_filled(env):
    for kind in ("stolperstein", "fehler"):
        _, out = env("melden", kind)
        path = out.splitlines()[0].removeprefix("Vorlage: ")
        code, out = env("melden", path)
        assert code == 1 and "Noch auszufüllen: Titel, Modul" in out


def test_report_works_without_loaded_module_and_too_long_is_refused(env, tmp_path):
    env.go_offline()
    assert env("melden", report(tmp_path, "Laden ging nicht."))[0] == 0
    code, out = env("melden", report(tmp_path, "zu lang " * 2000))
    assert code == 1 and "zu lang" in out


PROPOSAL = """# Vorschlag für module/<id>/abdeckung.md
id: probe-2026-NN
jahr: 2026
art: vorjahresprobe
quelle_ergebnis: lohnprogramm
merkmale:
  steuerklasse: 1
  kirchensteuer: nein
ergebnis:
  gleich: 3
  abweichung_erklaert: 0
  offen: 0
  nicht_abgedeckt: 0
eingaben_aus_ergebnis: []
luecken: []
zugestimmt: false
"""
COURSE = """id: gehalt-rueckwirkend
ausgedacht: false
herkunft: verfremdet
zugestimmt: true
zone: innen
ablauf:
- stand: {ab: 2026-01, beleg: Vertrag, bruttolohn_monat: 5000, steuerklasse: 1}
- {buchen: 2026-01..2026-03}
erwartet:
  differenz_in_anmeldung: 2026-04
notiz: Reihenfolge echt, Beträge ersetzt"""


def new_case(env, *args):
    code, out = env("melden", *args)
    assert code == 0 and "Restrisiko" in out, out
    path = Path(out.splitlines()[0].removeprefix("Vorlage: "))
    text = path.read_text(encoding="utf-8").replace("<kurzer Titel>", "Ein Fall")
    path.write_text(text.replace("## Modul\n\n<ausfüllen>", f"## Modul\n\n{MODULE}"), encoding="utf-8")
    return path


def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_result_needs_consent_then_opens_form(env, tmp_path):
    env("laden", MODULE)
    proposal = tmp_path / "abdeckung-vorschlag.yaml"
    proposal.write_text(PROPOSAL, encoding="utf-8")
    path = new_case(env, "ergebnis", proposal)
    code, out = env("melden", path)  # a draft is checked, never opened
    assert code == 0 and "Entwurf geprüft" in out and "https://github" not in out
    assert "zugestimmt: false" in path.read_text(encoding="utf-8")
    edit(path, "zugestimmt: false", "zugestimmt: true")
    code, out = env("melden", path)
    assert code == 0, out
    query = parse_qs(urlparse(next(x for x in out.splitlines() if x.startswith("https://"))).query)
    assert query["template"] == ["fall.yml"] and "gleich: 3" in query["fall"][0] and "notiz" not in query
    edit(path, "kirchensteuer: nein", "kirchensteuer: rk\n  bundesland: sachsen")
    edit(path, "luecken: []", "luecken: []\nbruttolohn: 5000")
    code, out = env("melden", path, "--trotzdem")
    assert code == 1 and "'rk'" in out and "'bundesland'" in out and "unbekanntes Feld: bruttolohn" in out


def test_result_without_proposal_explains(env):
    code, out = env("melden", "ergebnis")
    assert code == 1 and "Vorjahresprobe" in out


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("", "", None),
        ("ab: 2026-01", "ab: 2026-01-15", "Tagesdatum"),
        ("5000", "5123", "nicht auf 10 € gerundet"),
        ("herkunft: verfremdet", "herkunft: echt", "nur mit herkunft: verfremdet"),
        ("ausgedacht: false\nherkunft: verfremdet", "ausgedacht: true", "ausgedacht: false"),
        ("2026-04\n", "2026-04\n  lohnsteuer: 952.83\n", "Betrag mit Cent"),
        ("Beträge ersetzt", "Lohnsteuer 952,83", "Betrag mit Cent"),
        ("ablauf:", "ablauf: [", "YAML nicht lesbar"),
        ("beleg: Vertrag", "beleg: Vertrag vom 11.05.", "genauer Tag"),
        ("Beträge ersetzt", "bekannt am 11. Mai", "genauer Tag"),
    ],
)
def test_course_must_be_disguised(env, old, new, message):
    env("laden", MODULE)
    path = new_case(env, "ablauf")
    assert "noch auszufüllen" in env("melden", path)[1]
    edit(path, melden.COURSE, COURSE.replace(old, new) if old else COURSE)
    code, out = env("melden", path)
    assert (code, "https://github" in out) == ((0, True) if message is None else (1, False)), out
    assert message is None or message in out


@pytest.mark.parametrize(("real", "stops"), [(5000, True), (4870.55, True), (6200, False)])
def test_course_close_to_real_amount_is_found(env, tmp_path, real, stops):
    env("laden", MODULE)
    person = tmp_path / "akten/lohn/x/personen/1/angaben"
    person.mkdir(parents=True)
    (person / "stammdaten.yaml").write_text(f"staende:\n  - ab: 2026-01\n    bruttolohn_monat: {real}\n")
    path = new_case(env, "ablauf")
    edit(path, melden.COURSE, COURSE)
    code, out = env("melden", path)
    assert code == int(stops) and ("FUND" in out) == stops and str(real) not in out.replace(COURSE, "")[:400]


def test_draft_shows_all_problems_before_the_person_reads_it(env, tmp_path):
    """Seen with Gemma 4 26B: company name in the title, a day in the text, module not loaded."""
    assert "Noch kein Modul geladen" in env("melden", "ablauf")[1]
    env("laden", MODULE)
    folder = tmp_path / "akten/lohn/x/angaben"
    folder.mkdir(parents=True)
    (folder / "arbeitgeber.yaml").write_text("staende:\n- arbeitgeber:\n    name: Tannenwerk UG\n")
    path = new_case(env, "ablauf")
    edit(path, melden.COURSE, COURSE.replace("zugestimmt: true", "zugestimmt: false").replace("5000", "5123"))
    edit(path, "Ein Fall", "Ein Fall der Tannenwerk UG")
    edit(path, "wichtig?\n\n<ausfüllen>", "wichtig?\n\nBekannt seit 11.05., gebucht im Juni.")
    code, out = env("melden", path)
    assert code == 1 and "https://github" not in out
    assert "10 € gerundet" in out and "Feld name" in out and "genaues Datum" in out and "Tannenwerk" not in out
    edit(path, "5123", "5000")
    edit(path, " der Tannenwerk UG", "")
    edit(path, "seit 11.05.", "seit Mai")
    code, out = env("melden", path)
    assert code == 0 and "Entwurf geprüft" in out and "https://github" not in out
    assert path.read_text(encoding="utf-8").strip() in out  # Haiku 5.5 only summarised the draft


def test_case_needs_a_package_that_can_check(env):
    env("laden", MODULE)
    path = new_case(env, "ablauf")
    (env.data / "versionen/0.1.0/werkzeuge/beitrag_pruefen.py").unlink()
    code, out = env("melden", path)
    assert code == 1 and "zu alt" in out


def test_result_names_no_amounts():
    """Not even invented ones: a small model replaced real amounts and sent them along."""
    sys.path.insert(0, str(ROOT / "werkzeuge"))
    import beitrag_pruefen
    from pruefen import BLOCK, Module

    folder = ROOT / "module" / MODULE
    body = next(b for k, b in BLOCK.findall((folder / "abdeckung.md").read_text(encoding="utf-8")) if k == "abdeckung")
    text = f"```yaml schwarm:abdeckung\n{body}```\n\nLohnsteuer: 400 Euro\n"
    assert any("Betrag im Text" in p for p in beitrag_pruefen.problems(Module(folder), text))


def test_accepted_cases_of_the_module_pass_the_check():
    """The contribution check and pruefen.py agree on what is already in the repository."""
    sys.path.insert(0, str(ROOT / "werkzeuge"))
    import beitrag_pruefen
    from pruefen import BLOCK, Module

    folder = ROOT / "module" / MODULE
    for kind, body in BLOCK.findall((folder / "abdeckung.md").read_text(encoding="utf-8")):
        assert beitrag_pruefen.problems(Module(folder), f"```yaml schwarm:{kind}\n{body}```\n") == []


def test_form_fields_match_issue_templates():
    folder = ROOT.parent / ".github/.github/ISSUE_TEMPLATE"
    if not folder.is_dir():
        pytest.skip("Repository .github liegt nicht daneben")
    for kind, fields in melden.KINDS.items():
        form = yaml.safe_load((folder / f"{'fall' if kind in melden.CASES else kind}.yml").read_text(encoding="utf-8"))
        ids = {f["id"]: f for f in form["body"] if "id" in f}
        assert set(fields.values()) == set(ids) - {"geprueft"}
        assert {h: i for h, i in fields.items()} == {ids[i]["attributes"]["label"]: i for i in fields.values()}
        required = {i for i in fields.values() if ids[i].get("validations", {}).get("required")}
        assert required == {i for h, i in fields.items() if h not in melden.OPTIONAL}


def test_skill_versions_agree_and_newer_skill_is_announced(env):
    skill = yaml.safe_load((ROOT / "skills/schwarm/SKILL.md").read_text(encoding="utf-8").split("---")[1])
    source = (ROOT / "skills/schwarm/scripts/schwarm.py").read_text(encoding="utf-8")
    assert f'VERSION = "{skill["metadata"]["version"]}"' in source
    env("laden", MODULE)
    assert "Für den Skill selbst" not in env("stand", "--jetzt")[1]
    path = env.source / "status.json"
    path.write_text(json.dumps(json.loads(path.read_text(encoding="utf-8")) | {"skill": "9.0.0"}))
    assert "Für den Skill selbst gibt es Version 9.0.0" in env("stand", "--jetzt")[1]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
