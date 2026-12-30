# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run an agent for a model test and stop it before it runs in circles.

Usage: uv run werkzeuge/lauf_begrenzen.py --kasse <datei> --budget <USD> --ausgabe <datei> [Grenzen] -- opencode run "..." --format json

Reads the JSON events of OpenCode or Claude Code (--output-format stream-json --verbose)
while the agent runs. Stops at the first limit:
same tool call too often, too many errors in a row, too many steps, cost, time,
a step without cost information, or a log in which no step is found: a limit that
cannot see must not look like a passed run.

The budget covers all runs that share the same --kasse file. Each run reserves its
full cost limit before it starts, so parallel runs cannot exceed the budget together.
Only the step in progress can go beyond a limit, because its cost is known afterwards.

Claude Code reports its cost only at the end. Pass it --max-budget-usd as well, with the
same amount as --kosten. All other limits work while it runs.

Exit codes: 0 finished, 1 agent failed, 3 stopped at a limit, 4 not started (budget).
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import signal
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


UNREADABLE = "Protokoll nicht lesbar, kein Schritt gefunden, die Grenzen wären wirkungslos"
BLIND_LINES = 40  # start-up events before the first step, Claude Code sends a few


@dataclass
class Limits:
    # measured 30.12.2026: useful runs had at most 3 equal calls, 4 errors, 34 steps, 0.17 USD
    cost: float = 0.30
    steps: int = 50
    repeats: int = 6
    errors: int = 8
    seconds: float = 600
    free: bool = False  # local model, no cost information expected


@dataclass
class Watch:
    limits: Limits
    cost: float = 0.0
    steps: int = 0
    errors: int = 0
    calls: Counter = field(default_factory=Counter)
    messages: set = field(default_factory=set)
    lines: int = 0

    def feed(self, line: str) -> str:
        """Take one output line, return the reason to stop or an empty string."""
        self.lines += bool(line.strip())
        reason = self._event(line)
        return reason or (UNREADABLE if self.lines > BLIND_LINES and not self.steps else "")

    def _event(self, line: str) -> str:
        try:
            event = json.loads(line)
        except ValueError:
            return ""
        if isinstance(event, dict) and event.get("type") in ("assistant", "user", "result"):
            return self._claude(event)
        part = event.get("part") if isinstance(event, dict) else None
        if not isinstance(part, dict):
            return ""
        if event.get("type") == "step_finish":
            self.steps += 1
            self.cost += part.get("cost") or 0
            if not self.limits.free and not part.get("cost"):
                return "keine Kostenangabe im Protokoll, die Kostengrenze wäre wirkungslos"
            if self.cost >= self.limits.cost:
                return self._cost_reason()
            if self.steps >= self.limits.steps and part.get("reason") != "stop":
                return f"Schrittgrenze {self.limits.steps} erreicht"
        elif event.get("type") == "tool_use":
            state = part.get("state") or {}
            return self._call(part.get("tool"), state.get("input")) or self._result(state.get("status") == "error")
        return ""

    def _claude(self, event: dict) -> str:
        if event["type"] == "result":
            self.cost = event.get("total_cost_usd") or 0  # with --resume: the whole session so far
            return self._cost_reason() if "budget" in str(event.get("subtype")) else ""
        message = event.get("message") or {}
        content = message.get("content")
        blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
        reason = ""
        for block in blocks:
            if block.get("type") == "tool_use":
                reason = reason or self._call(block.get("name"), block.get("input"))
            elif block.get("type") == "tool_result":
                reason = reason or self._result(bool(block.get("is_error")))
        if event["type"] == "assistant" and message.get("id") not in self.messages:
            self.messages.add(message.get("id"))  # one message arrives in several events
            self.steps += 1
            if self.steps > self.limits.steps:
                reason = reason or f"Schrittgrenze {self.limits.steps} erreicht"
        return reason

    def _cost_reason(self) -> str:
        return f"Kostengrenze {self.limits.cost:.2f} $ erreicht"

    def _call(self, tool: str, given: object) -> str:
        call = json.dumps([tool, given], sort_keys=True)
        self.calls[call] += 1
        if self.calls[call] >= self.limits.repeats:
            return f"dreht sich im Kreis: {tool} {self.limits.repeats}-mal gleich aufgerufen"
        return ""

    def _result(self, failed: bool) -> str:
        self.errors = self.errors + 1 if failed else 0
        return f"dreht sich im Kreis: {self.limits.errors} Fehler in Folge" if self.errors >= self.limits.errors else ""


class Budget:
    """Shared budget in a JSON file. An unfinished run keeps its full reservation."""

    def __init__(self, path: Path, total: float):
        self.path, self.total = path, total

    def _change(self, name: str, amount: float, check: bool) -> bool:
        with open(self.path, "a+", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            runs = json.loads(f.read() or "{}")
            if check and sum(runs.values()) + amount > self.total + 1e-9:
                return False
            runs[name] = amount
            f.seek(0)
            f.truncate()
            json.dump(runs, f, indent=1)
            return True

    def reserve(self, name: str, amount: float) -> bool:
        return self._change(name, amount, True)

    def settle(self, name: str, cost: float) -> None:
        self._change(name, cost, False)


def end_group(process: subprocess.Popen) -> None:
    """Stop the agent and everything it started, also children that outlive it."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(process.pid, sig)
        except (ProcessLookupError, PermissionError):
            return  # macOS reports PermissionError for a group that has only just ended
        try:
            process.wait(5)
        except subprocess.TimeoutExpired:
            pass


def run(command: list[str], output: Path, limits: Limits, **options) -> tuple[Watch, str, int]:
    """Run the command, write its output to a file, return counters, stop reason and exit code."""
    watch, reason, rest = Watch(limits), "", ""
    start = time.monotonic()
    with open(output, "w", encoding="utf-8") as out, open(output.with_suffix(".err"), "w", encoding="utf-8") as err:
        process = subprocess.Popen(command, stdout=out, stderr=err, stdin=subprocess.DEVNULL, start_new_session=True, **options)
        try:
            with open(output, encoding="utf-8", errors="replace") as reader:
                while True:
                    ended = process.poll() is not None
                    rest += reader.read()
                    *lines, rest = rest.split("\n")
                    for line in lines:
                        found = watch.feed(line)  # keeps counting after a stop, the cost must be complete
                        reason = reason or found
                    if not reason and not ended and time.monotonic() - start > limits.seconds:
                        reason = f"Zeitgrenze {limits.seconds:.0f} s erreicht"
                    if ended or reason:
                        break
                    time.sleep(0.2)
                end_group(process)
                for line in (rest + reader.read()).split("\n"):  # steps finished while stopping
                    watch.feed(line)
        finally:
            end_group(process)
    if not reason and not watch.steps and process.returncode == 0:
        reason = UNREADABLE
    if reason:
        with open(output.with_suffix(".err"), "a", encoding="utf-8") as err:
            err.write(f"\nABGEBROCHEN: {reason}\n")
    return watch, reason, process.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Agentenlauf mit Grenzen starten")
    parser.add_argument("--kasse", type=Path, required=True, help="gemeinsame Datei für alle Läufe einer Runde")
    parser.add_argument("--budget", type=float, required=True, help="USD für alle Läufe zusammen")
    parser.add_argument("--ausgabe", type=Path, required=True)
    parser.add_argument("--kosten", type=float, default=Limits.cost, help="USD je Lauf")
    parser.add_argument("--schritte", type=int, default=Limits.steps)
    parser.add_argument("--wiederholungen", type=int, default=Limits.repeats)
    parser.add_argument("--fehler", type=int, default=Limits.errors)
    parser.add_argument("--sekunden", type=float, default=Limits.seconds)
    parser.add_argument("--kostenlos", action="store_true", help="lokales Modell ohne Kostenangabe")
    parser.add_argument("befehl", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.befehl[1:] if args.befehl[:1] == ["--"] else args.befehl
    if not command:
        parser.error("Befehl fehlt, nach -- angeben")
    limits = Limits(args.kosten, args.schritte, args.wiederholungen, args.fehler, args.sekunden, args.kostenlos)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # runs the cleanup in run()

    budget, name = Budget(args.kasse, args.budget), f"{args.ausgabe.stem}-{os.getpid()}-{time.time_ns()}"
    if not budget.reserve(name, 0 if limits.free else limits.cost):
        print(f"NICHT GESTARTET: Das Budget von {args.budget:.2f} $ reicht nicht für einen weiteren Lauf.")
        return 4
    watch, reason, code = run(command, args.ausgabe, limits)
    budget.settle(name, watch.cost)
    print(f"{'ABGEBROCHEN: ' + reason if reason else 'beendet'}; {watch.steps} Schritte, {watch.cost:.3f} $")
    return 3 if reason else 1 if code else 0


if __name__ == "__main__":
    raise SystemExit(main())
