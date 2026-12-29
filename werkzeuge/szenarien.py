# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Run the scenario catalogue of a module against the payroll tools.

Usage:
  uv run werkzeuge/szenarien.py module/lohnsteuer-anmeldung [--id ID ...] [-v]
  uv run werkzeuge/szenarien.py <akte>/szenarien            (private, 0013)

Each schwarm:szenario block (entscheidungen/0012) is played in a fresh,
temporary Lohnakte (Entscheidung 0014): states are split into
angaben/arbeitgeber.yaml and personen/1/angaben/stammdaten.yaml (a state with
fall.weitere_beschaeftigte: ja adds a person 2 from that month), months are booked with
lohnbelege.py, the DLS export with lohn_dls.py. Every key under `erwartet`
then gets one of these results:

  ok        the tools behave as expected
  FEHLER    the tools behave differently
  offen     they differ, but the scenario is marked offen: true, so the
            expectation itself still waits for a decision
  Agent     the expectation concerns the agent or the person (question,
            document, hint), the tools cannot show it
  fehlt     the tools have no function for it yet

Where the scenario has no `korrektur` step, the runner corrects stale months
the way the tools do by default, so the expectation on the filing period
tests that default.

Real cases in an Akte (0013) may expect exact amounts with
`lohnsteuer_je_monat` and `soli_je_monat`: `{JJJJ-MM: neu}` or
`{JJJJ-MM: {alt: .., neu: ..}}` (first booking and value after all corrections).

Output names months, fields, ids and relative deviations only, never amounts.
Exit codes: 0 no FEHLER, 1 at least one FEHLER, 2 usage error.
"""

from __future__ import annotations

import contextlib
import io
import re
import sys
import tempfile
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import lohn_dls  # noqa: E402
import lohnakte  # noqa: E402
import lohnangaben as la  # noqa: E402
import lohnbelege  # noqa: E402
import lohnkonto as lk  # noqa: E402
from lohnsteuer import PAP_FOR_YEAR, PAP_VERSIONS, InputError, compute_month  # noqa: E402
from pruefen import BLOCK, Module  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
PERSONS = REPO / "szenarien" / "personen.md"
DEFAULT_MODULE = REPO / "module" / "lohnsteuer-anmeldung"

AGENT_KEYS = {
    "hinweis",
    "warnung",
    "rueckfrage",
    "unterlage_erfragt",
    "beleg_verlangt",
    "korrektur_pflicht",
    "anmeldungen",
    "lohnsteuerbescheinigung",
    "keine_lohnabrechnung_fuer",
    "jahresarbeitslohn",
    "altersentlastungsbetrag",
    "nach_bestaetigung",
}
MISSING_KEYS = {
    "keine_weiteren_anmeldungen",
}
# words of the change report for keys the catalogue uses in aenderung_erkannt
CHANGE_WORDS = {
    "erster_abrechnungsmonat": "Erster Abrechnungsmonat",
    "jahresabschluss": "Jahresabschluss",
    "sonstiger_bezug_faellig": "fällig",
    "neues_kalenderjahr": "Kalenderjahr",
    "elstam_abruf": "ELStAM-Abruf",
    "sonstiger_bezug": "Sonstiger Bezug",
}
EIGHT_PERCENT = {"bayern", "baden-wuerttemberg", "baden-württemberg"}


def months_of(value) -> list[str]:
    """'2027-01..2027-03', ['2027-01', ...] or '2027-05' as a list of months."""
    items = value if isinstance(value, list) else [value]
    out: list[str] = []
    for item in items:
        item = str(item)
        if ".." in item:
            start, end = item.split("..")
            m = start
            while m <= end:
                out.append(m)
                m = la.next_month(m)
        elif re.fullmatch(r"\d{4}-\d{2}", item):
            out.append(item)
    return out


def period(value: str, rhythm: str) -> tuple[int, int] | None:
    """'2027-05', '2027-Q2' or '2027' as (year, DLS period code)."""
    value = str(value)
    if m := re.fullmatch(r"(\d{4})-Q([1-4])", value):
        return int(m[1]), 40 + int(m[2])
    if re.fullmatch(r"\d{4}", value):
        return int(value), 19
    if re.fullmatch(r"\d{4}-\d{2}", value):
        return lk.filing_period(value, rhythm)
    return None


def load_blocks(path: Path, kind: str) -> list[dict]:
    files = [path] if path.is_file() else sorted(path.glob("*.md"))
    out = []
    for f in files:
        for k, body in BLOCK.findall(f.read_text()):
            if k == kind:
                out.append(yaml.safe_load(body))
    return out


def merge(base: dict, extra: dict) -> dict:
    out = dict(base)
    for k, v in extra.items():
        if k in la.GROUPS and isinstance(v, dict):
            out[k] = {**(out.get(k) or {}), **v}
        else:
            out[k] = v
    return out


def first_state(person: dict | None, stand: dict) -> dict:
    """Invented base data, the person's features, then the scenario's first state."""
    example = yaml.safe_load((DEFAULT_MODULE / "beispiel-abrechnung.yaml").read_text())
    for k in ("monat", "zahltag", "elstam_abruf", "geburtsjahr", "sachbezug"):
        example.pop(k, None)
    base = {
        **example,
        "steuerfreier_sachbezug_monat": 0,
        "kirchensteuer": "keine",
        "kinderfreibetraege": 0,
        "anmeldezeitraum": "monat",
        "fall": {
            "rechtsform": "ug",
            "beteiligung_prozent": 100,
            "weitere_beschaeftigte": "nein",
            "rentenversicherungspflichtig": "nein",
            "sonderverguetungen": "nein",
            "tantieme": "nein",
            "elster_zertifikat": "ja",
            "elstam_angemeldet": "ja",
            "lohnsteuer_vorjahr": 9000,
        },
    }
    if person:
        f = person.get("merkmale") or {}
        for k in ("steuerklasse", "kinderfreibetraege", "kirchensteuer"):
            if k in f:
                base[k] = f[k]
        if f.get("kirchensteuersatz") == 8:
            base["bundesland"] = "bayern"
        if "krankenversicherung" in f:
            base["krankenversicherung"] = (
                "privat" if f["krankenversicherung"] == "privat" else "gesetzlich"
            )
        if "alter" in f:
            base["arbeitnehmer"] = {
                **base["arbeitnehmer"],
                "geburtsdatum": f"{2027 - int(f['alter'])}-01-01",
            }
        base.update(person.get("beispielwerte") or {})
        if base["krankenversicherung"] != "privat":
            base.pop("pkv_basisbeitrag_monat", None)
    state = merge(base, {k: v for k, v in stand.items() if k != "ab"})
    return {
        "ab": str(stand["ab"]),
        "beleg": stand.get("beleg") or "Szenario",
        **{k: v for k, v in state.items() if k != "beleg"},
    }


@dataclass
class Run:
    root: Path
    states: list[dict] = field(default_factory=list)
    extras: dict[str, dict] = field(default_factory=dict)
    changes: dict[str, list[str]] = field(default_factory=dict)
    stale: dict[str, list[str]] = field(default_factory=dict)
    refused: dict[str, bool] = field(
        default_factory=dict
    )  # unconfirmed booking refused
    refused_confirmed: dict[str, bool] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    texts: dict[str, list[str]] = field(default_factory=dict)
    corrected: list[str] = field(default_factory=list)
    dls: dict[int, Path] = field(default_factory=dict)
    last_month: str = ""
    unsupported: list[str] = field(default_factory=list)

    # The scenario's person is Personalnummer 1 of a Lohnakte (Entscheidung 0014).
    @property
    def akte(self) -> Path:
        return self.root / "akte"

    @property
    def person(self) -> Path:
        return self.akte / "personen" / "1"

    @property
    def angaben(self) -> Path:
        return self.person / "angaben"

    def belege(self, month: str) -> Path:
        return self.person / "belege" / month[:4]

    def write_states(self) -> None:
        """Split the states into employer and person; weitere_beschaeftigte adds a person 2."""
        employer, person = [], []
        for st in self.states:
            e, p = lohnakte.split_state(st)
            if e:
                employer.append(e)
            if p:
                person.append(p)
        if employer and person and employer[0]["ab"] > person[0]["ab"]:
            employer[0]["ab"] = person[0]["ab"]
        self.angaben.mkdir(parents=True, exist_ok=True)
        (self.akte / "angaben").mkdir(parents=True, exist_ok=True)
        (self.akte / "angaben" / lohnakte.EMPLOYER_FILE).write_text(
            yaml.safe_dump({"staende": employer}, allow_unicode=True)
        )
        (self.angaben / "stammdaten.yaml").write_text(
            yaml.safe_dump({"staende": person}, allow_unicode=True)
        )
        self.write_other_person()

    def write_other_person(self) -> None:
        """A second person from the month a state says weitere_beschaeftigte: ja."""
        start = end = None
        for st in self.states:
            flag = (st.get("fall") or {}).get("weitere_beschaeftigte")
            if flag == "ja" and start is None:
                start = st["ab"]
            elif flag == "nein" and start is not None and end is None:
                end = la.previous_month(st["ab"])
        folder = self.akte / "personen" / "2" / "angaben"
        if start is None:
            if folder.exists():
                (folder / "stammdaten.yaml").unlink(missing_ok=True)
            return
        folder.mkdir(parents=True, exist_ok=True)
        an = {"personalnummer": "2", **({"austritt": f"{end}-28"} if end else {})}
        other = {
            "ab": start,
            "beleg": "Szenario: weitere Person bekommt Lohn",
            "arbeitnehmer": an,
            "bruttolohn_monat": 500,
            "steuerklasse": 6,
            "krankenversicherung": "gesetzlich",
        }
        (folder / "stammdaten.yaml").write_text(yaml.safe_dump({"staende": [other]}, allow_unicode=True))

    def month_file(self, month: str) -> Path:
        path = self.angaben / f"{month}.yaml"
        data = {"monat": month, "zahltag": f"{month}-28", **self.extras.get(month, {})}
        path.write_text(
            yaml.safe_dump(data, allow_unicode=True, default_flow_style=False)
        )
        return path

    def call(self, args: list[str]) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                rc = lohnbelege.main(args)
            except (InputError, lk.LedgerError, ValueError, KeyError) as exc:
                print(f"Fehler: {exc}")
                rc = 1
        return rc, out.getvalue()

    def book(self, month: str, confirm: bool = True, extra: tuple = ()) -> int:
        args = [str(self.month_file(month)), str(self.belege(month)), *extra]
        rc, text = self.call(args + (["--aenderungen-bestaetigt"] if confirm else []))
        self.texts.setdefault(month, []).append(text)
        if rc and confirm:
            self.errors.append(f"{month}: {first_line(text)}")
        return rc

    def journal(self, year: str) -> list[dict]:
        return lk.read(self.person / "belege" / year / f"lohnjournal-{year}.csv")

    def all_journal(self) -> list[dict]:
        base = self.person / "belege"
        return [
            r
            for d in sorted(base.glob("*"))
            for r in lk.read(d / f"lohnjournal-{d.name}.csv")
        ]

    def resolved(self, month: str):
        return la.resolve(self.month_file(month), check_booked=False)

    def rhythm(self, month: str) -> str:
        try:
            return self.resolved(month).data.get("anmeldezeitraum", "monat")
        except InputError:
            return "monat"


def first_line(text: str) -> str:
    for line in text.splitlines():
        if line.startswith(("Fehler", "Nichts", "Warnung", "!")) or "nicht" in line:
            return line.strip()[:160]
    return (text.strip().splitlines() or [""])[0][:160]


def booked_months(run: Run) -> list[str]:
    return sorted(
        {f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in run.all_journal()}
    )


def look(run: Run, m: str, agent: bool) -> None:
    """Change report and stale months as the agent sees them before booking m.

    With agent=True (routine months) the runner also does what the agent would:
    it takes a Tantieme that falls due from the recorded closing.
    """
    booked = booked_months(run)
    ref = m if not booked or m > booked[-1] else la.next_month(booked[-1])
    try:
        r = la.resolve(run.month_file(m))
        if agent and any("sonstiger_bezug fehlt (sonstiger_bezug: tantieme" in c for c in r.changes):
            run.extras.setdefault(m, {})["sonstiger_bezug"] = "tantieme"
            r = la.resolve(run.month_file(m))
        run.changes[m] = r.changes
    except InputError as exc:
        run.changes[m] = [f"Fehler: {exc}"]
    run.stale[m] = la.stale_months(run.angaben, run.all_journal(), ref)


def process(
    run: Run, m: str, check: bool, explicit_correction: bool, deferred: list[str]
) -> None:
    """Look, try to book without confirmation, correct stale months, book."""
    look(run, m, agent=not check)
    run.last_month = m
    if check:
        run.refused[m] = run.book(m, confirm=False) != 0
        if not run.refused[m]:
            return
    if explicit_correction and check:
        deferred.append(m)
        return
    if not explicit_correction:
        for s in run.stale.get(m, []):
            if run.book(s, extra=("--korrektur",)) == 0:
                run.corrected.append(s)
    run.refused_confirmed[m] = run.book(m) != 0


def pap_switches(scenario: dict) -> dict[int, tuple]:
    """Flow charts a scenario switches to with neuer_pap, by year.

    Only years with more than one published version (PAP_VERSIONS) can be
    replayed; the step names the version (fassung, see PAP_VERSIONS) or
    takes the latest.
    """
    out = {}
    for step in scenario["ablauf"]:
        ((kind, value),) = step.items()
        if kind != "neuer_pap":
            continue
        year = int(value["jahr"])
        versions = PAP_VERSIONS.get(year, [])
        if len(versions) < 2:
            continue
        wanted = str(value.get("fassung") or versions[-1][0])
        index = next((i for i, (start, _) in enumerate(versions) if start == wanted), None)
        if index:
            out[year] = (versions[index - 1][1], versions[index][1])
    return out


def play(scenario: dict, persons: dict, root: Path) -> Run:
    switches = pap_switches(scenario)
    saved = {y: PAP_FOR_YEAR.get(y) for y in switches}
    for year, (before, _) in switches.items():
        PAP_FOR_YEAR[year] = (before, None)
    try:
        return play_steps(scenario, persons, root, switches)
    finally:
        for year, entry in saved.items():
            if entry is None:
                PAP_FOR_YEAR.pop(year, None)
            else:
                PAP_FOR_YEAR[year] = entry


def play_steps(scenario: dict, persons: dict, root: Path, switches: dict) -> Run:
    run = Run(root)
    person = persons.get(scenario.get("person"))
    explicit_correction = any("korrektur" in s for s in scenario["ablauf"])
    deferred: list[str] = []
    for step in scenario["ablauf"]:
        ((kind, value),) = step.items()
        if kind != "korrektur":
            for m in deferred:
                run.refused_confirmed[m] = run.book(m) != 0
            deferred.clear()
        if kind == "stand":
            if not run.states:
                state = first_state(person, value)
            else:
                state = {
                    "ab": str(value["ab"]),
                    **{k: v for k, v in value.items() if k != "ab"},
                }
            run.states.append(state)
            run.write_states()
        elif kind == "monatsdatei":
            m = str(value["monat"])
            extra = {k: v for k, v in value.items() if k != "monat"}
            run.extras[m] = {**run.extras.get(m, {}), **extra}
        elif kind == "buchen":
            for m in months_of(value):
                process(run, m, False, explicit_correction, deferred)
        elif kind == "abrechnen":
            process(run, str(value), True, explicit_correction, deferred)
        elif kind == "korrektur":
            m = str(value["monat"])
            extra = ["--korrektur"]
            if value.get("anmeldung"):
                extra += ["--anmeldung", str(value["anmeldung"])]
            if value.get("lohn_im_jahr_gezahlt"):
                extra.append("--lohn-im-jahr-gezahlt")
            if run.book(m, extra=tuple(extra)) == 0:
                run.corrected.append(m)
        elif kind == "bescheinigung_uebermittelt":
            folder = run.belege(f"{value}-12")
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"lohnsteuerbescheinigung-{value}.yaml").write_text(
                f"uebermittelt: {int(value) + 1}-02-20\n"
            )
        elif kind == "neuer_pap" and int(value["jahr"]) in switches:
            PAP_FOR_YEAR[int(value["jahr"])] = (switches[int(value["jahr"])][1], None)
        elif kind == "dls_export":
            if ensure_dls(run, int(value)) is None:
                run.errors.append(f"DLS {value}: Export fehlgeschlagen")
        else:
            run.unsupported.append(kind)
    for m in deferred:
        run.refused_confirmed[m] = run.book(m) != 0
    return run


# ---------------------------------------------------------------- checks


def check(key: str, want, run: Run, module: Module) -> tuple[str, str]:
    if key in AGENT_KEYS:
        return "Agent", ""
    if key in MISSING_KEYS:
        return "fehlt", "das Werkzeug kennt das noch nicht"
    fn = CHECKS.get(key)
    if fn is None:
        return "Agent", "kein Werkzeugbezug"
    try:
        return fn(want, run, module)
    except (InputError, lk.LedgerError, KeyError, ValueError, TypeError) as exc:
        return "FEHLER", f"nicht auswertbar: {exc}"[:160]


def result(ok: bool, detail: str) -> tuple[str, str]:
    return ("ok", "") if ok else ("FEHLER", detail)


def c_veraltet(want, run, _):
    checked = list(run.refused) or [m for m, v in run.stale.items() if v] or [run.last_month]
    month = checked[-1]
    got = run.stale.get(month, [])
    return result(got == months_of(want), f"erwartet {months_of(want)}, Werkzeug meldet {got} ({month})")


def c_aenderung(want, run, _):
    if not isinstance(want, dict):
        want = {run.last_month: want}
    missing = []
    for m, fields in want.items():
        text = " ".join(run.changes.get(str(m), []))
        for f in fields if isinstance(fields, list) else [fields]:
            if CHANGE_WORDS.get(f, f) not in text:
                missing.append(f"{m}:{f}")
    return result(not missing, f"nicht angezeigt: {', '.join(missing)}")


def c_keine_aenderung(want, run, _):
    flagged = []
    for m in months_of(want):
        if m in run.changes and any(
            c.startswith(("Neuer Stand", "Nur in diesem", "Gebuchte Monate"))
            for c in run.changes[m]
        ):
            flagged.append(m)
    return result(not flagged, f"Änderung gemeldet in {flagged}")


def c_gesperrt(want, run, _):
    if not want:
        return result(
            not run.refused.get(run.last_month), f"{run.last_month} wurde gesperrt"
        )
    m = str(want)
    if m not in run.refused:
        return "FEHLER", f"{m} wurde im Szenario nicht abgerechnet"
    return result(run.refused[m], f"{m} wird ohne Bestätigung gebucht")


def rule_state(run: Run, rule: str, month: str, module: Module):
    answers = la.rule_answers(run.resolved(month).data)
    return module.state(rule, answers)


def c_modul_passt(want, run, module):
    value, month = (
        (want.get("wert"), str(want.get("ab") or run.last_month))
        if isinstance(want, dict)
        else (want, run.last_month)
    )
    state = rule_state(run, "modul_passt", month, module)
    got = {True: "ja", False: "nein"}.get(state, "offen")
    if got != value:
        return "FEHLER", f"Regel modul_passt ergibt {got} in {month}"
    if (
        value == "nein"
        and not run.refused_confirmed.get(month, run.refused.get(month, False))
        and month in run.refused
    ):
        return "FEHLER", f"{month}: Regel ergibt nein, das Werkzeug bucht trotzdem"
    return "ok", ""


def c_verweis(want, run, _):
    """The tools must name the gap; refusing or stopping is up to the agent and the person."""
    said = " ".join(" ".join(v) for v in [*run.changes.values(), *run.texts.values()])
    silent = [str(g) for g in want if str(g) not in said]
    return result(not silent, f"Lücke nicht genannt: {silent}")


def corrections(run: Run) -> list[dict]:
    return [r for r in run.all_journal() if int(r["abr_zahl"]) > 1]


def c_differenz_in_anmeldung(want, run, _):
    target = want.get("anmeldung") if isinstance(want, dict) else want
    rows = corrections(run)
    if not rows:
        return "FEHLER", "keine Korrektur gebucht"
    p = period(target, run.rhythm(run.last_month))
    got = sorted({lk.period_label(int(r["anm_jahr"]), int(r["anm_ztr"])) for r in rows})
    return result(
        all((int(r["anm_jahr"]), int(r["anm_ztr"])) == p for r in rows),
        f"erwartet {target}, Differenz steht in {got}",
    )


def c_korrektur_monate(want, run, _):
    got = sorted({f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in corrections(run)})
    return result(
        got == months_of(want), f"erwartet {months_of(want)}, korrigiert {got}"
    )


def c_berichtigt(want, run, _):
    """A correction is an amended filing if it went into its own, already finished period."""
    rhythm = run.rhythm(run.last_month)
    current = lk.filing_period(run.last_month, rhythm)
    own = [
        r for r in corrections(run)
        if (int(r["anm_jahr"]), int(r["anm_ztr"])) == lk.filing_period(f"{r['abr_jahr']}-{int(r['abr_mon']):02d}", rhythm)
        and (int(r["anm_jahr"]), int(r["anm_ztr"])) != current
    ]
    if want in (None, "nein", False):
        return result(not own, "Korrektur als berichtigte Anmeldung des alten Zeitraums gebucht")
    return result(bool(own), "keine berichtigte Anmeldung")


def c_differenz(want, run, _):
    rows = corrections(run)
    if not rows:
        return "FEHLER", "keine Korrektur gebucht"
    still = run.stale.get(run.last_month, [])
    after = la.stale_months(
        run.angaben, run.all_journal(), la.next_month(run.last_month)
    )
    left = [m for m in still if m in after]
    return result(not left, f"nach der Korrektur weiter veraltet: {left}")


def c_lohnsteuer(want, run, _):
    if want not in ("neu_groesser_alt", "neu_kleiner_alt", "unveraendert"):
        return "Agent", "Beziehung nicht maschinell lesbar"
    rows = corrections(run)
    if rows:
        diff = sum((Decimal(r["betrag"]) for r in rows if r["la_nr"] == "9000"), Decimal("0"))
    else:
        m = run.last_month
        if not lk.booked(run.all_journal(), la.previous_month(m)):
            return "Agent", "kein Vormonat zum Vergleich"
        before = lk.booked(run.all_journal(), la.previous_month(m)).get("9000", Decimal("0"))
        diff = lk.booked(run.all_journal(), m).get("9000", Decimal("0")) - before
    got = "neu_groesser_alt" if diff > 0 else "neu_kleiner_alt" if diff < 0 else "unveraendert"
    return result(got == want, f"Werkzeug: {got}")


def c_regel(want, run, module):
    wrong = [r for r in want if rule_state(run, r, run.last_month, module) is not True]
    return result(not wrong, f"greift nicht: {wrong}")


def c_anmeldezeitraum(want, run, module):
    names = {
        "monat": "anmeldung_monatlich",
        "quartal": "anmeldung_vierteljaehrlich",
        "jahr": "anmeldung_jaehrlich",
    }
    wrong = []
    for year, rhythm in want.items():
        month = (
            f"{year}-01"
            if any(s["ab"] <= f"{year}-01" for s in run.states)
            else run.states[0]["ab"]
        )
        if rule_state(run, names[rhythm], month, module) is not True:
            wrong.append(f"{year}:{rhythm}")
    return result(not wrong, f"Regel greift nicht für {wrong}")


def per_month(want, run) -> dict[str, object]:
    return (
        {str(k): v for k, v in want.items()}
        if isinstance(want, dict)
        else {run.last_month: want}
    )


def c_soli(want, run, _):
    wrong = []
    for m, v in per_month(want, run).items():
        got = (
            "ja"
            if compute_month(run.resolved(m).data, m).total_solidarity > 0
            else "nein"
        )
        if got != v:
            wrong.append(f"{m}: {got}")
    return result(not wrong, f"Soli abweichend: {wrong}")


def c_kirchensatz(want, run, _):
    wrong = []
    for m, v in per_month(want, run).items():
        land = str(run.resolved(m).data.get("bundesland", "")).lower()
        got = 8 if land in EIGHT_PERCENT else 9
        if got != int(v):
            wrong.append(f"{m}: {got}")
    return result(not wrong, f"Satz abweichend: {wrong}")


def c_vorlaeufig(want, run, _):
    months = months_of(want)
    wrong = [
        m for m in months if not (PAP_FOR_YEAR.get(int(m[:4])) or (None, False))[1]
    ]
    return result(not wrong, f"nicht als vorläufig gerechnet: {wrong}")


def bonus_months(run: Run) -> set[str]:
    return {
        f"{r['abr_jahr']}-{int(r['abr_mon']):02d}"
        for r in run.all_journal()
        if r["la_nr"] in la.BONUS and Decimal(r["betrag"]) != 0
    }


def c_bonus_in(want, run, _):
    if not re.fullmatch(r"\d{4}-\d{2}", str(want)):
        return "Agent", "kein fester Monat"
    got = sorted(bonus_months(run))
    return result(
        str(want) in got, f"sonstiger Bezug gebucht in {got or 'keinem Monat'}"
    )


def c_nicht_abgerechnet(want, run, _):
    def flagged(m: str) -> bool:
        text = " ".join(run.changes.get(m, []))
        return "nicht abgerechnet" in text or "sonstiger_bezug fehlt" in text

    months = months_of(want)
    if not months:
        hits = [m for m in run.changes if flagged(m)]
        return result(not hits, f"gemeldet in {hits}")
    missing = [m for m in months if not flagged(m)]
    return result(not missing, f"nicht gemeldet in {missing}")


def ensure_dls(run: Run, year: int) -> Path | None:
    if year not in run.dls:
        out = run.root / "dls"
        with contextlib.redirect_stdout(io.StringIO()):
            rc = lohn_dls.main(
                [str(run.akte), str(year), str(out)]
            )
        if rc == 0:
            run.dls[year] = out / str(year)
    return run.dls.get(year)


def dls_master_keys(folder: Path) -> list[str]:
    path = folder / "arbeitnehmerstammdaten.csv"
    return (
        [
            ";".join(x.split(";")[:4])
            for x in path.read_text(encoding="cp1252").splitlines()
        ]
        if path.exists()
        else []
    )


def c_dls_je_monat(want, run, _):
    folder = ensure_dls(run, int(want))
    if not folder:
        return "FEHLER", "DLS-Export fehlgeschlagen"
    keys = {
        k.split(";")[1] for k in dls_master_keys(folder) if k.startswith(f"{want};")
    }
    months = {str(int(r["abr_mon"])) for r in run.journal(str(want))}
    return result(
        months <= keys, f"ohne Stammdatensatz: {sorted(months - keys, key=int)}"
    )


def c_dls_neu(want, run, _):
    if not isinstance(want, dict) or not want.get("fuer") or not want.get("anmeldezeitraum"):
        return "Agent", "Angabe unvollständig"
    fors = months_of(want["fuer"])
    p = str(want["anmeldezeitraum"])
    years = want.get("jahresbestand") or [int(p[:4])]
    missing = []
    for y in years:
        folder = ensure_dls(run, int(y))
        keys = set(dls_master_keys(folder)) if folder else set()
        for m in fors:
            key = f"{m[:4]};{int(m[5:])};{p[:4]};{int(p[5:7]) if len(p) >= 7 else p}"
            if key not in keys:
                missing.append(f"{y}:{m}->{p}")
    return result(not missing, f"fehlt im DLS: {missing}")


def c_dls_saetze(want, run, _):
    """Rows of a DLS file as in an official example: {datei, jahr, saetze, genau}.

    Each wanted row gives the leading fields separated by ';', '*' matches any
    value. With genau: true the file holds no other rows of that year.
    """
    wrong = []
    for item in want if isinstance(want, list) else [want]:
        folder = ensure_dls(run, int(item["jahr"]))
        path = folder / f"{item['datei']}.csv" if folder else None
        if not path or not path.exists():
            return "FEHLER", f"DLS-Datei {item['datei']} fehlt"
        rows = [x.split(";") for x in path.read_text(encoding="cp1252").splitlines()
                if x.split(";")[0].isdigit()]
        wanted = [str(w).split(";") for w in item["saetze"]]

        def hit(row, w):
            return len(row) >= len(w) and all(a == "*" or a == b for a, b in zip(w, row))

        for w in wanted:
            if not any(hit(r, w) for r in rows):
                wrong.append(f"fehlt {';'.join(w)}")
        if item.get("genau"):
            n = max(len(w) for w in wanted)
            for r in rows:
                if not any(hit(r, w) for w in wanted):
                    wrong.append(f"zusätzlich {';'.join(r[:n])}")
    return result(not wrong, f"DLS weicht ab: {wrong}")


def c_zaehler(want, run, _):
    counts = {int(r["abr_zahl"]) for r in corrections(run)}
    return result(
        int(want) in counts, f"Abrechnungszähler {sorted(counts) or 'keiner'}"
    )


def c_kein_ueberschreiben(want, run, _):
    m = max(
        (f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in run.all_journal()),
        default="",
    )
    if not m:
        return "FEHLER", "nichts gebucht"
    before = len(run.journal(m[:4]))
    run.book(m)
    return result(
        len(run.journal(m[:4])) == before, f"{m} wurde ohne --korrektur neu gebucht"
    )


def month_rows(run: Run, month: str) -> list[dict]:
    y, m = month.split("-")
    return [r for r in run.all_journal() if r["abr_jahr"] == y and int(r["abr_mon"]) == int(m)]


def exact_per_month(want, run, la_nr: str):
    """Exact amount of one wage type per month (real cases, 0013): a number is the final value
    after all corrections, {alt, neu} also checks the first booking.

    The detail names months and relative deviations only, never amounts.
    """
    wrong = []
    for m, v in per_month(want, run).items():
        booked = month_rows(run, m)
        if not booked:
            wrong.append(f"{m} nicht gebucht")
            continue
        rows = [r for r in booked if r["la_nr"] == la_nr]  # a zero amount has no row
        final = sum((Decimal(r["betrag"]) for r in rows), Decimal("0"))
        first = sum((Decimal(r["betrag"]) for r in rows if int(r["abr_zahl"]) == 1), Decimal("0"))
        pairs = [("neu", final, v.get("neu"))] if isinstance(v, dict) else [("neu", final, v)]
        if isinstance(v, dict) and "alt" in v:
            pairs.append(("alt", first, v["alt"]))
        for label, got, exp in pairs:
            exp = Decimal(str(exp))
            if abs(got - exp) > Decimal("0.01"):
                rel = abs(got - exp) / exp if exp else Decimal("1")
                wrong.append(f"{m} {label} weicht um {rel:.1%} ab")
    return result(not wrong, "; ".join(wrong))


def c_lohnsteuer_je_monat(want, run, _):
    return exact_per_month(want, run, "9000")


def c_soli_je_monat(want, run, _):
    return exact_per_month(want, run, "9010")



def year_end_rows(run: Run) -> list[dict]:
    return [r for r in run.all_journal() if r.get("bemerkung", "").startswith("Jahreskorrektur")]


def said(run: Run) -> str:
    return " ".join(" ".join(v) for v in run.texts.values()) + " ".join(run.errors)


def c_nachforderung_jahr(want, run, _):
    rows = year_end_rows(run)
    monthly_late = [
        r for r in corrections(run)
        if int(r["anm_jahr"]) > int(r["abr_jahr"]) and not r.get("bemerkung", "").startswith("Jahreskorrektur")
    ]
    if monthly_late:
        return "FEHLER", "Vorjahr monatsweise korrigiert"
    taxes = [r for r in rows if r["la_nr"] in lk.TAXES and Decimal(r["betrag"]) > 0]
    return result(bool(taxes) == bool(want), "keine Nachforderung nach dem Jahresarbeitslohn gebucht")


def c_erstattung_jahresausgleich(want, run, _):
    refunded = [
        r for r in corrections(run)
        if int(r["anm_jahr"]) > int(r["abr_jahr"]) and r["la_nr"] in lk.TAXES and Decimal(r["betrag"]) < 0
    ]
    return result(not refunded and "§ 42b" in said(run), "Erstattung über eine Anmeldung des neuen Jahres")


def c_anzeige(want, run, _):
    told = "§ 41c Abs. 4" in said(run)
    if want is None:
        return result(not told, "Anzeige verlangt, obwohl nichts nachzufordern ist")
    if want.get("grund") != "bescheinigung_uebermittelt":
        return "fehlt", f"Anzeige wegen {want.get('grund')} kennt das Werkzeug nicht"
    return result(told, "keine Anzeige nach § 41c Abs. 4 verlangt")


def c_getrennt(want, run, _):
    p = period(str(want["zeitraum"]), run.rhythm(run.last_month))
    years = sorted({int(r["abr_jahr"]) for r in run.all_journal()
                    if (int(r["anm_jahr"]), int(r["anm_ztr"])) == p})
    return result(years == sorted(int(y) for y in want["jahre"]), f"Anmeldung {want['zeitraum']} enthält {years}")


def c_anmeldung_enthaelt(want, run, _):
    """Wage months filed in each named Anmeldung: {2027-04: [2027-03, 2027-04]}."""
    wrong = []
    for zeitraum, months in want.items():
        p = period(str(zeitraum), run.rhythm(run.last_month))
        got = sorted({f"{r['abr_jahr']}-{int(r['abr_mon']):02d}" for r in run.all_journal()
                      if (int(r["anm_jahr"]), int(r["anm_ztr"])) == p})
        if got != sorted(months_of(months) if months else []):
            wrong.append(f"{zeitraum}: {got}")
    return result(not wrong, f"Anmeldungen enthalten {wrong}")


CHECKS = {
    "anmeldung_enthaelt": c_anmeldung_enthaelt,
    "nachforderung_nach_jahresarbeitslohn": c_nachforderung_jahr,
    "nachforderung_nach_jahreslohnsteuer": c_nachforderung_jahr,
    "erstattung_nur_jahresausgleich": c_erstattung_jahresausgleich,
    "anzeige_finanzamt": c_anzeige,
    "anmeldung_getrennt_nach_jahr": c_getrennt,
    "lohnsteuer_je_monat": c_lohnsteuer_je_monat,
    "soli_je_monat": c_soli_je_monat,
    "veraltet": c_veraltet,
    "aenderung_erkannt": c_aenderung,
    "keine_aenderung": c_keine_aenderung,
    "gesperrt": c_gesperrt,
    "modul_passt": c_modul_passt,
    "verweis": c_verweis,
    "differenz_in_anmeldung": c_differenz_in_anmeldung,
    "korrektur_monate": c_korrektur_monate,
    "berichtigte_anmeldung": c_berichtigt,
    "differenz": c_differenz,
    "lohnsteuer": c_lohnsteuer,
    "regel_greift": c_regel,
    "anmeldezeitraum": c_anmeldezeitraum,
    "soli_faellt_an": c_soli,
    "kirchensteuer_satz": c_kirchensatz,
    "vorlaeufig": c_vorlaeufig,
    "zufluss_monat": c_bonus_in,
    "sonstiger_bezug_in": c_bonus_in,
    "nicht_abgerechnet_erkannt": c_nicht_abgerechnet,
    "dls_stammsatz_je_monat": c_dls_je_monat,
    "dls_neuer_stammsatz": c_dls_neu,
    "dls_abrechnungszaehler": c_zaehler,
    "dls_saetze": c_dls_saetze,
    "kein_ueberschreiben": c_kein_ueberschreiben,
}


BLOCKERS = {
    "kein Programmablaufplan hinterlegt": "kein Programmablaufplan für das Jahr hinterlegt",
    "korrektur-nach-jahresende": "Korrektur nach Jahresende nicht umgesetzt (Lücke korrektur-nach-jahresende)",
}


def blockers(run: Run) -> list[str]:
    said = " ".join(run.errors) + " ".join(" ".join(v) for v in run.texts.values())
    out = [why for marker, why in BLOCKERS.items() if marker in said and marker in " ".join(run.errors)]
    if run.unsupported:
        out.append(f"Schritte nicht nachgebildet: {', '.join(sorted(set(run.unsupported)))}")
    return out


def run_scenario(scenario: dict, persons: dict, module: Module) -> list[tuple[str, str, str]]:
    with tempfile.TemporaryDirectory() as tmp:
        try:
            run = play(scenario, persons, Path(tmp))
        except (InputError, lk.LedgerError, KeyError, ValueError, TypeError) as exc:
            return [("*", "FEHLER", f"Ablauf nicht nachspielbar: {exc}"[:160])]
        blocked = blockers(run)
        out = []
        for key, want in scenario["erwartet"].items():
            status, detail = check(key, want, run, module)
            if status == "FEHLER" and blocked:
                status, detail = "fehlt", f"{'; '.join(blocked)} ({detail})"
            elif status == "FEHLER" and scenario.get("offen"):
                status = "offen"  # the expectation itself still waits for the Patin
            out.append((key, status, detail))
        return out



def main(argv: list[str]) -> int:
    verbose = "-v" in argv
    ids = [argv[i + 1] for i, a in enumerate(argv) if a == "--id" and i + 1 < len(argv)]
    pos = [
        a
        for i, a in enumerate(argv)
        if not a.startswith("-") and (i == 0 or argv[i - 1] != "--id")
    ]
    if len(pos) != 1:
        print(__doc__)
        return 2
    target = Path(pos[0])
    source = target / "szenarien.md" if (target / "szenarien.md").exists() else target
    scenarios = [
        s for s in load_blocks(source, "szenario") if not ids or s["id"] in ids
    ]
    persons = {p["id"]: p for p in load_blocks(PERSONS, "person")}
    module = Module(DEFAULT_MODULE)
    totals = {"ok": 0, "FEHLER": 0, "offen": 0, "Agent": 0, "fehlt": 0}
    per_scenario = {"bestanden": 0, "fehlgeschlagen": 0}
    failures = []
    for s in scenarios:
        results = run_scenario(s, persons, module)
        for key, status, detail in results:
            totals[status] += 1
            if status in ("FEHLER", "offen") or (verbose and status != "ok"):
                failures.append(
                    f"  {s['id']}{' (offen)' if s.get('offen') else ''}: {key}: {status} {detail}".rstrip()
                )
        failed = any(st == "FEHLER" for _, st, _ in results)
        per_scenario["fehlgeschlagen" if failed else "bestanden"] += 1
    print(
        f"Szenarien: {len(scenarios)}, bestanden {per_scenario['bestanden']}, fehlgeschlagen {per_scenario['fehlgeschlagen']}"
    )
    print(
        f"Erwartungen: ok {totals['ok']}, FEHLER {totals['FEHLER']}, abweichend in offenen Szenarien {totals['offen']}, "
        f"Agent {totals['Agent']}, fehlt im Werkzeug {totals['fehlt']}"
    )
    if failures:
        print("\n".join(failures))
    return 1 if totals["FEHLER"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
