# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "pytest>=8"]
# ///
"""The skill's launcher against a local release: uv run werkzeuge/tests/test_schwarm.py"""

import functools
import http.server
import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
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
    assert {"schwarm/SKILL.md", "schwarm/scripts/schwarm.py", "schwarm/references/akte.md", "schwarm/LICENSE"} == files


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


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
