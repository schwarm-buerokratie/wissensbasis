# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Store the wording of a source as a snapshot and record it in quellen.md.

Usage:
  uv run werkzeuge/quelle_sichern.py module/<id> <quelle-id> [<quelle-id> ...]
  uv run werkzeuge/quelle_sichern.py module/<id> --alle

Fetches the url of each schwarm:quelle block and writes the text to
module/<id>/quellen/<quelle-id>.txt (entscheidungen/0006, "Zitierform"):

- gesetze-im-internet.de: the single provision from the official XML edition,
  with sentence numbers as [1], [2] ... and the "Stand" of the whole law,
  which goes into `veroeffentlichung`
- PDF: text layer via pdftotext (poppler)
- other pages: visible text of the HTML

Then sets `abgerufen` and `schnappschuss: {pfad, sha256}` in the block.
Pages, forms and leaflets of authorities (art behoerdenseite, merkblatt,
formular, amtliche-vorgabe) only get `abruf_sha256`, the hash of what was
fetched: their wording is not clearly in the public domain.
pruefen.py checks the hash and that every `zitat` occurs in the snapshot.
Only use this for sources that may be copied: statutes, ordinances, official
decrees and court decisions are in the public domain (section 5 UrhG).
Pages of private publishers are not stored, only cited.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import io
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pruefen import BLOCK, Module  # noqa: E402

AGENT = "schwarm-buerokratie-quellen/1.0"
GII = re.compile(r"https?://www\.gesetze-im-internet\.de/([^/]+)/__([0-9a-z_]+)\.html")
# What happens to each kind of source (entscheidungen/0006, "Zitierform"):
# public domain under section 5 UrhG -> text snapshot; pages, forms and leaflets
# of authorities -> only the hash of what was fetched; the rest is only cited.
STORE_TEXT = {"gesetz", "verordnung", "aenderungsgesetz", "rechtsprechung", "verwaltungsanweisung"}
HASH_ONLY = {"behoerdenseite", "merkblatt", "formular", "amtliche-vorgabe"}


def fetch(url: str) -> bytes:
    """Fetch with curl: it uses the system certificates, Python's store may lack some."""
    if shutil.which("curl"):
        out = subprocess.run(
            ["curl", "-sSfL", "--max-time", "60", "-A", AGENT, url],
            capture_output=True, check=False,
        )
        if out.returncode == 0:
            return out.stdout
        raise RuntimeError(out.stderr.decode(errors="replace").strip())
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def xml_text(fragment: str) -> str:
    """Readable text of a provision from the gesetze-im-internet XML."""
    t = re.sub(r'<SUP class="Rec">(\d+)</SUP>', r"[\1] ", fragment)
    t = re.sub(r"<DT>(.*?)</DT>", r"\n  \1 ", t, flags=re.S)
    t = re.sub(r"</P>|<BR\s*/>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    lines = [re.sub(r"[ \t]+", " ", line).rstrip() for line in t.splitlines()]
    return "\n".join(line for line in lines if line.strip()) + "\n"


def statute(url: str) -> tuple[str, str]:
    """Text of one provision and the Stand of the law."""
    match = GII.match(url)
    assert match
    abbr, nr = match.groups()
    label = "§ " + nr.replace("_", " ")
    raw = fetch(f"https://www.gesetze-im-internet.de/{abbr}/xml.zip")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = next(n for n in z.namelist() if n.endswith(".xml"))
        doc = z.read(name).decode("utf-8")
    stand = [
        re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m))).strip()
        for m in re.findall(r"<standangabe[^>]*>(.*?)</standangabe>", doc, re.S)
    ]
    for norm in re.findall(r"<norm[^>]*>.*?</norm>", doc, re.S):
        enbez = re.search(r"<enbez>(.*?)</enbez>", norm)
        if enbez and html.unescape(enbez.group(1)).strip() == label:
            title = re.search(r"<titel[^>]*>(.*?)</titel>", norm, re.S)
            heading = f"{label} {html.unescape(re.sub(r'<[^>]+>', '', title.group(1))) if title else ''}"
            content = re.search(r"<Content>(.*?)</Content>", norm, re.S)
            return heading.strip() + "\n\n" + xml_text(
                content.group(1) if content else ""
            ), "; ".join(stand)
    raise ValueError(f"{label} nicht in {abbr}/xml.zip gefunden")


def short_stand(stand: str) -> str:
    """Last amending act worked in, and acts announced but not yet worked in."""
    last = re.search(r"zuletzt geändert durch (.+?)(?:;|$)", stand)
    pending = list(
        dict.fromkeys(
            re.findall(r"G v\. [\d.]+ I Nr\. \d+", " ".join(
                part for part in stand.split(";") if "noch nicht" in part
            ))
        )
    )
    text = f"zuletzt geändert durch {last.group(1).strip()}" if last else "Stand unbekannt"
    if pending:
        text += "; noch nicht eingearbeitet: " + ", ".join(pending)
    return re.sub(r"G v\. ([\d.]+) I Nr\. (\d+)", r"G v. \1 (BGBl. I Nr. \2)", text)


def pdf(raw: bytes) -> str:
    if not shutil.which("pdftotext"):
        raise RuntimeError("pdftotext fehlt (poppler installieren)")
    out = subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
        input=raw,
        capture_output=True,
        check=True,
    )
    return out.stdout.decode("utf-8")


def page(raw: bytes) -> str:
    text = raw.decode("utf-8", errors="replace")
    charset = re.search(r'charset=["\']?([\w-]+)', text[:2000])
    if charset and charset.group(1).lower() not in ("utf-8", "utf8"):
        text = raw.decode(charset.group(1), errors="replace")
    text = re.sub(r"(?is)<(script|style|nav|header|footer)[^>]*>.*?</\1>", "", text)
    text = re.sub(r"(?i)</(p|div|li|h\d|tr|br)>|<br\s*/?>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line) + "\n"


def snapshot(src: dict) -> tuple[str, str, str]:
    """Return text, Stand (statutes only) and SHA-256 of what was fetched."""
    url = src["url"]
    if GII.match(url):
        text, stand = statute(url)
        return text, stand, hashlib.sha256(text.encode()).hexdigest()
    raw = fetch(url)
    text = pdf(raw) if raw[:5] == b"%PDF-" else page(raw)
    return text, "", hashlib.sha256(raw).hexdigest()


def set_fields(block: str, fields: dict[str, object]) -> str:
    """Replace or append top-level keys in the YAML text of one block."""
    lines = block.rstrip("\n").split("\n")
    for key, value in fields.items():
        flow = isinstance(value, dict)
        dumped = yaml.safe_dump(
            {key: value}, allow_unicode=True, width=1000, default_flow_style=flow
        ).rstrip("\n")
        if flow:
            dumped = dumped[1:-1]  # "{key: {...}}" -> "key: {...}"
        start = next(
            (i for i, line in enumerate(lines) if line.startswith(f"{key}:")), None
        )
        if start is None:
            lines.append(dumped)
            continue
        end = start + 1
        while end < len(lines) and lines[end].startswith((" ", "-")):
            end += 1
        lines[start:end] = dumped.split("\n")
    return "\n".join(lines) + "\n"


def store(module_dir: Path, qid: str, today: str) -> str:
    for md in sorted(module_dir.rglob("*.md")):
        text = md.read_text()
        for m in BLOCK.finditer(text):
            if m.group(1) != "quelle":
                continue
            src = yaml.safe_load(m.group(2))
            if src.get("id") != qid:
                continue
            kind = src.get("art")
            if kind in HASH_ONLY:
                digest = hashlib.sha256(fetch(src["url"])).hexdigest()
                new_block = set_fields(m.group(2), {"abgerufen": today, "abruf_sha256": digest})
                md.write_text(text[: m.start(2)] + new_block + text[m.end(2) :])
                return f"{qid}: nur Hash des Abrufs ({kind})"
            if kind not in STORE_TEXT:
                return f"{qid}: {kind or 'ohne art'} wird nicht abgelegt, nur zitiert"
            body, stand, fetched = snapshot(src)
            rel = f"quellen/{qid}.txt"
            head = [
                f"Quelle: {qid}, {src['titel']}",
                f"Abgerufen: {today} von {src['url']}",
                *([f"Stand: {stand}"] if stand else []),
                f"SHA-256 des Abrufs: {fetched}",
                *(["Satznummern stehen als [1], [2] vor dem Satz."] if stand else []),
                "",
                "",
            ]
            target = module_dir / rel
            target.parent.mkdir(exist_ok=True)
            target.write_text("\n".join(head) + body)
            fields: dict[str, object] = {"abgerufen": today}
            if stand:
                fields["veroeffentlichung"] = short_stand(stand)
            fields["schnappschuss"] = {
                "pfad": rel,
                "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            }
            new_block = set_fields(m.group(2), fields)
            md.write_text(text[: m.start(2)] + new_block + text[m.end(2) :])
            return f"{qid}: {rel} ({len(body)} Zeichen){', Stand übernommen' if stand else ''}"
    return f"{qid}: keine Quelle mit dieser id"


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 1
    module_dir = Path(argv[0])
    ids = argv[1:]
    if ids == ["--alle"]:
        ids = list(Module(module_dir).blocks["quelle"])
    today = dt.date.today().isoformat()
    failed = 0
    for qid in ids:
        try:
            print(store(module_dir, qid, today))
        except Exception as exc:  # report and go on with the next source
            failed += 1
            print(f"{qid}: nicht abgelegt ({exc})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
