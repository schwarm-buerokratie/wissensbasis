"""Reading view: every rule, reasoning and quote shows up, quotes are found."""

from __future__ import annotations

from pathlib import Path

import lesefassung
from lesefassung import context, locate, render

MODULE_DIR = Path(__file__).resolve().parents[2] / "module" / "lohnsteuer-anmeldung"


def test_module_renders_all_rules_and_reasonings():
    page, renderer = render(MODULE_DIR)
    for rid in renderer.module.rules:
        assert f'id="regel-{rid}"' in page
    for bid in renderer.reasonings:
        assert f'id="begruendung-{bid}"' in page
    assert renderer.missing_quotes == 0
    assert "<mark>" in page


def test_locate_ignores_layout_and_sentence_numbers():
    text = "(2) [1] Lohnsteuer-Anmeldungszeitraum ist grund-\n   sätzlich der Kalendermonat. [2] Weiter."
    spot = locate(text, "ist grundsätzlich der Kalendermonat.")
    assert spot is not None
    assert "<mark>ist grund-" in context(text, *spot)


def test_missing_quote_is_flagged(tmp_path):
    module = tmp_path / "m"
    (module / "quellen").mkdir(parents=True)
    (module / "modul.yaml").write_text("id: m\ntitel: T\nart: meldung\nreifegrad: 0\nstand: 2026-12-26\n")
    (module / "quellen" / "g.txt").write_text("Der echte Wortlaut.")
    (module / "quellen.md").write_text(
        "```yaml schwarm:quelle\nid: g\ntitel: § 1 G\nurl: https://example.org\nfassung: x\nart: gesetz\n"
        "schnappschuss: {pfad: quellen/g.txt, sha256: x}\n```\n"
    )
    (module / "regeln.md").write_text(
        "```yaml schwarm:regel\nid: r\nwenn: a == ja\nstatus: belegt\n"
        "belege:\n  - {quelle: g, fundstelle: Satz 1, zitat: 'Ein erfundener <b>Satz</b>'}\n```\n"
    )
    page, renderer = render(module)
    assert renderer.missing_quotes == 1
    assert "&lt;b&gt;" in page and "<b>Satz" not in page
    assert lesefassung.main([str(module), "--ausgabe", str(tmp_path / "out.html")]) == 2
