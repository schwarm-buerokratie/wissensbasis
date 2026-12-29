# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Seal, back up, check and restore a case file (Entscheidung 0005).

Called through akte.py:
  uv run werkzeuge/akte.py siegeln <akte>
  uv run werkzeuge/akte.py sichern <akte> [--ziel <name>] [--ohne-zeitstempel]
  uv run werkzeuge/akte.py pruefen <akte>
  uv run werkzeuge/akte.py wiederherstellen <akte> --schluessel <age-datei>
                                  [--ziel <name>] [--buendel <name>] [--nach <ordner>]

What lands where, inside the case file:
  siegel.log            one JSON object per line, only ever appended
                        (art: siegel, buendel, upload, pruefung)
  siegel/<stamp>.sha256 SHA-256 of every file under belege/ (in a Lohnakte also
                        personen/<nr>/belege/, Entscheidung 0014) and of
                        verfahrensdokumentation.md, readable with `shasum -a 256 -c`
  siegel/<bundle>.tsq/.tsr  RFC 3161 time stamp over the bundle's checksum
  siegel/tsa/           certificates of the time stamp service, to verify offline

The bundle is `git bundle --all` over the git repository that holds the case
file, encrypted with age to the recipient in akte.yaml. Only the checksum of
the encrypted bundle goes to the time stamp service.

Targets in akte.yaml, section sicherung.ziele:
  - name: archiv            # free name, used with --ziel
    s3: <bucket>            # S3 with Object Lock, uploaded with the AWS CLI
    modus: produktiv        # produktiv: Compliance lock until 31.12. of year + sperre_jahre
                            # test: Governance lock for sperre_tage, class STANDARD
    profil: <aws-profil>    # optional; credentials never live in the case file
  - name: platte
    ordner: /Volumes/Archiv-A
    modus: produktiv

Safety: a test target only accepts a repository in which every case file has
`testakte: true`; a productive target never accepts a test case file.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lohnkonto as lk  # noqa: E402

TSA_URL = "https://freetsa.org/tsr"
TSA_CERTS = {
    "cacert.pem": "https://freetsa.org/files/cacert.pem",
    "tsa.crt": "https://freetsa.org/files/tsa.crt",
}
SEALED_FILES = ["verfahrensdokumentation.md"]
SEALED_DIRS = ["belege"]
DEFAULT_LOCK_YEARS = 10
DEFAULT_TEST_DAYS = 1
STALE_DAYS = 35


class BackupError(Exception):
    pass


# ---------------------------------------------------------------- helpers


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, **kw)
    except FileNotFoundError:
        raise BackupError(f"Programm fehlt: {cmd[0]}. Bitte installieren.")
    except subprocess.CalledProcessError as e:
        msg = (e.stderr or e.stdout or "").strip()
        raise BackupError(f"{' '.join(cmd[:3])} … ist gescheitert: {msg}")


def need(*programs: str) -> None:
    missing = [p for p in programs if not shutil.which(p)]
    if missing:
        raise BackupError(
            "Programm fehlt: " + ", ".join(missing) + ". Bitte installieren."
        )


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Akte:
    def __init__(self, path: Path):
        self.dir = path.expanduser().resolve()
        self.yaml_path = self.dir / "akte.yaml"
        if not self.yaml_path.exists():
            raise BackupError(f"Keine Akte: {self.yaml_path} fehlt")
        self.meta = yaml.safe_load(self.yaml_path.read_text()) or {}
        self.sicherung = self.meta.get("sicherung") or {}
        try:
            top = run(["git", "-C", str(self.dir), "rev-parse", "--show-toplevel"])
        except BackupError:
            raise BackupError(
                f"{self.dir} liegt in keinem Git-Repository. Erst `git init` im Aktenordner."
            )
        self.repo = Path(top.stdout.strip()).resolve()
        self.log_path = self.dir / "siegel.log"
        self.seal_dir = self.dir / "siegel"

    def rel(self, p: Path) -> str:
        return p.relative_to(self.dir).as_posix()

    def git(self, *args: str) -> str:
        return run(["git", "-C", str(self.repo), *args]).stdout

    def head(self) -> str:
        return self.git("rev-parse", "HEAD").strip()

    def events(self, art: str | None = None) -> list[dict]:
        if not self.log_path.exists():
            return []
        out = []
        for line in self.log_path.read_text().splitlines():
            if line.strip():
                ev = json.loads(line)
                if art is None or ev.get("art") == art:
                    out.append(ev)
        return out

    def log(self, event: dict) -> None:
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False, sort_keys=False) + "\n")

    def targets(self) -> list[dict]:
        ziele = self.sicherung.get("ziele") or []
        out = []
        for i, z in enumerate(ziele, start=1):
            if not isinstance(z, dict) or not ("s3" in z or "ordner" in z):
                raise BackupError(
                    f"sicherung.ziele Nr. {i} ist unvollständig: braucht s3: <bucket> oder ordner: <pfad>"
                )
            z = dict(z)
            z.setdefault("name", z.get("s3") or Path(z["ordner"]).name)
            z.setdefault("modus", "produktiv")
            if z["modus"] not in ("test", "produktiv"):
                raise BackupError(
                    f"Ziel {z['name']}: modus muss test oder produktiv sein"
                )
            out.append(z)
        return out

    def recipient(self) -> str:
        r = self.sicherung.get("empfaenger")
        if not r or not str(r).startswith("age1"):
            raise BackupError(
                "sicherung.empfaenger fehlt in akte.yaml: öffentlicher age-Schlüssel (age1…). "
                "Aus dem geheimen Schlüssel mit `age-keygen -y <datei>`."
            )
        return str(r)

    def is_test(self) -> bool:
        return self.meta.get("testakte") is True

    def committed_problems(self) -> list[str]:
        paths = [p for p in SEALED_FILES + SEALED_DIRS if (self.dir / p).exists()]
        if not paths:
            return []
        out = self.git(
            "status", "--porcelain", "--", *[str(self.dir / p) for p in paths]
        )
        return [line[3:] for line in out.splitlines() if line.strip()]

    def set_field(self, field: str, value: str) -> bool:
        """Set sicherung.<field> in akte.yaml if the file has no other pending change."""
        pending = self.git("status", "--porcelain", "--", str(self.yaml_path)).strip()
        if pending:
            return False
        text = self.yaml_path.read_text()
        new, n = re.subn(
            rf"^(\s+{field}:)\s*[^#\n]*?(\s*(#.*)?)$",
            lambda m: f"{m.group(1)} {value}{m.group(2) or ''}",
            text,
            count=1,
            flags=re.M,
        )
        if n == 0 or new == text:
            return False
        self.yaml_path.write_text(new)
        return True

    def commit(self, message: str, paths: list[Path]) -> None:
        existing = [str(p) for p in paths if p.exists()]
        self.git("add", "--", *existing)
        staged = self.git("diff", "--cached", "--name-only", "--", *existing).strip()
        if staged:
            self.git("commit", "-q", "-m", message, "--", *existing)


def belege_dirs(akte: Akte) -> list[Path]:
    """belege/ and, in a Lohnakte, personen/<nr>/belege/ (Entscheidung 0014)."""
    dirs = [akte.dir / d for d in SEALED_DIRS]
    dirs += sorted(p for p in akte.dir.glob("personen/*/belege") if p.parent.name.isdigit())
    return dirs


def belege_csvs(akte: Akte) -> list[Path]:
    return [f for d in belege_dirs(akte) if d.is_dir() for f in sorted(d.rglob("*.csv"))]


def sealed_paths(akte: Akte) -> list[Path]:
    files = []
    for name in SEALED_FILES:
        p = akte.dir / name
        if p.is_file():
            files.append(p)
    for base in belege_dirs(akte):
        if base.is_dir():
            files += sorted(
                p for p in base.rglob("*") if p.is_file() and p.name != ".DS_Store"
            )
    return files


def manifest_text(akte: Akte) -> str:
    return "".join(f"{sha256_file(p)}  {akte.rel(p)}\n" for p in sealed_paths(akte))


def read_manifest(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text().splitlines():
        if line.strip():
            digest, name = line.split("  ", 1)
            out[name] = digest
    return out


# ---------------------------------------------------------------- siegeln


def seal(akte: Akte, quiet: bool = False) -> dict:
    """Write a new seal if the sealed files changed since the last one."""
    pending = akte.committed_problems()
    if pending:
        raise BackupError(
            "Nicht committet, deshalb nicht siegelbar: "
            + ", ".join(pending)
            + ". Erst in der Akte committen."
        )
    text = manifest_text(akte)
    digest = hashlib.sha256(text.encode()).hexdigest()
    last = akte.events("siegel")
    if last and last[-1]["pruefwert"] == digest:
        if not quiet:
            print(
                f"Siegel unverändert seit {last[-1]['zeit']} ({len(text.splitlines())} Dateien)"
            )
        return last[-1]
    t = now_utc()
    commit = akte.head()
    name = f"{t.strftime('%Y-%m-%dT%H%M%SZ')}-{commit[:7]}.sha256"
    akte.seal_dir.mkdir(exist_ok=True)
    (akte.seal_dir / name).write_text(text)
    event = {
        "art": "siegel",
        "zeit": iso(t),
        "commit": commit,
        "dateien": len(text.splitlines()),
        "liste": f"siegel/{name}",
        "pruefwert": digest,
        "ketten": chain_heads(akte),
    }
    akte.log(event)
    akte.commit(f"Siegel {iso(t)}", [akte.log_path, akte.seal_dir])
    if not quiet:
        print(
            f"Gesiegelt: {event['dateien']} Dateien, Prüfwert {digest[:16]}…, Liste {event['liste']}"
        )
    return event


def chain_heads(akte: Akte) -> dict[str, str]:
    heads = {}
    for f in belege_csvs(akte):
        rows = lk.read(f)
        if rows and "pruefsumme" in rows[-1]:
            heads[akte.rel(f)] = rows[-1]["pruefsumme"]
    return heads


# ---------------------------------------------------------------- zeitstempel


def tsa_certs(akte: Akte) -> Path:
    folder = akte.seal_dir / "tsa"
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in TSA_CERTS.items():
        if not (folder / name).exists():
            with urllib.request.urlopen(url, timeout=30) as r:
                (folder / name).write_bytes(r.read())
    return folder


def timestamp(akte: Akte, digest_hex: str, stem: str) -> str:
    need("openssl")
    tsq = akte.seal_dir / f"{stem}.tsq"
    tsr = akte.seal_dir / f"{stem}.tsr"
    run(
        [
            "openssl",
            "ts",
            "-query",
            "-digest",
            digest_hex,
            "-sha256",
            "-cert",
            "-out",
            str(tsq),
        ]
    )
    req = urllib.request.Request(
        TSA_URL,
        data=tsq.read_bytes(),
        headers={"Content-Type": "application/timestamp-query"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        tsr.write_bytes(r.read())
    verify_timestamp(akte, stem)
    return akte.rel(tsr)


def verify_timestamp(akte: Akte, stem: str) -> str:
    certs = tsa_certs(akte)
    out = run(
        [
            "openssl",
            "ts",
            "-verify",
            "-queryfile",
            str(akte.seal_dir / f"{stem}.tsq"),
            "-in",
            str(akte.seal_dir / f"{stem}.tsr"),
            "-CAfile",
            str(certs / "cacert.pem"),
            "-untrusted",
            str(certs / "tsa.crt"),
        ]
    )
    reply = run(
        ["openssl", "ts", "-reply", "-in", str(akte.seal_dir / f"{stem}.tsr"), "-text"]
    ).stdout
    m = re.search(r"Time stamp:\s*(.+)", reply)
    if "OK" not in out.stdout:
        raise BackupError(f"Zeitstempel {stem} ließ sich nicht prüfen")
    return m.group(1).strip() if m else "?"


# ---------------------------------------------------------------- ziele


def check_modes(akte: Akte, targets: list[dict]) -> None:
    for z in targets:
        if z["modus"] == "produktiv" and akte.is_test():
            raise BackupError(
                f"Ziel {z['name']} ist produktiv, die Akte ist als testakte markiert. Abgebrochen."
            )
        if z["modus"] == "test":
            others = [
                p.parent
                for p in akte.repo.rglob("akte.yaml")
                if ".git" not in p.parts
                and (yaml.safe_load(p.read_text()) or {}).get("testakte") is not True
            ]
            if others:
                names = ", ".join(str(p.relative_to(akte.repo)) for p in others)
                raise BackupError(
                    f"Ziel {z['name']} ist ein Test-Ziel und nimmt nur ausgedachte Daten. "
                    f"Im Bündel stünden echte Akten ({names}). Abgebrochen."
                )


def lock_for(akte: Akte, z: dict) -> tuple[str, str, str]:
    """Return (mode, retain-until, storage class) for a target."""
    if z["modus"] == "test":
        days = int(z.get("sperre_tage", DEFAULT_TEST_DAYS))
        return (
            "GOVERNANCE",
            iso(now_utc() + dt.timedelta(days=days)),
            z.get("klasse", "STANDARD"),
        )
    years = [
        int(p.name)
        for d in belege_dirs(akte)
        for p in d.glob("*")
        if re.fullmatch(r"\d{4}", p.name)
    ]
    year = max(years) if years else now_utc().year
    jahre = int(akte.sicherung.get("sperre_jahre", DEFAULT_LOCK_YEARS))
    return (
        "COMPLIANCE",
        f"{year + jahre}-12-31T23:59:59Z",
        z.get("klasse", "DEEP_ARCHIVE"),
    )


def aws(z: dict, *args: str) -> dict:
    cmd = ["aws", "s3api", *args, "--output", "json"]
    if z.get("profil"):
        cmd += ["--profile", str(z["profil"])]
    if z.get("region"):
        cmd += ["--region", str(z["region"])]
    out = run(cmd).stdout
    return json.loads(out) if out.strip() else {}


def object_key(z: dict, name: str) -> str:
    prefix = str(z.get("praefix", "")).strip("/")
    return f"{prefix}/{name}" if prefix else name


def upload_s3(akte: Akte, z: dict, file: Path, sha_hex: str) -> dict:
    need("aws")
    mode, until, klasse = lock_for(akte, z)
    key = object_key(z, file.name)
    sha_b64 = base64.b64encode(bytes.fromhex(sha_hex)).decode()
    try:
        res = aws(
            z,
            "put-object",
            "--bucket",
            z["s3"],
            "--key",
            key,
            "--body",
            str(file),
            "--if-none-match",
            "*",
            "--object-lock-mode",
            mode,
            "--object-lock-retain-until-date",
            until,
            "--storage-class",
            klasse,
            "--checksum-algorithm",
            "SHA256",
            "--checksum-sha256",
            sha_b64,
        )
    except BackupError as e:
        if "PreconditionFailed" in str(e):
            raise BackupError(
                f"{key} liegt schon in {z['s3']}. Ein belegter Name wird nie überschrieben."
            )
        raise
    version = res.get("VersionId")
    if not version:
        raise BackupError(
            f"{z['s3']} hat keine VersionId geliefert. Ist Versionierung mit Object Lock an?"
        )
    head = aws(
        z,
        "head-object",
        "--bucket",
        z["s3"],
        "--key",
        key,
        "--version-id",
        version,
        "--checksum-mode",
        "ENABLED",
    )
    problems = []
    if head.get("ChecksumSHA256") != sha_b64:
        problems.append("Prüfwert weicht ab")
    if head.get("ObjectLockMode") != mode:
        problems.append(f"Sperrmodus ist {head.get('ObjectLockMode')}, erwartet {mode}")
    if not head.get("ObjectLockRetainUntilDate", "").startswith(until[:10]):
        problems.append(
            f"Sperre bis {head.get('ObjectLockRetainUntilDate')}, erwartet {until}"
        )
    if problems:
        raise BackupError(
            f"Upload nach {z['s3']}/{key} nicht in Ordnung: " + "; ".join(problems)
        )
    return {
        "ziel": z["name"],
        "modus": z["modus"],
        "ort": f"s3://{z['s3']}/{key}",
        "version_id": version,
        "sperre": mode.lower(),
        "sperre_bis": until,
        "klasse": klasse,
    }


def upload_folder(akte: Akte, z: dict, file: Path, sha_hex: str) -> dict:
    base = Path(z["ordner"]).expanduser()
    if not base.is_dir():
        raise BackupError(f"Ordner {base} nicht erreichbar. Datenträger angesteckt?")
    dest = base / object_key(z, file.name)
    if dest.exists():
        if sha256_file(dest) == sha_hex:
            return {
                "ziel": z["name"],
                "modus": z["modus"],
                "ort": str(dest),
                "hinweis": "lag schon dort",
            }
        raise BackupError(f"{dest} existiert mit anderem Inhalt. Nichts überschrieben.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".teil")
    shutil.copyfile(file, tmp)
    os.replace(tmp, dest)
    if sha256_file(dest) != sha_hex:
        raise BackupError(f"Kopie in {dest} hat einen anderen Prüfwert")
    dest.chmod(0o444)
    return {"ziel": z["name"], "modus": z["modus"], "ort": str(dest)}


def only_bookkeeping(akte: Akte, old: str, new: str) -> bool:
    """True if old..new changed nothing but this tool's own records.

    Every run commits siegel.log and the date in akte.yaml. Without this check
    each run would count as a new state and upload another locked bundle.
    """
    if old == new:
        return True
    try:
        names = akte.git("diff", "--name-only", old, new).split()
    except BackupError:
        return False
    prefix = akte.dir.relative_to(akte.repo).as_posix()
    prefix = "" if prefix == "." else prefix + "/"
    for name in names:
        rel = name[len(prefix):] if name.startswith(prefix) else None
        if rel is None:
            return False
        if rel == "siegel.log" or rel.startswith("siegel/"):
            continue
        if rel == "akte.yaml":
            diff = akte.git("diff", "-U0", old, new, "--", name).splitlines()
            changed = [l for l in diff if l[:1] in "+-" and not l.startswith(("+++", "---"))]
            if all(re.match(r"^[+-]\s+letzte_(sicherung|pruefung):", l) for l in changed):
                continue
        return False
    return True


# ---------------------------------------------------------------- sichern


def backup(akte: Akte, only: str | None, with_timestamp: bool) -> int:
    need("git", "age")
    targets = akte.targets()
    if only:
        targets = [z for z in targets if z["name"] == only]
        if not targets:
            raise BackupError(f"Kein Ziel namens {only} in sicherung.ziele")
    if not targets:
        raise BackupError(
            "sicherung.ziele ist leer. Mindestens ein Ziel eintragen (Entscheidung 0005)."
        )
    check_modes(akte, targets)
    recipient = akte.recipient()
    seal(akte)
    commit = akte.head()

    last_up: dict[str, str] = {}
    for u in akte.events("upload"):
        last_up[u["ziel"]] = u["commit"]
    todo = [
        z for z in targets
        if z["name"] not in last_up or not only_bookkeeping(akte, last_up[z["name"]], commit)
    ]
    if not todo:
        print(f"Stand {commit[:7]} liegt schon an allen Zielen. Nichts zu tun.")
        return 0

    dirty = [
        line[3:]
        for line in akte.git("status", "--porcelain").splitlines()
        if line.strip()
    ]
    if dirty:
        print(
            "Hinweis: nicht committet und deshalb nicht im Bündel: " + ", ".join(dirty)
        )

    with tempfile.TemporaryDirectory() as tmp:
        name = f"{now_utc().strftime('%Y-%m-%d')}-{commit[:12]}.bundle"
        plain = Path(tmp) / name
        akte.git("bundle", "create", "-q", str(plain), "--all")
        enc = Path(tmp) / f"{name}.age"
        run(["age", "-r", recipient, "-o", str(enc), str(plain)])
        sha_hex = sha256_file(enc)
        # age encrypts differently on every run, so each run records its own bundle.
        stamp = None
        if with_timestamp:
            try:
                stamp = timestamp(akte, sha_hex, enc.name)
            except (BackupError, OSError) as e:
                print(f"Hinweis: kein Zeitstempel ({e}). Sicherung läuft trotzdem weiter.")
        bundle_event = {
            "art": "buendel",
            "zeit": iso(now_utc()),
            "commit": commit,
            "datei": enc.name,
            "sha256": sha_hex,
            "groesse": enc.stat().st_size,
            "zeitstempel": stamp,
        }
        akte.log(bundle_event)
        print(
            f"Bündel {enc.name}: {bundle_event['groesse']} Bytes, SHA-256 {sha_hex[:16]}…"
            + (f", Zeitstempel {stamp}" if stamp else "")
        )

        failed = 0
        for z in todo:
            try:
                info = (
                    upload_s3(akte, z, enc, sha_hex)
                    if "s3" in z
                    else upload_folder(akte, z, enc, sha_hex)
                )
            except BackupError as e:
                print(f"FEHLER {z['name']}: {e}")
                failed += 1
                continue
            event = {
                "art": "upload",
                "zeit": iso(now_utc()),
                "commit": commit,
                "datei": enc.name,
                "sha256": sha_hex,
                **info,
            }
            akte.log(event)
            lock = (
                f", {info['sperre']} bis {info['sperre_bis']}"
                if "sperre" in info
                else ""
            )
            print(
                f"OK {z['name']}: {info['ort']}{lock}"
                + (f", VersionId {info['version_id']}" if "version_id" in info else "")
            )

    paths = [akte.log_path, akte.seal_dir]
    if not failed and akte.set_field(
        "letzte_sicherung", now_utc().strftime("%Y-%m-%d")
    ):
        paths.append(akte.yaml_path)
    akte.commit(f"Sicherung {commit[:7]}", paths)
    return 1 if failed else 0


# ---------------------------------------------------------------- pruefen


def check(akte: Akte) -> int:
    errors, hints, oks = [], [], []
    seals = akte.events("siegel")
    if not seals:
        hints.append(
            "Noch kein Siegel. `akte.py siegeln` oder `akte.py sichern` ausführen."
        )
    current = {akte.rel(p): p for p in sealed_paths(akte)}
    history: dict[str, list[tuple[str, str]]] = {}  # name -> [(seal date, digest)], oldest first
    for s in seals:
        lst = akte.dir / s["liste"]
        if not lst.exists():
            errors.append(f"Siegelliste {s['liste']} fehlt")
            continue
        if hashlib.sha256(lst.read_bytes()).hexdigest() != s["pruefwert"]:
            errors.append(f"Siegelliste {s['liste']} wurde nach dem Siegeln geändert")
            continue
        for name, digest in read_manifest(lst).items():
            history.setdefault(name, []).append((s["zeit"][:10], digest))
    for name, entries in history.items():
        if name not in current:
            errors.append(f"{name} fehlt, war am {entries[-1][0]} gesiegelt")
            continue
        now = sha256_file(current[name])
        if name in SEALED_FILES:
            # May be revised (GoBD Rz. 154): only the newest seal must match.
            if now != entries[-1][1]:
                errors.append(f"{name} wurde nach dem Siegel vom {entries[-1][0]} geändert")
            elif len({d for _, d in entries}) > 1:
                hints.append(f"{name} hat {len({d for _, d in entries})} gesiegelte Fassungen, frühere in Git")
            continue
        for date, digest in entries:
            if now != digest:
                errors.append(f"{name} wurde nach dem Siegel vom {date} geändert")
                break
    if seals:
        oks.append(
            f"{len(history)} gesiegelte Dateien unverändert"
            if not errors
            else f"{len(history)} gesiegelte Dateien geprüft"
        )
        unsealed = sorted(set(current) - set(history))
        if unsealed:
            hints.append(
                f"{len(unsealed)} Dateien noch ohne Siegel: "
                + ", ".join(unsealed[:5])
                + (" …" if len(unsealed) > 5 else "")
            )

    for f in belege_csvs(akte):
        cols = (
            lk.MASTER_COLUMNS
            if f.name.startswith("stammdaten")
            else (lk.JOURNAL_COLUMNS if f.name.startswith("lohnjournal") else None)
        )
        if cols is None:
            continue
        problems = lk.verify(f, cols)
        if problems:
            errors += problems
        else:
            oks.append(f"Prüfsummenkette {akte.rel(f)} intakt")

    for b in akte.events("buendel"):
        if b.get("zeitstempel"):
            stem = Path(b["zeitstempel"]).name[: -len(".tsr")]
            try:
                when = verify_timestamp(akte, stem)
                oks.append(f"Zeitstempel {b['datei']}: {when}")
            except (BackupError, OSError) as e:
                errors.append(f"Zeitstempel {b['datei']}: {e}")

    try:
        akte.git("fsck", "--no-progress")
        oks.append("Git-Repository der Akte fehlerfrei (git fsck)")
    except BackupError as e:
        errors.append(str(e))

    pending = akte.committed_problems()
    if pending:
        hints.append("Nicht committet: " + ", ".join(pending))

    uploads = akte.events("upload")
    if not uploads:
        hints.append("Noch keine Sicherung an ein Ziel.")
    else:
        last = max(
            dt.datetime.fromisoformat(u["zeit"].replace("Z", "+00:00")) for u in uploads
        )
        age = (now_utc() - last).days
        if age > STALE_DAYS:
            hints.append(f"Letzte Sicherung vor {age} Tagen.")
        else:
            oks.append(f"Letzte Sicherung {last.date()}")
    if not akte.events("pruefung"):
        hints.append(
            "Noch keine Wiederherstellung geprüft. Einmal im Jahr `akte.py wiederherstellen`."
        )

    for line in oks:
        print(f"OK       {line}")
    for line in hints:
        print(f"HINWEIS  {line}")
    for line in errors:
        print(f"FEHLER   {line}")
    print(
        f"\n{'FEHLER' if errors else 'OK'}: {len(errors)} Fehler, {len(hints)} Hinweise"
    )
    return 1 if errors else 0


# ---------------------------------------------------------------- wiederherstellen


def fetch_s3(z: dict, up: dict, dest: Path) -> None:
    need("aws")
    bucket, key = up["ort"][len("s3://") :].split("/", 1)
    try:
        aws(
            z,
            "get-object",
            "--bucket",
            bucket,
            "--key",
            key,
            "--version-id",
            up["version_id"],
            str(dest),
        )
    except BackupError as e:
        if "InvalidObjectState" not in str(e):
            raise
        head = aws(
            z,
            "head-object",
            "--bucket",
            bucket,
            "--key",
            key,
            "--version-id",
            up["version_id"],
        )
        if 'ongoing-request="true"' in head.get("Restore", ""):
            raise BackupError(
                "Abruf aus dem Archiv läuft noch. Später erneut aufrufen (bis zu 12 Stunden)."
            )
        aws(
            z,
            "restore-object",
            "--bucket",
            bucket,
            "--key",
            key,
            "--version-id",
            up["version_id"],
            "--restore-request",
            json.dumps({"Days": 3, "GlacierJobParameters": {"Tier": "Standard"}}),
        )
        raise BackupError(
            "Bündel liegt im Archiv. Abruf gestartet, in bis zu 12 Stunden erneut aufrufen."
        )


def restore(
    akte: Akte, key_file: Path, only: str | None, bundle: str | None, into: Path | None
) -> int:
    need("git", "age")
    uploads = akte.events("upload")
    if only:
        uploads = [u for u in uploads if u["ziel"] == only]
    if bundle:
        uploads = [u for u in uploads if u["datei"] == bundle]
    if not uploads:
        raise BackupError("Kein passender Upload in siegel.log")
    up = uploads[-1]
    targets = {z["name"]: z for z in akte.targets()}
    z = targets.get(up["ziel"], {"name": up["ziel"]})

    with tempfile.TemporaryDirectory() as tmp:
        enc = Path(tmp) / up["datei"]
        if up["ort"].startswith("s3://"):
            fetch_s3(z, up, enc)
        else:
            shutil.copyfile(up["ort"], enc)
        got = sha256_file(enc)
        if got != up["sha256"]:
            raise BackupError(
                f"Prüfwert des geholten Bündels weicht vom Siegel ab ({got[:16]}…)"
            )
        print(
            f"OK       Bündel {up['datei']} von {up['ziel']} geholt, Prüfwert stimmt mit siegel.log"
        )
        plain = Path(tmp) / up["datei"][: -len(".age")]
        run(["age", "-d", "-i", str(key_file.expanduser()), "-o", str(plain), str(enc)])
        print("OK       entschlüsselt")
        probe = Path(tmp) / "probe"
        run(["git", "init", "-q", str(probe)])
        run(["git", "-C", str(probe), "bundle", "verify", "-q", str(plain)])
        print("OK       git bundle verify: vollständige Historie")
        target = into or Path(tempfile.mkdtemp(prefix="akte-wiederhergestellt-"))
        if target.exists() and any(target.iterdir()):
            raise BackupError(f"{target} ist nicht leer")
        run(["git", "clone", "-q", str(plain), str(target)])
        run(["git", "-C", str(target), "checkout", "-q", up["commit"]])

    sub = akte.dir.relative_to(akte.repo)
    restored = target / sub

    def contained(commit: str) -> bool:
        res = subprocess.run(
            [
                "git",
                "-C",
                str(target),
                "merge-base",
                "--is-ancestor",
                commit,
                up["commit"],
            ],
            capture_output=True,
        )
        return res.returncode == 0

    # The newest seal whose list is already part of the bundled state.
    seals = [s for s in akte.events("siegel") if contained(s["commit"])]
    bad = 0
    if seals:
        s = seals[-1]
        manifest = (
            read_manifest(restored / s["liste"])
            if (restored / s["liste"]).exists()
            else None
        )
        if manifest is None:
            print(f"FEHLER   Siegelliste {s['liste']} fehlt im Bündel")
            bad += 1
        else:
            for name, digest in manifest.items():
                p = restored / name
                if not p.exists() or sha256_file(p) != digest:
                    print(f"FEHLER   {name} weicht im Bündel vom Siegel ab")
                    bad += 1
            if not bad:
                print(
                    f"OK       {len(manifest)} gesiegelte Dateien im Bündel unverändert"
                )
    print(f"Wiederhergestellt nach {target}")

    akte.log(
        {
            "art": "pruefung",
            "zeit": iso(now_utc()),
            "datei": up["datei"],
            "ziel": up["ziel"],
            "ergebnis": "ok" if not bad else "fehler",
        }
    )
    paths = [akte.log_path]
    if not bad and akte.set_field("letzte_pruefung", now_utc().strftime("%Y-%m-%d")):
        paths.append(akte.yaml_path)
    akte.commit(f"Wiederherstellung geprüft: {up['datei']}", paths)
    return 1 if bad else 0


# ---------------------------------------------------------------- cli


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="akte.py", add_help=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("siegeln")
    s.add_argument("akte")
    s = sub.add_parser("sichern")
    s.add_argument("akte")
    s.add_argument("--ziel")
    s.add_argument("--ohne-zeitstempel", action="store_true")
    s = sub.add_parser("pruefen")
    s.add_argument("akte")
    s = sub.add_parser("wiederherstellen")
    s.add_argument("akte")
    s.add_argument("--schluessel", required=True)
    s.add_argument("--ziel")
    s.add_argument("--buendel")
    s.add_argument("--nach")
    a = p.parse_args(argv)
    try:
        akte = Akte(Path(a.akte))
        if a.cmd == "siegeln":
            seal(akte)
            return 0
        if a.cmd == "sichern":
            return backup(akte, a.ziel, not a.ohne_zeitstempel)
        if a.cmd == "pruefen":
            return check(akte)
        return restore(
            akte,
            Path(a.schluessel),
            a.ziel,
            a.buendel,
            Path(a.nach).expanduser().resolve() if a.nach else None,
        )
    except BackupError as e:
        print(f"Fehler: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
