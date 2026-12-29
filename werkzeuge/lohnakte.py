"""Layout of the payroll case file per employer (Entscheidung 0014).

A Lohnakte holds the employer's states in angaben/arbeitgeber.yaml and one
sub-file per person under personen/<personalnummer>/ with angaben/ and
belege/ as the single-person file had them. The tools for one person keep
their path logic; this module tells them where the employer level is.

    <akte>/akte.yaml
    <akte>/angaben/arbeitgeber.yaml
    <akte>/belege/JJJJ/                       fill-in aids for all persons
    <akte>/personen/<nr>/angaben/stammdaten.yaml, JJJJ-MM.yaml
    <akte>/personen/<nr>/belege/JJJJ/         journal, wage account, slips

A field lives on exactly one level. The employer level takes the fields
below, everything else belongs to the person. fall.weitere_beschaeftigte is
not asked any more but derived from the number of persons.
"""

from __future__ import annotations

from pathlib import Path

PERSONS = "personen"
EMPLOYER_FILE = "arbeitgeber.yaml"
STATE_META = {"ab", "beleg", "_quelle"}
# top-level keys of a state that belong to the employer
EMPLOYER_TOP = {"arbeitgeber", "anmeldezeitraum"}
# keys under fall that belong to the employer
EMPLOYER_FALL = {
    "rechtsform",
    "lohnsteuer_vorjahr",
    "elster_zertifikat",
    "elstam_angemeldet",
}
# keys under fall derived from the case file, never entered
DERIVED_FALL = {"weitere_beschaeftigte"}


def person_root(angaben: Path) -> Path | None:
    """personen/<nr> if angaben is the angaben folder of a person in a Lohnakte."""
    angaben = Path(angaben)
    if angaben.name == "angaben" and angaben.parent.parent.name == PERSONS:
        return angaben.parent
    return None


def lohnakte_of(angaben: Path) -> Path | None:
    root = person_root(angaben)
    return root.parent.parent if root else None


def lohnakte_of_belege(belege: Path) -> Path | None:
    """The Lohnakte of a person's year folder personen/<nr>/belege/JJJJ."""
    belege = Path(belege)
    if belege.parent.name == "belege" and belege.parent.parent.parent.name == PERSONS:
        return belege.parent.parent.parent.parent
    return None


def personalnummer_of_belege(belege: Path) -> str:
    return Path(belege).parent.parent.name


def employer_file(angaben: Path) -> Path | None:
    akte = lohnakte_of(angaben)
    return akte / "angaben" / EMPLOYER_FILE if akte else None


def person_dirs(akte: Path) -> list[Path]:
    base = Path(akte) / PERSONS
    if not base.is_dir():
        return []
    return sorted(
        (p for p in base.iterdir() if p.is_dir() and p.name.isdigit()),
        key=lambda p: int(p.name),
    )


def is_lohnakte(path: Path) -> bool:
    path = Path(path)
    return (path / "angaben" / EMPLOYER_FILE).exists() or (path / PERSONS).is_dir()


def is_old_akte(path: Path) -> bool:
    """A single-person payroll file from before Entscheidung 0014."""
    path = Path(path)
    return (
        (path / "akte.yaml").exists()
        and (path / "angaben" / "stammdaten.yaml").exists()
        and not is_lohnakte(path)
    )


OLD_AKTE_HINT = (
    "Diese Akte hat den alten Aufbau für eine Person (vor Entscheidung 0014). "
    "Bitte zuerst umziehen: uv run werkzeuge/akte.py umziehen <akte>"
)


def employer_keys(state: dict) -> list[str]:
    keys = [k for k in state if k in EMPLOYER_TOP]
    fall = state.get("fall")
    fall = fall if isinstance(fall, dict) else {}
    keys += [f"fall.{k}" for k in fall if k in EMPLOYER_FALL]
    return keys


def derived_keys(state: dict) -> list[str]:
    fall = state.get("fall")
    fall = fall if isinstance(fall, dict) else {}
    return [f"fall.{k}" for k in fall if k in DERIVED_FALL]


def person_keys(state: dict) -> list[str]:
    """Keys of a state that do not belong to the employer level."""
    keys = [
        k
        for k in state
        if k not in STATE_META and k not in EMPLOYER_TOP and k != "fall"
    ]
    fall = state.get("fall")
    fall = fall if isinstance(fall, dict) else {}
    keys += [
        f"fall.{k}" for k in fall if k not in EMPLOYER_FALL and k not in DERIVED_FALL
    ]
    return keys


def split_state(state: dict) -> tuple[dict, dict]:
    """Employer part and person part of a single-person state.

    Both keep ab and beleg. A part without fields is returned as {} so the
    caller can drop it. Derived keys are left out.
    """
    meta = {k: state[k] for k in ("ab", "beleg") if k in state}
    emp: dict = {}
    per: dict = {}
    for k, v in state.items():
        if k in STATE_META:
            continue
        if k == "fall" and isinstance(v, dict):
            ef = {fk: fv for fk, fv in v.items() if fk in EMPLOYER_FALL}
            pf = {
                fk: fv
                for fk, fv in v.items()
                if fk not in EMPLOYER_FALL and fk not in DERIVED_FALL
            }
            if ef:
                emp["fall"] = ef
            if pf:
                per["fall"] = pf
        elif k in EMPLOYER_TOP:
            emp[k] = v
        else:
            per[k] = v
    return ({**meta, **emp} if emp else {}), ({**meta, **per} if per else {})
