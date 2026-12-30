# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Load modules of the Schwarm-Bürokratie and run their tools locally.

Usage: uv run <skill>/scripts/schwarm.py <befehl>

  finden                          Module mit Zielgruppe und Reifegrad
  laden <modul>                   freigegebene Version holen
  stand [<modul>] [--jetzt]       Version, Warnungen, Rechtsstand
  regeln <modul> [<angaben>]      Regeln, offene Fragen und Lücken für den Fall
  rechnen <modul> <datei.yaml>    Beträge berechnen
  akte ort|liste|neu|person ...   Akten der Person
  melden stolperstein|fehler      Vorlage für eine Meldung ans Projekt anlegen
  melden ergebnis <vorschlag>     Ergebnis der Vorjahresprobe beisteuern, ohne Beträge
  melden ablauf                   verfremdeten Ablauf eines echten Falls beisteuern
  melden <datei> [--trotzdem]     prüfen und als Formular im Browser öffnen
  werkzeug <name> ...             jedes andere Werkzeug des Pakets

Standard library only. The logic lives in functions that return plain data; the
command line prints it, a later MCP server can reuse it. Only public files are
requested, nothing from a case file leaves the machine.

Exit codes: 0 ok, 1 error, 2 wrong usage. Tools of the package keep their own.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import webbrowser
import zipfile
from pathlib import Path

import melden

VERSION = "0.2.0"  # of this skill, as in SKILL.md
SCRIPT = Path(__file__).resolve()
DEFAULT_SOURCE = "https://github.com/schwarm-buerokratie/wissensbasis/releases/latest/download/"
CHECK_INTERVAL = dt.timedelta(days=1)
MAX_PACKAGE_BYTES = 50_000_000
VERSION_PATTERN = re.compile(r"\d+\.\d+\.\d+(-[a-z0-9.]+)?")


RESPONSIBILITY = (
    "Die Schwarm-Bürokratie ist ein freies Open-Source-Projekt. Ich arbeite dir zu: Ich erkläre, rechne und "
    "bereite vor. Du prüfst die Ergebnisse, entscheidest und reichst selbst ein. Die Verantwortung für das, was "
    "du abgibst, liegt bei dir. Das Projekt sagt nicht zu, dass jedes Ergebnis richtig und aktuell ist, und "
    "ersetzt keine Steuer- oder Rechtsberatung. Mehr dazu: "
    "https://github.com/schwarm-buerokratie/wissensbasis#was-wir-zusagen-und-was-nicht"
)
HANDOVER = "Vorbereitungshilfe, vor dem Absenden selbst prüfen. Entscheidung und Verantwortung liegen bei dir."


class SchwarmError(Exception):
    """An error with a message for the agent, naming the next step."""


# --- places -----------------------------------------------------------------


def load_settings() -> dict:
    """einstellungen.json next to the script redirects everything, for tests."""
    path = SCRIPT.with_name("einstellungen.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


SETTINGS = load_settings()


def data_dir() -> Path:
    if SETTINGS.get("daten"):
        return Path(SETTINGS["daten"])
    if os.environ.get("SCHWARM_DATEN"):
        return Path(os.environ["SCHWARM_DATEN"]).expanduser()
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "schwarm-buerokratie"
    return Path.home() / ".local" / "share" / "schwarm-buerokratie"


def akten_dir() -> Path | None:
    """The folder the person chose. There is no default: next to a loaded
    package a case file could be lost with an update."""
    value = SETTINGS.get("akten") or os.environ.get("SCHWARM_AKTEN")
    if value:
        return Path(value).expanduser()
    config = Path.home() / ".config" / "schwarm-buerokratie" / "akten"
    if config.exists() and config.read_text(encoding="utf-8").strip():
        return Path(config.read_text(encoding="utf-8").strip()).expanduser()
    return None


def read_json(path: Path, default: dict) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".neu")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


# --- source -----------------------------------------------------------------


def fetch(name: str, headers: dict | None = None):
    base = SETTINGS.get("quelle") or os.environ.get("SCHWARM_QUELLE") or DEFAULT_SOURCE
    request = urllib.request.Request(base.rstrip("/") + "/" + name, headers=headers or {})
    return urllib.request.urlopen(request, timeout=15)


def get_status(force: bool = False) -> tuple[dict, str | None]:
    """The status file, fetched at most once a day. Returns it with a note if
    the check failed and an older copy is used."""
    cache_path = data_dir() / "status-cache.json"
    cache = read_json(cache_path, {})
    now = dt.datetime.now(dt.timezone.utc)
    if cache and not force:
        if now - dt.datetime.fromisoformat(cache["geprueft"]) < CHECK_INTERVAL:
            return cache["status"], None
    headers = {}
    if cache.get("etag"):
        headers["If-None-Match"] = cache["etag"]
    if cache.get("geaendert"):
        headers["If-Modified-Since"] = cache["geaendert"]
    try:
        with fetch("status.json", headers) as response:
            cache = {
                "status": json.loads(response.read(100_000)),
                "etag": response.headers.get("ETag"),
                "geaendert": response.headers.get("Last-Modified"),
            }
    except urllib.error.HTTPError as error:
        if error.code != 304:
            return offline(cache, error)
    except (OSError, ValueError) as error:
        return offline(cache, error)
    cache["geprueft"] = now.isoformat()
    write_json(cache_path, cache)
    return cache["status"], None


def offline(cache: dict, error: Exception) -> tuple[dict, str]:
    if not cache:
        raise SchwarmError(
            f"Verzeichnis nicht erreichbar ({error}). Prüfe, ob dein Programm "
            "Netzzugriff für diesen Befehl erlaubt, und rufe ihn dann noch einmal auf. "
            "Klappt es wieder nicht, hör auf und sag es der Person. Such nicht selbst auf dem Rechner nach der Ursache."
        )
    return cache["status"], f"Nachsehen nicht möglich, letzter Stand vom {cache['geprueft'][:10]}"


# --- functions --------------------------------------------------------------


def find_module(status: dict, module: str) -> dict:
    for entry in status["module"]:
        if entry["id"] == module:
            return entry
    known = ", ".join(entry["id"] for entry in status["module"])
    raise SchwarmError(f"Modul '{module}' gibt es nicht. Vorhanden: {known}")


def active_version() -> str | None:
    version = read_json(data_dir() / "aktiv.json", {}).get("version")
    return version if version and (data_dir() / "versionen" / version).is_dir() else None


def package_dir() -> Path:
    version = active_version()
    if not version:
        raise SchwarmError(f"Noch kein Modul geladen. Nächster Schritt: {call('laden <modul>')}")
    return data_dir() / "versionen" / version


def load(module: str) -> Path:
    """Fetch the released package, check it and make it the active version."""
    status, _ = get_status(force=True)
    find_module(status, module)
    version = status["version"]
    if not VERSION_PATTERN.fullmatch(version):
        raise SchwarmError("Statusdatei nennt keine gültige Version")
    target = data_dir() / "versionen" / version
    if not target.is_dir():
        name = f"schwarm-{version}.zip"
        try:
            with fetch(name) as response:
                data = response.read(MAX_PACKAGE_BYTES + 1)
        except OSError as error:
            raise SchwarmError(f"Paket {name} nicht erreichbar ({error})") from error
        if len(data) > MAX_PACKAGE_BYTES:
            raise SchwarmError("Paket ist größer als erlaubt, nichts geladen")
        if hashlib.sha256(data).hexdigest() != status["sha256"]:
            raise SchwarmError("Prüfsumme des Pakets stimmt nicht, nichts geladen")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                archive.extractall(tmp)
            shutil.move(tmp, target)
            Path(tmp).mkdir(exist_ok=True)  # the context manager removes it
    write_json(data_dir() / "aktiv.json", {"version": version})
    return target / "module" / module / "SKILL.md"


def state(module: str | None = None, force: bool = False) -> dict:
    status, note = get_status(force)
    modules = [find_module(status, module)] if module else status["module"]
    active = active_version()
    return {
        "geladen": active,
        "neueste": status["version"],
        "aktuell": active == status["version"],
        "aenderungen": status.get("aenderungen", []) if active and active != status["version"] else [],
        "module": modules,
        "skill": status.get("skill", VERSION),
        "hinweis": note,
    }


def checked_cases() -> dict:
    """Result of the last case check per module and package version."""
    return read_json(data_dir() / "fallpruefung.json", {})


def check_case(module: str, args: list[str]) -> int:
    code = run_tool("regeln_fuer_fall", [f"module/{module}", *args])
    if args and code in (0, 3):  # without answers nothing was checked
        write_json(data_dir() / "fallpruefung.json", checked_cases() | {module: {"code": code, "version": active_version()}})
    return code


def run_tool(name: str, args: list[str]) -> int:
    root = package_dir()
    name = name.removesuffix(".py")
    script = root / "werkzeuge" / f"{name}.py"
    if not re.fullmatch(r"[a-z_]+", name) or not script.exists():
        raise SchwarmError(f"Werkzeug '{name}' gibt es in dieser Version nicht")
    # module/... in a text of the package means the package, not the current folder
    args = [str(root / a) if a.startswith("module/") and not Path(a).exists() else a for a in args]
    env = os.environ | {"PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    akten = akten_dir()
    if akten:
        env["SCHWARM_AKTEN"] = str(akten)
    result = subprocess.run(
        ["uv", "run", "--quiet", str(script), *args], env=env, capture_output=True, encoding="utf-8"
    )
    # messages of the tools name repository paths
    own = f"uv run {quote(SCRIPT)} werkzeug "
    for text, stream in ((result.stdout, sys.stdout), (result.stderr, sys.stderr)):
        stream.write(re.sub(r"uv run werkzeuge/([a-z_]+)\.py", lambda m: own + m[1], text))
    return result.returncode


# --- command line -----------------------------------------------------------


def quote(path: Path) -> str:
    return f'"{path}"' if " " in str(path) else str(path)


def version_key(version: str) -> list[int]:
    return [int(n) for n in re.findall(r"\d+", version)[:3]]


def call(rest: str) -> str:
    return f"uv run {quote(SCRIPT)} {rest}"


def print_state(info: dict) -> None:
    if info["hinweis"]:
        print(f"HINWEIS  {info['hinweis']}")
    if version_key(info["skill"]) > version_key(VERSION):
        print(
            f"HINWEIS  Für den Skill selbst gibt es Version {info['skill']}, installiert ist {VERSION}. Sag der "
            "Person, wie sie ihn aktualisiert: https://github.com/schwarm-buerokratie/wissensbasis/blob/main/INSTALLATION.md"
        )
    for entry in info["module"]:
        if info["geladen"] is None:
            print(f"--   {entry['id']}: nicht geladen, freigegeben ist {info['neueste']}")
        elif info["aktuell"]:
            print(f"OK   {entry['id']} {info['geladen']} aktuell, Rechtsstand geprüft bis {entry['rechtsstand_bis']}")
        else:
            print(f"NEU  {entry['id']}: geladen {info['geladen']}, freigegeben {info['neueste']}")
            for change in info["aenderungen"]:
                print(f"     Änderung: {change}")
            print(f"     Frag die Person, ob du aktualisieren sollst: {call('laden ' + entry['id'])}")
        for warning in entry.get("warnungen", []):
            print(f"WARNUNG  {warning}")


def cmd_find() -> int:
    status, note = get_status()
    if note:
        print(f"HINWEIS  {note}")
    for entry in status["module"]:
        print(f"{entry['id']}: {entry['titel']}")
        print(f"  Für: {entry['fuer']}")
        print(f"  Nicht für: {entry['nicht_fuer']}")
        print(f"  Reifegrad {entry['reifegrad']} von 3, fachlich begleitet: {'ja' if entry['fachlich_begleitet'] else 'nein'}")
    print("Andere Vorgänge gibt es noch nicht. Sag das der Person, wenn nichts passt.")
    print(f"Nächster Schritt: Passt ein Modul, dann {call('laden <modul>')}")
    return 0


def cmd_load(module: str) -> int:
    skill = load(module)
    print_state(state(module))
    print(f"Sag der Person jetzt, wörtlich: {RESPONSIBILITY}")
    print(f"Anleitung: {skill}")
    print(f"Befehle der Form 'uv run werkzeuge/NAME.py ...' darin rufst du so auf: {call('werkzeug NAME ...')}")
    print(f"Nächster Schritt: Antworten in eine Datei schreiben und prüfen, ob der Fall passt: {call(f'regeln {module} <angaben.yaml>')}")
    return 0


def cmd_new_report(kind: str, proposal: str | None = None) -> int:
    result = ""
    if kind == "ergebnis":
        if not proposal or not Path(proposal).is_file():
            raise SchwarmError(
                "Dafür braucht es das Ergebnis einer Vorjahresprobe (abdeckung-vorschlag.yaml im Probenordner der Akte): "
                + call("melden ergebnis <abdeckung-vorschlag.yaml>")
            )
        lines = Path(proposal).read_text(encoding="utf-8").splitlines()
        result = "\n".join(line for line in lines if not line.startswith("#"))
    if kind in melden.CASES:
        package_dir()  # the check needs the module, say so before the work starts
    folder = data_dir() / "meldungen"
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{dt.date.today().isoformat()}-{kind}"
    path = next(p for n in range(1, 1000) if not (p := folder / f"{stem}-{n}.md").exists())
    path.write_text(melden.template(kind, active_version(), {"Darwin": "macOS"}.get(platform.system(), platform.system()), result), encoding="utf-8")
    print(f"Vorlage: {path}")
    if kind in melden.CASES:
        print("Füll sie aus. Behalte, was passiert ist und in welcher Reihenfolge, und ersetz alle Beträge.")
        print(f"Sag der Person vor ihrer Entscheidung, wörtlich: {melden.DISCLOSURE}")
        print(f"Nächster Schritt: Ausgefüllten Text prüfen, geöffnet wird dabei nichts: {call(f'melden {quote(path)}')}")
        return 0
    print("Füll sie aus, ohne Namen, Kennnummern und echte Beträge. Ein Fehler wird mit ausgedachten Werten nachgebaut.")
    print(f"Nächster Schritt: Text der Person vollständig zeigen, nach ihrem Ja: {call(f'melden {quote(path)}')}")
    return 0


def case_format_ok(module: str, text: str) -> bool:
    """Check the format as if the person had agreed, so a draft can be checked before they read it."""
    root = package_dir()
    if not (root / "werkzeuge/beitrag_pruefen.py").exists():
        raise SchwarmError(f"Dafür ist die geladene Version zu alt. Frag die Person, ob du aktualisieren sollst: {call('laden <modul>')}")
    if not re.fullmatch(r"[a-z0-9-]+", module) or not (root / "module" / module).is_dir():
        raise SchwarmError("Unter 'Modul' muss die Kennung eines geladenen Moduls stehen, wie 'finden' sie nennt.")
    with tempfile.TemporaryDirectory() as tmp:
        draft = Path(tmp) / "beitrag.md"
        draft.write_text(melden.with_consent(text), encoding="utf-8")
        return run_tool("beitrag_pruefen", [str(root / "module" / module), str(draft)]) == 0


def cmd_report(file: str, despite: bool) -> int:
    path = Path(file)
    if not path.is_file():
        raise SchwarmError(f"Datei nicht gefunden: {file}. Vorlage anlegen: {call('melden stolperstein|fehler')}")
    text = path.read_text(encoding="utf-8")
    try:
        kind, title, sections = melden.parse(text)
        url = melden.form_url(kind, title, sections)
    except melden.ReportError as error:
        raise SchwarmError(str(error)) from error
    is_case = kind in melden.CASES
    format_ok = not is_case or case_format_ok(sections["Modul"], text)
    findings, hints = melden.check(text, akten_dir())
    if is_case:  # a case names months only, in the free text as well
        findings += [h for h in hints if h.endswith("genaues Datum")]
        hints = [h for h in hints if h not in findings]
    if kind == "ablauf":
        findings += melden.near_values(text, akten_dir())
    for hint in hints:
        print(f"HINWEIS  {hint}. Ist es ausgedacht oder unverfänglich?")
    for finding in findings:
        print(f"FUND  {finding}")
    if not format_ok:
        print("Nichts geöffnet. So nimmt das Projekt den Fall nicht an. Ändere die Stellen und prüf noch einmal.")
        return 1
    if is_case and not melden.has_consent(text):
        if findings:
            print("Nichts geöffnet. Ändere die Stellen und prüf noch einmal, bevor du den Text zeigst. Ist ein Fund sicher")
            print("harmlos, nenn ihn der Person zusammen mit dem Text.")
            return 1
        print("OK   Entwurf geprüft, nichts geöffnet. Dieser Text würde öffentlich:\n")
        print(f"{text.strip()}\n")
        print("Kopier den Text zwischen OK und dieser Zeile Wort für Wort in deine Antwort, auch den Block unter 'Fall'.")
        print("Eine Zusammenfassung oder der Dateipfad reicht nicht, die Person sieht diese Ausgabe nicht. Frag dann, ob sie zustimmt.")
        print(f"Erst nach ihrem Ja: zugestimmt: true setzen, dann noch einmal {call(f'melden {quote(path)}')}")
        return 0
    if findings and not despite:
        print("Nichts geöffnet. Ändere die Stellen. Ist ein Fund harmlos, etwa weil der Wert ausgedacht ist, und")
        print(f"die Person bestätigt das ausdrücklich: {call(f'melden {quote(path)} --trotzdem')}")
        return 1
    if SETTINGS.get("browser") == "aus" or not webbrowser.open(url):
        print(f"Kein Browser geöffnet. Die Person öffnet diese Adresse selbst:\n{url}")
    else:
        print("OK   Formular im Browser geöffnet, noch nichts abgeschickt.")
    print("Sag der Person: Lies den Text im Formular und schick ihn selbst ab. Dein GitHub-Name steht dann öffentlich")
    print("daneben, und was einmal dort steht, lässt sich nicht vollständig zurückholen.")
    print(f"Zum Abschicken braucht es ein GitHub-Konto. Ohne Konto bleibt die Meldung nur hier: {path}")
    return 0


def log(argv: list[str], code: int) -> None:
    if SETTINGS.get("protokoll"):
        with open(SETTINGS["protokoll"], "a", encoding="utf-8") as f:
            f.write(json.dumps({"befehl": argv, "code": code}, ensure_ascii=False) + "\n")


def main(argv: list[str]) -> int:
    match argv:
        case ["finden"]:
            return cmd_find()
        case ["laden", module]:
            return cmd_load(module)
        case ["stand", *rest] if len([r for r in rest if r != "--jetzt"]) <= 1:
            names = [r for r in rest if r != "--jetzt"]
            print_state(state(names[0] if names else None, force="--jetzt" in rest))
            return 0
        case ["regeln", module, *rest] if len(rest) <= 1:
            return check_case(module, rest)
        case ["rechnen", module, file]:
            tools = read_json(package_dir() / "befehle.json", {}).get("rechnen", {})
            if module not in tools:
                raise SchwarmError(f"Das Modul '{module}' hat keinen Rechner")
            if not Path(file).is_file():
                raise SchwarmError(f"Datei nicht gefunden: {file}")
            print_state(state(module))
            checked = checked_cases().get(module, {})
            if checked.get("version") != active_version():
                print(f"WARNUNG  Der Fall ist noch nicht geprüft. Zuerst: {call(f'regeln {module} <angaben.yaml>')}")
            elif checked["code"] == 3:
                print("WARNUNG  Die letzte Fallprüfung ergab: passt nicht zum Modul. Ein Betrag wäre nicht verlässlich.")
            code = run_tool(tools[module], [file])
            print(f"\nSag der Person zum Ergebnis: {HANDOVER}")
            return code
        case ["akte", *rest] if rest:
            if akten_dir() is None and rest[0] != "ort":
                raise SchwarmError(
                    "Noch kein Aktenort gewählt. Frag die Person nach einem Ordner und setze ihn: "
                    + call("akte ort <ordner>")
                )
            if akten_dir() is None and rest == ["ort"]:
                print("Noch kein Aktenort gewählt.")
                return 0
            return run_tool("akte", rest)
        case ["melden", kind] if kind in melden.KINDS:
            return cmd_new_report(kind)
        case ["melden", "ergebnis", proposal]:
            return cmd_new_report("ergebnis", proposal)
        case ["melden", file] | ["melden", file, "--trotzdem"]:
            return cmd_report(file, despite=argv[-1] == "--trotzdem")
        case ["werkzeug", name, *rest]:
            return run_tool(name, rest)
    print(__doc__)
    return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        exit_code = main(sys.argv[1:])
    except SchwarmError as error:
        print(f"FEHLER  {error}")
        exit_code = 1
    except PermissionError as error:
        print(f"FEHLER  Kein Schreibzugriff ({error.filename}). Bitte die Person um Freigabe für diesen Ordner.")
        exit_code = 1
    log(sys.argv[1:], exit_code)
    sys.exit(exit_code)
