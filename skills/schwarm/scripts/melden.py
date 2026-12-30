"""Prepare a report for the project without personal data. Standard library only.

A report is a Markdown file with fixed headings. It is checked for patterns of
personal data and for values from the person's own case files, then handed to
the browser as a filled GitHub form. Only a human can submit that form.
Findings name the kind and the line, never the value.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlencode

REPOSITORY = "https://github.com/schwarm-buerokratie/wissensbasis"
MAX_URL = 7000  # GitHub answers longer addresses with an error

# heading in the file -> field id of the issue form (.github, ISSUE_TEMPLATE)
KINDS = {
    "stolperstein": {
        "Modul": "modul",
        "Wo hat es gehakt?": "was",
        "Was hätte geholfen?": "hilfe",
        "Umgebung": "umgebung",
    },
    "fehler": {
        "Modul": "modul",
        "Was ist passiert?": "was",
        "Was wäre richtig gewesen, und woher weißt du das?": "erwartet",
        "Kleinster Fall mit ausgedachten Werten": "nachbau",
        "Umgebung": "umgebung",
    },
    # a real case, levels 1 and 2 of entscheidungen/0013
    "ergebnis": {
        "Modul": "modul",
        "Fall": "fall",
        "Was ist daran wichtig?": "notiz",
        "Umgebung": "umgebung",
    },
    "ablauf": {
        "Modul": "modul",
        "Fall": "fall",
        "Was ist daran wichtig?": "notiz",
        "Umgebung": "umgebung",
    },
}
CASES = {"ergebnis", "ablauf"}
OPTIONAL = {"Was hätte geholfen?", "Was ist daran wichtig?", "Umgebung"}
DISCLOSURE = (
    "Was du teilst, enthält keine Namen, Kennnummern oder echten Beträge. Dass dich jemand daraus wiedererkennt, "
    "ist sehr unwahrscheinlich. Das Restrisiko liegt bei Menschen, die schon etwas über dich wissen, und bei deinem "
    "GitHub-Namen, der neben dem Beitrag steht. Wenn du das vermeiden willst, reicht die Modulpatin ihn für dich ein. "
    "Ein Kirchensteuermerkmal sagt etwas über deine Religion. Was einmal öffentlich steht, lässt sich nicht "
    "vollständig zurückholen."
)
COURSE = """id: <kurzer-name>
ausgedacht: false
herkunft: verfremdet
zugestimmt: false            # true erst nach dem Ja der Person zum fertigen Text
zone: innen
ablauf:                      # nur Monate, runde Beträge, die nicht nah an den echten liegen
- stand: {ab: <JJJJ-MM>, beleg: <woher bekannt>, bruttolohn_monat: <Betrag>, steuerklasse: <Zahl>}
- {buchen: <JJJJ-MM..JJJJ-MM>}
- stand: {ab: <JJJJ-MM>, beleg: <was sich geändert hat und wann es bekannt wurde>}
- {abrechnen: <JJJJ-MM>}
erwartet:                    # was das Lohnprogramm getan hat, ohne Beträge
  differenz_in_anmeldung: <JJJJ-MM>
  berichtigte_anmeldung: <ja oder nein>
notiz: <was echt ist und was ersetzt wurde>"""
NEAR = 0.05  # a rounded value this close still shows the real one

# same patterns as PERSONAL_PATTERNS in werkzeuge/pruefen.py, plus contact data
PATTERNS = {
    "Steuer-ID": re.compile(r"(?<![\w/])\d{2} ?\d{3} ?\d{3} ?\d{3}(?![\w/])"),
    "IBAN": re.compile(r"\b[A-Z]{2}\d{2}(?: ?\d{4}){4,7}(?: ?\d{1,3})?\b"),
    "Steuernummer": re.compile(r"\b\d{2,3}/\d{3}/\d{4,5}\b"),
    "Versicherungsnummer": re.compile(r"\b\d{2}/\d{2}/\d\.\d{6}\.\d\b|\b\d{2} ?\d{6} ?[A-Z] ?\d{3}\b"),
    "E-Mail-Adresse": re.compile(r"[\w.+-]+@[\w-]+\.\w{2,}"),
    "Telefonnummer": re.compile(r"(?<![\w/])(?:\+49|0)[1-9]\d{1,4}[ /-]?\d{5,}\b"),
    "Ordner mit Benutzernamen": re.compile(r"/(?:Users|home)/[^/\s]+|[A-Z]:\\Users\\[^\\\s]+"),
}
# worth a look, but often harmless
HINTS = {
    "genaues Datum": re.compile(
        r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\.\d{1,2}\.\d{4}\b|(?<![\d.])(?:0?[1-9]|[12]\d|3[01])\.(?:0?[1-9]|1[0-2])\.(?!\d)"
    ),
    "Betrag mit Cent": re.compile(r"\d[.,]\d{2} ?(?:€|Euro\b|EUR\b)"),
}
CASE_LINE = re.compile(r"^[ \t]*(?:- )?(\w+):[ \t]+([^#\n]+)", re.M)
CASE_TEXT = {
    "name", "vorname", "nachname", "strasse", "plz", "ort", "finanzamt",
    "steuernummer", "steuer_id", "geburtsdatum", "iban", "versicherungsnummer",
}  # fmt: skip
CASE_MONEY = re.compile(r"lohn|beitrag|zuschuss|tantieme|vorjahr|betrag")
AMOUNT = re.compile(r"\d{3,}(\.\d+)?")


class ReportError(Exception):
    """The report cannot be used yet; the message says what to change."""


def template(kind: str, version: str | None, system: str, result: str = "") -> str:
    """The report to fill in; result is the proposal of the Vorjahresprobe."""
    lines = [f"# {kind.capitalize()}: <kurzer Titel>", ""]
    for heading in KINDS[kind]:
        lines += [f"## {heading}", ""]
        if heading == "Umgebung":
            lines += [f"Module {version or 'nicht geladen'}, {system}, <Agenten-Programm und Modell>", ""]
        elif heading == "Fall":
            block, body = ("szenario", COURSE) if kind == "ablauf" else ("abdeckung", result.strip())
            lines += [f"```yaml schwarm:{block}", body, "```", ""]
        else:
            lines += ["<ausfüllen>", ""]
    return "\n".join(lines)


def parse(text: str) -> tuple[str, str, dict[str, str]]:
    """Kind, title and the sections by heading."""
    first = re.match(r"\s*# (\w+): *(.+)", text)
    if not first or first[1].lower() not in KINDS:
        raise ReportError("Die erste Zeile muss '# Art: Titel' heißen, Art ist eine von: " + ", ".join(KINDS))
    kind, title = first[1].lower(), first[2].strip()
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    sections = {h.strip(): body.strip() for h, body in zip(parts[1::2], parts[2::2])}
    unknown = [h for h in sections if h not in KINDS[kind]]
    if unknown:
        raise ReportError(f"Unbekannte Überschrift: {', '.join(unknown)}. Erlaubt: {', '.join(KINDS[kind])}")
    empty = [h for h in KINDS[kind] if h not in OPTIONAL and sections.get(h, "") in ("", "<ausfüllen>")]
    if empty or "<" in title:
        raise ReportError(f"Noch auszufüllen: {', '.join((['Titel'] if '<' in title else []) + empty)}")
    sections = {h: b.replace(", <Agenten-Programm und Modell>", "") for h, b in sections.items()}
    return kind, title, {h: b for h, b in sections.items() if b and b != "<ausfüllen>"}


CONSENT = re.compile(r"^(zugestimmt:[ \t]*)(\w+)", re.M)


def has_consent(text: str) -> bool:
    found = CONSENT.search(text)
    return bool(found) and found[2].lower() in ("true", "ja", "yes")


def with_consent(text: str) -> str:
    return CONSENT.sub(r"\1true", text, count=1)


def case_lines(folder: Path | None):
    """Field name and value of every line in the person's case files."""
    if not folder or not folder.is_dir():
        return
    for path in folder.rglob("*.yaml"):
        for key, raw in CASE_LINE.findall(path.read_text(encoding="utf-8", errors="replace")):
            yield key, raw.strip().strip("\"'")


def case_values(folder: Path | None) -> dict[str, set[str]]:
    """Values of the person's case files that must not appear, by field name."""
    values: dict[str, set[str]] = {}
    for key, value in case_lines(folder):
        if key in CASE_TEXT and len(value) >= 3 and value != "null" and not re.fullmatch(r"[0/ -]+", value):
            values.setdefault(key, set()).add(value)
        elif CASE_MONEY.search(key) and AMOUNT.fullmatch(value):
            values.setdefault(key, set()).update(money_forms(float(value)))
    return values


def near_values(text: str, folder: Path | None) -> list[str]:
    """Replaced amounts that still lie close to the real one of the same field."""
    real: dict[str, set[float]] = {}
    for key, value in case_lines(folder):
        if CASE_MONEY.search(key) and AMOUNT.fullmatch(value):
            real.setdefault(key, set()).add(float(value))
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        for key, value in re.findall(r"(\w+): *(\d{3,}(?:\.\d+)?)(?![\w.-])", line):
            if any(0 < abs(float(value) - r) <= NEAR * r for r in real.get(key, ())):
                found.append(f"Zeile {number}: {key} liegt nah am Wert in deiner Akte, nimm einen anderen runden")
    return found


def money_forms(amount: float) -> set[str]:
    whole = int(amount)
    grouped = f"{whole:,}".replace(",", ".")
    if amount == whole:
        return {str(whole), grouped}
    cents = f"{amount:.2f}"[-2:]
    return {f"{whole}.{cents}", f"{whole},{cents}", f"{grouped},{cents}"}


def check(text: str, folder: Path | None) -> tuple[list[str], list[str]]:
    """(findings, hints), each with the line number and without the value."""
    findings, hints = [], []
    known = case_values(folder)
    for number, line in enumerate(text.splitlines(), 1):
        for label, pattern in PATTERNS.items():
            if any(looks_real(m[0]) for m in pattern.finditer(line)):
                findings.append(f"Zeile {number}: sieht aus wie {label}")
        for key, values in known.items():
            if any(re.search(rf"(?<!\w){re.escape(v)}(?!\w)", line, re.I) for v in values):
                findings.append(f"Zeile {number}: enthält einen Wert aus deiner Akte (Feld {key})")
        for label, pattern in HINTS.items():
            if pattern.search(line):
                hints.append(f"Zeile {number}: {label}")
    return findings, hints


def looks_real(match: str) -> bool:
    """Trailing zeros mark a placeholder, as in werkzeuge/pruefen.py."""
    digits = re.sub(r"\D", "", match)
    return len(digits) < 5 or digits[-5:] != "00000"


def form_url(kind: str, title: str, sections: dict[str, str]) -> str:
    form = "fall" if kind in CASES else kind
    query = {"template": f"{form}.yml", "title": f"[{kind.capitalize()}] {title}"}
    query |= {KINDS[kind][heading]: body for heading, body in sections.items()}
    url = f"{REPOSITORY}/issues/new?{urlencode(query)}"
    if len(url) > MAX_URL:
        raise ReportError("Die Meldung ist zu lang für das Formular. Kürze sie auf das Wesentliche.")
    return url
