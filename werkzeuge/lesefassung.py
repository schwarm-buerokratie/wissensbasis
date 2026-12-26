# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Reading view of a module for people (entscheidungen/0006).

The module stays Markdown with YAML blocks: that is what pruefen.py checks,
what agents read and what a pull request shows as a diff. This tool renders
the rules, reasonings and sources into one self-contained HTML file a person
can read: every rule in words with its status, each reasoning as a numbered
chain with the quoted wording, open points highlighted, and the technical
details (ids, hashes, retrieval dates) folded away.

The file is generated, never edited. Change the Markdown and run it again.

    uv run werkzeuge/lesefassung.py module/<id> [--ausgabe <datei.html>]

Default output: module/<id>/lesefassung.html (ignored by git).
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

from lohnkonto import program_version
from pruefen import BLOCK, CONDITION, Module

MATURITY = {0: "Idee", 1: "Entwurf", 2: "erprobt", 3: "bewährt"}
STATUS_TEXT = {
    "belegt": "steht so in der Quelle",
    "ausgelegt": "aus Quellen abgeleitet, nicht amtlich bestätigt",
    "vermutet": "plausibel, aber nicht belegt",
}
OPERATORS = {
    ">=": "mindestens",
    ">": "mehr als",
    "<=": "höchstens",
    "<": "weniger als",
    "!=": "nicht",
    "==": "",
    "in": "eine von",
}
CONTEXT_CHARS = 450


def esc(text) -> str:
    """Escape text and render `code` spans."""
    out = html.escape(str(text))
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", out)


# --- reading the Markdown -------------------------------------------------


def headings(module_dir: Path, filename: str) -> dict[str, str]:
    """Block id -> nearest '## ' heading above it in the file."""
    file = module_dir / filename
    if not file.exists():
        return {}
    text = file.read_text()
    result = {}
    for match in BLOCK.finditer(text):
        before = text[: match.start()]
        found = re.findall(r"^## (.+)$", before, re.M)
        ident = re.search(r"^id:\s*(\S+)", match.group(2), re.M)
        if ident:
            result[ident.group(1)] = found[-1].strip() if found else ""
    return result


def source_name(src: dict, sid: str) -> str:
    title = src.get("titel", sid)
    return title.split(" (")[0].split(", ")[0]


# --- locating a quote in the stored wording --------------------------------


def _kept_chars(text: str, join_hyphens: bool) -> tuple[str, list[int]]:
    """The text as pruefen._squash sees it, with the original index of each char."""
    kept, index = [], []
    i = 0
    skip = re.compile(r"\[\d+\]" + (r"|-\n\s*" if join_hyphens else ""))
    while i < len(text):
        m = skip.match(text, i)
        if m:
            i = m.end()
            continue
        ch = text[i]
        if not ch.isspace() and ch != "\u00ad":
            kept.append(ch)
            index.append(i)
        i += 1
    return "".join(kept), index


def locate(text: str, quote: str) -> tuple[int, int] | None:
    """Start and end of the quote in the original text, ignoring layout."""
    needle = re.sub(r"\s+", "", quote.replace("\u00ad", ""))
    needle = re.sub(r"\[\d+\]", "", needle)
    for join in (False, True):
        kept, index = _kept_chars(text, join)
        pos = kept.find(needle)
        if pos >= 0:
            return index[pos], index[pos + len(needle) - 1] + 1
    return None


def context(text: str, start: int, end: int) -> str:
    """HTML of the passage around the quote, quote marked."""
    lo = text.rfind("\n\n", 0, start)
    lo = 0 if lo < 0 else lo + 2
    hi = text.find("\n\n", end)
    hi = len(text) if hi < 0 else hi
    # statutes keep one paragraph per line: stay inside that line
    line_lo = text.rfind("\n", 0, start) + 1
    line_hi = text.find("\n", end)
    line_hi = len(text) if line_hi < 0 else line_hi
    if line_hi - line_lo > 200:
        lo, hi = line_lo, line_hi
    prefix = suffix = ""
    if start - lo > CONTEXT_CHARS:
        lo = text.find(" ", start - CONTEXT_CHARS) + 1
        prefix = "… "
    if hi - end > CONTEXT_CHARS:
        hi = text.rfind(" ", end, end + CONTEXT_CHARS)
        suffix = " …"
    return (
        prefix
        + html.escape(text[lo:start])
        + "<mark>"
        + html.escape(text[start:end])
        + "</mark>"
        + html.escape(text[end:hi])
        + suffix
    )


# --- rendering ------------------------------------------------------------


class Renderer:
    def __init__(self, module_dir: Path):
        self.dir = module_dir
        self.module = Module(module_dir)
        self.sources = self.module.blocks["quelle"]
        self.reasonings = self.module.blocks["begruendung"]
        self.rule_heading = headings(module_dir, "regeln.md")
        self.reason_heading = headings(module_dir, "begruendungen.md")
        self.used_sources: list[str] = []
        self.missing_quotes = 0

    # building blocks

    def status_badge(self, status: str | None) -> str:
        status = status or "ohne Status"
        css = status if status in STATUS_TEXT else "ohne"
        return f'<span class="badge {css}" title="{esc(STATUS_TEXT.get(status, "kein Status angegeben"))}">{esc(status)}</span>'

    def review_note(self, block: dict) -> str:
        entries = block.get("geprueft") or []
        if not entries:
            return '<p class="review none">Noch von keinem Menschen gegen die Quellen geprüft.</p>'
        items = ", ".join(
            f"{esc(e.get('von', '?'))} am {esc(e.get('am', '?'))}"
            for e in entries
            if isinstance(e, dict)
        )
        return f'<p class="review done">Geprüft von {items}.</p>'

    def condition(self, cond: str) -> str:
        m = CONDITION.match(cond.strip())
        if not m:
            return f"<code>{esc(cond)}</code>"
        name, op, value = m.group(1), m.group(2), m.group(3).strip()
        if name in self.module.rules:
            label = (
                f'Regel <a href="#regel-{esc(name)}">{esc(self.rule_title(name))}</a>'
            )
            if op == "==" and value == "ja":
                return f"{label} trifft zu"
            if op == "==" and value == "nein":
                return f"{label} trifft nicht zu"
            return f"{label} {esc(op)} {esc(value)}"
        field = self.module.fields.get(name, {})
        label = esc(field.get("frage", name))
        unit = f" {esc(field['einheit'])}" if field.get("einheit") else ""
        if op == "in":
            value = ", ".join(v.strip() for v in value.strip("[]").split(","))
        words = OPERATORS.get(op, op)
        answer = f"{words} {esc(value)}{unit}".strip()
        return f'{label} <span class="answer">{answer}</span>'

    def conditions(self, when) -> str:
        if isinstance(when, str):
            return f"<p>{self.condition(when)}</p>"
        if isinstance(when, dict):
            for key, intro in (
                ("alle", "Alle Bedingungen:"),
                ("eine", "Mindestens eine Bedingung:"),
            ):
                if key in when:
                    items = "".join(
                        f"<li>{self.conditions(c) if isinstance(c, dict) else self.condition(c)}</li>"
                        for c in when[key]
                    )
                    if len(when[key]) == 1:
                        return f"<p>{self.condition(when[key][0])}</p>"
                    return f'<p class="intro">{intro}</p><ul class="conds">{items}</ul>'
        return f"<code>{esc(when)}</code>"

    def rule_title(self, rid: str) -> str:
        """A rule's own title, else its heading if it stands alone under it, else its id."""
        rule = self.module.rules.get(rid, {})
        if rule.get("titel"):
            return rule["titel"]
        heading = self.rule_heading.get(rid, "")
        if heading and list(self.rule_heading.values()).count(heading) == 1:
            return heading
        words = rid.replace("_", " ")
        return words[:1].upper() + words[1:]

    def quote(self, beleg: dict) -> str:
        sid = beleg.get("quelle", "?")
        self.used_sources.append(sid)
        src = self.sources.get(sid, {})
        cite = f'<a href="#quelle-{esc(sid)}">{esc(source_name(src, sid))}</a>, {esc(beleg.get("fundstelle", ""))}'
        quote = beleg.get("zitat")
        if not quote:
            reason = (
                "Wortlaut nicht abgelegt, nur der Hash des Abrufs"
                if src.get("abruf_sha256")
                else "ohne Zitat"
            )
            link = (
                f' <a href="{esc(src["url"])}">Seite öffnen</a>'
                if src.get("url")
                else ""
            )
            return f'<div class="cite noquote"><p class="source">{cite}</p><p class="hint">{reason}.{link}</p></div>'
        found = ""
        snap = src.get("schnappschuss") or {}
        file = self.dir / snap["pfad"] if snap.get("pfad") else None
        if file and file.is_file():
            text = file.read_text()
            spot = locate(text, quote)
            if spot:
                found = (
                    f'<details class="ctx"><summary>Im Wortlaut lesen</summary>'
                    f'<p class="passage">{context(text, *spot)}</p>'
                    f'<p class="hint">Aus dem abgelegten Wortlaut <a href="{esc(snap["pfad"])}">{esc(snap["pfad"])}</a>, abgerufen {esc(src.get("abgerufen", "?"))}.</p>'
                    f"</details>"
                )
            else:
                self.missing_quotes += 1
                found = '<p class="warn">Dieses Zitat steht nicht im abgelegten Wortlaut. <code>pruefen.py</code> meldet das als Fehler.</p>'
        else:
            found = '<p class="hint">Kein Wortlaut abgelegt, das Zitat ist nicht maschinell geprüft.</p>'
        return f'<div class="cite"><blockquote>„{esc(quote)}“</blockquote><p class="source">{cite}</p>{found}</div>'

    # sections

    def rule(self, rid: str, rule: dict) -> str:
        status = rule.get("status")
        parts = [
            f'<article class="rule" id="regel-{esc(rid)}">',
            f"<header><h3>{esc(self.rule_title(rid))}</h3>{self.status_badge(status)}</header>",
            f'<div class="when"><h4>Wenn</h4>{self.conditions(rule.get("wenn"))}</div>',
        ]
        if rule.get("wenn_ja"):
            parts.append(
                f'<div class="then"><h4>Dann</h4><p>{esc(rule["wenn_ja"])}</p></div>'
            )
        if rule.get("wenn_nein"):
            parts.append(
                f'<div class="else"><h4>Sonst</h4><p>{esc(rule["wenn_nein"])}</p></div>'
            )
        why = []
        if rule.get("belege"):
            why.append("".join(self.quote(b) for b in rule["belege"]))
        if rule.get("begruendung"):
            bid = rule["begruendung"]
            title = self.reason_heading.get(bid) or bid
            these = self.reasonings.get(bid, {}).get("these", "")
            why.append(
                f'<p>Das steht so nicht wörtlich in einer Quelle. Die Ableitung: <a href="#begruendung-{esc(bid)}">{esc(title)}</a>.</p>'
                + (f'<p class="these">{esc(these)}</p>' if these else "")
            )
        if not why and rule.get("quellen"):
            names = ", ".join(
                f'<a href="#quelle-{esc(s)}">{esc(source_name(self.sources.get(s, {}), s))}</a>'
                for s in rule["quellen"]
            )
            why.append(f"<p>Quellen: {names}. Fundstelle und Zitat fehlen noch.</p>")
        self.used_sources += list(rule.get("quellen") or [])
        if why:
            parts.append(f'<div class="why"><h4>Warum</h4>{"".join(why)}</div>')
        parts.append(self.review_note(rule))
        parts.append(
            f'<details class="tech"><summary>Technische Angaben</summary><p>Regel-ID <code>{esc(rid)}</code> in <code>regeln.md</code>.'
            + (
                f' Begründung <code>{esc(rule["begruendung"])}</code>.'
                if rule.get("begruendung")
                else ""
            )
            + "</p></details>"
        )
        parts.append("</article>")
        return "\n".join(parts)

    def reasoning(self, bid: str, block: dict) -> str:
        used_by = [
            rid for rid, r in self.module.rules.items() if r.get("begruendung") == bid
        ]
        cited_by = [
            other
            for other, b in self.reasonings.items()
            if any(
                isinstance(s, dict) and s.get("verweis") == bid
                for s in b.get("schritte") or []
            )
        ]
        steps = []
        for step in block.get("schritte") or []:
            if not isinstance(step, dict):
                continue
            body = f"<p>{esc(step.get('aussage', ''))}</p>"
            css = "step"
            if isinstance(step.get("beleg"), dict):
                body += self.quote(step["beleg"])
            elif step.get("verweis"):
                ref = step["verweis"]
                body += f'<p class="ref">Begründet in <a href="#begruendung-{esc(ref)}">{esc(self.reason_heading.get(ref) or ref)}</a>.</p>'
            elif step.get("schluss"):
                css = "step conclusion"
                body = f'<p><span class="label">Daraus folgt:</span> {esc(step.get("aussage", ""))}</p>'
            steps.append(f'<li class="{css}">{body}</li>')
        links = []
        if used_by:
            links.append(
                "Trägt die Regel "
                + ", ".join(
                    f'<a href="#regel-{esc(r)}">{esc(self.rule_title(r))}</a>'
                    for r in used_by
                )
                + "."
            )
        if cited_by:
            links.append(
                "Darauf stützt sich auch "
                + ", ".join(
                    f'<a href="#begruendung-{esc(c)}">{esc(self.reason_heading.get(c) or c)}</a>'
                    for c in cited_by
                )
                + "."
            )
        parts = [
            f'<article class="reasoning" id="begruendung-{esc(bid)}">',
            f"<h3>{esc(self.reason_heading.get(bid) or bid)}</h3>",
            f'<p class="these">{esc(block.get("these", ""))}</p>',
            f'<p class="links">{" ".join(links)}</p>' if links else "",
            f'<ol class="steps">{"".join(steps)}</ol>',
        ]
        if block.get("offen"):
            parts.append(
                f'<aside class="open"><h4>Offen</h4><p>{esc(block["offen"])}</p></aside>'
            )
        parts.append(self.review_note(block))
        parts.append(
            f'<details class="tech"><summary>Technische Angaben</summary><p>Begründungs-ID <code>{esc(bid)}</code> in <code>begruendungen.md</code>.</p></details>'
        )
        parts.append("</article>")
        return "\n".join(parts)

    def source_row(self, sid: str, src: dict) -> str:
        version = src.get("veroeffentlichung") or src.get("fassung", "")
        snap = src.get("schnappschuss") or {}
        if snap.get("pfad"):
            kept = f'Wortlaut abgelegt: <a href="{esc(snap["pfad"])}">{esc(snap["pfad"])}</a>'
            digest = snap.get("sha256", "")
        elif src.get("abruf_sha256"):
            kept = "Nur der Hash des Abrufs, der Wortlaut ist nicht sicher gemeinfrei."
            digest = src["abruf_sha256"]
        else:
            kept = "Nicht abgelegt."
            digest = ""
        url = (
            f'<a href="{esc(src["url"])}">{esc(source_name(src, sid))}</a>'
            if src.get("url")
            else esc(source_name(src, sid))
        )
        return (
            f'<li id="quelle-{esc(sid)}"><p class="srctitle">{url} <span class="kind">{esc(src.get("art", ""))}</span></p>'
            f'<p class="srcfull">{esc(src.get("titel", sid))}</p>'
            f"<details class=\"tech\"><summary>Fassung und Abruf</summary><p>{esc(version)}</p>"
            f"<p>Abgerufen: {esc(src.get('abgerufen', 'nicht angegeben'))}. {kept}</p>"
            + (f"<p>SHA-256 <code>{esc(digest)}</code></p>" if digest else "")
            + f"<p>Quellen-ID <code>{esc(sid)}</code></p></details></li>"
        )

    def page(self) -> str:
        meta = self.module.meta
        rules = self.module.rules
        counts = {
            s: sum(1 for r in rules.values() if r.get("status") == s)
            for s in STATUS_TEXT
        }
        no_status = sum(1 for r in rules.values() if r.get("status") not in STATUS_TEXT)
        reviewed = sum(1 for r in rules.values() if r.get("geprueft"))

        groups: dict[str, list[str]] = {}
        for rid in rules:
            groups.setdefault(self.rule_heading.get(rid, ""), []).append(rid)
        rule_html = []
        for heading, rids in groups.items():
            if heading and len(rids) > 1:
                rule_html.append(f'<h3 class="group">{esc(heading)}</h3>')
            rule_html += [self.rule(rid, rules[rid]) for rid in rids]
        reason_html = [self.reasoning(bid, b) for bid, b in self.reasonings.items()]
        used = [s for s in dict.fromkeys(self.used_sources) if s in self.sources]
        other = [s for s in self.sources if s not in used]
        source_html = [self.source_row(s, self.sources[s]) for s in used]
        other_html = [self.source_row(s, self.sources[s]) for s in other]

        level = int(meta.get("reifegrad", 0))
        summary = " · ".join(
            [f"{counts[s]} {s}" for s in STATUS_TEXT if counts[s]]
            + ([f"{no_status} ohne Status"] if no_status else [])
        )
        reviewed_text = (
            f"{reviewed} von {len(rules)} Regeln hat ein Mensch gegen die Quellen geprüft."
            if reviewed
            else "Noch keine Regel hat ein Mensch gegen die Quellen geprüft."
        )
        warn = (
            f'<p class="warn">{self.missing_quotes} Zitate stehen nicht im abgelegten Wortlaut.</p>'
            if self.missing_quotes
            else ""
        )
        return TEMPLATE.format(
            title=esc(meta.get("titel", self.dir.name)),
            module_id=esc(meta.get("id", self.dir.name)),
            stand=esc(meta.get("stand", "?")),
            level=level,
            maturity=esc(MATURITY.get(level, "?")),
            version=esc(program_version()),
            summary=esc(summary),
            n_rules=len(rules),
            n_reasonings=len(self.reasonings),
            n_sources=len(used),
            reviewed=esc(reviewed_text),
            warn=warn,
            rules="\n".join(rule_html),
            reasonings="\n".join(reason_html),
            sources="\n".join(source_html),
            other_sources=(
                f'<details class="more"><summary>Weitere {len(other)} Quellen des Moduls</summary><ul class="sources">{"".join(other_html)}</ul></details>'
                if other
                else ""
            ),
        )


TEMPLATE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}: Lesefassung</title>
<style>
:root {{
  --ink: #1d2126; --muted: #5d6670; --line: #dde1e5; --paper: #fbfaf7; --card: #ffffff;
  --accent: #24527a; --ok: #2f6b3c; --ok-bg: #e5f1e7; --mid: #8a5a00; --mid-bg: #fbefd6;
  --bad: #9b2c2c; --bad-bg: #f8e1e1; --mark: #fff0a8; --quote: #f3f1ea;
}}
@media (prefers-color-scheme: dark) {{
  :root {{
    --ink: #e4e6e8; --muted: #a0a8b0; --line: #343a40; --paper: #16191c; --card: #1e2226;
    --accent: #8fb8de; --ok: #9fd3a9; --ok-bg: #213628; --mid: #f0c46b; --mid-bg: #3a2f18;
    --bad: #f0a0a0; --bad-bg: #3d2222; --mark: #5c4f12; --quote: #25292d;
  }}
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink);
  font: 17px/1.6 Charter, "Iowan Old Style", Georgia, serif; }}
main {{ max-width: 44rem; margin: 0 auto; padding: 2.5rem 1.25rem 5rem; }}
h1, h2, h3, h4, .badge, .label, nav, summary, .kind, .answer, .meta {{
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif; }}
h1 {{ font-size: 1.7rem; line-height: 1.25; margin: 0 0 .5rem; }}
h2 {{ font-size: 1.3rem; margin: 3.5rem 0 1rem; padding-bottom: .4rem; border-bottom: 2px solid var(--ink); }}
h3 {{ font-size: 1.08rem; margin: 0; }}
h3.group {{ margin: 2.2rem 0 .8rem; color: var(--muted); font-weight: 600; font-size: .95rem;
  text-transform: uppercase; letter-spacing: .04em; }}
h4 {{ font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 1rem 0 .2rem; }}
a {{ color: var(--accent); }}
code {{ font: .85em ui-monospace, SFMono-Regular, Menlo, monospace; background: var(--quote); padding: .05em .3em; border-radius: 3px; }}
.meta {{ color: var(--muted); font-size: .9rem; margin: 0 0 1.5rem; }}
.overview {{ background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 1rem 1.25rem; }}
.overview p {{ margin: .3rem 0; }}
.overview .big {{ font-family: -apple-system, system-ui, sans-serif; font-size: 1.05rem; font-weight: 600; }}
nav {{ font-size: .9rem; margin: 1rem 0 0; }}
nav a {{ margin-right: 1rem; }}
.legend {{ font-size: .92rem; color: var(--muted); }}
.legend .badge {{ margin-right: .3rem; }}
article {{ background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 1.1rem 1.25rem; margin: 0 0 1rem; }}
article header {{ display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; }}
.badge {{ font-size: .75rem; font-weight: 600; padding: .15rem .55rem; border-radius: 999px; white-space: nowrap; }}
.badge.belegt {{ color: var(--ok); background: var(--ok-bg); }}
.badge.ausgelegt {{ color: var(--mid); background: var(--mid-bg); }}
.badge.vermutet, .badge.ohne {{ color: var(--bad); background: var(--bad-bg); }}
article p {{ margin: .35rem 0; }}
.intro {{ margin-bottom: 0; }}
ul.conds {{ margin: .2rem 0; padding-left: 1.2rem; }}
.answer {{ font-size: .88rem; font-weight: 600; white-space: nowrap; }}
.answer::before {{ content: "→ "; color: var(--muted); font-weight: 400; }}
.else p {{ color: var(--muted); }}
.these {{ font-style: italic; }}
.cite {{ margin: .6rem 0 .9rem; }}
blockquote {{ margin: 0; padding: .55rem .9rem; background: var(--quote); border-left: 3px solid var(--accent); border-radius: 0 4px 4px 0; }}
.source {{ font-size: .9rem; color: var(--muted); margin: .25rem 0 0 .9rem !important; }}
.noquote .source {{ margin-left: 0 !important; }}
.hint {{ font-size: .85rem; color: var(--muted); }}
.warn {{ font-family: system-ui, sans-serif; font-size: .9rem; color: var(--bad); background: var(--bad-bg); padding: .4rem .7rem; border-radius: 4px; }}
details {{ margin: .4rem 0 0; }}
summary {{ cursor: pointer; font-size: .82rem; color: var(--muted); }}
details.ctx {{ margin-left: .9rem; }}
.passage {{ font-size: .92rem; white-space: pre-line; border-left: 1px solid var(--line); padding-left: .8rem; }}
mark {{ background: var(--mark); color: inherit; padding: 0 .1em; }}
ol.steps {{ padding-left: 1.4rem; margin: .8rem 0; }}
ol.steps li {{ margin: 0 0 .9rem; padding-left: .2rem; }}
li.conclusion {{ list-style: none; margin-left: -1.4rem; padding: .5rem .8rem; border: 1px solid var(--line); border-radius: 6px; }}
.label {{ font-weight: 600; font-size: .9rem; }}
.ref {{ font-size: .9rem; color: var(--muted); }}
.links {{ font-size: .9rem; color: var(--muted); }}
aside.open {{ background: var(--mid-bg); border-radius: 6px; padding: .3rem .9rem .6rem; margin: 1rem 0 .5rem; }}
aside.open h4 {{ color: var(--mid); margin-top: .5rem; }}
.review {{ font-family: system-ui, sans-serif; font-size: .82rem; margin-top: .8rem !important; }}
.review.none {{ color: var(--bad); }}
.review.done {{ color: var(--ok); }}
details.tech p {{ font-size: .82rem; color: var(--muted); margin: .2rem 0; word-break: break-word; }}
ul.sources {{ list-style: none; padding: 0; }}
ul.sources li {{ border-bottom: 1px solid var(--line); padding: .6rem 0; }}
.srctitle {{ margin: 0; font-weight: 600; }}
.srcfull {{ margin: 0; font-size: .9rem; color: var(--muted); }}
.kind {{ font-size: .72rem; font-weight: 500; color: var(--muted); border: 1px solid var(--line); border-radius: 4px; padding: 0 .35rem; margin-left: .3rem; }}
footer {{ margin-top: 3rem; font-size: .82rem; color: var(--muted); }}
:target {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
@media print {{ details {{ display: block; }} details > summary {{ display: none; }} article {{ break-inside: avoid; }} }}
</style>
</head>
<body>
<main>
<h1>{title}</h1>
<p class="meta">Modul <code>{module_id}</code> · Stand {stand} · Reifegrad {level} ({maturity})</p>

<section class="overview">
<p class="big">{n_rules} Regeln: {summary}</p>
<p>{reviewed}</p>
{warn}
<p class="legend"><span class="badge belegt">belegt</span> steht so in der Quelle.
<span class="badge ausgelegt">ausgelegt</span> aus Quellen abgeleitet, die Ableitung steht unter Begründungen.
<span class="badge vermutet">vermutet</span> plausibel, aber nicht belegt.</p>
<nav><a href="#regeln">Regeln</a><a href="#begruendungen">Begründungen ({n_reasonings})</a><a href="#quellen">Quellen ({n_sources})</a></nav>
</section>

<h2 id="regeln">Regeln</h2>
{rules}

<h2 id="begruendungen">Begründungen</h2>
<p>Für jede ausgelegte Regel steht hier der Weg von der Quelle zur Regel, Schritt für Schritt. Lies vor allem den Kasten „Offen“: Dort steht, was nicht belegt ist.</p>
{reasonings}

<h2 id="quellen">Quellen</h2>
<p>Die Quellen, auf die sich Regeln und Begründungen stützen, in der Fassung, in der sie abgelegt sind.</p>
<ul class="sources">
{sources}
</ul>
{other_sources}

<footer>
<p>Erzeugt mit {version} aus <code>regeln.md</code>, <code>begruendungen.md</code> und <code>quellen.md</code>.
Diese Datei nicht bearbeiten: Änderungen gehören in das Modul, danach <code>uv run werkzeuge/lesefassung.py module/{module_id}</code> neu ausführen.</p>
</footer>
</main>
</body>
</html>
"""


def render(module_dir: Path) -> tuple[str, Renderer]:
    renderer = Renderer(module_dir)
    return renderer.page(), renderer


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lesefassung eines Moduls als HTML erzeugen"
    )
    parser.add_argument(
        "modul", type=Path, help="Pfad zum Modul, etwa module/lohnsteuer-anmeldung"
    )
    parser.add_argument(
        "--ausgabe", type=Path, help="Zieldatei (Standard: <modul>/lesefassung.html)"
    )
    args = parser.parse_args(argv)
    if not (args.modul / "modul.yaml").exists():
        print(f"Kein Modul: {args.modul}", file=sys.stderr)
        return 1
    page, renderer = render(args.modul)
    target = args.ausgabe or args.modul / "lesefassung.html"
    target.write_text(page)
    print(f"Lesefassung geschrieben: {target}")
    if renderer.missing_quotes:
        print(
            f"Warnung: {renderer.missing_quotes} Zitate nicht im abgelegten Wortlaut gefunden",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
