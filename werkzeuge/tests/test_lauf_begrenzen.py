"""Tests for the limits of model test runs, with a fake agent instead of a model."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lauf_begrenzen import Budget, Limits, run  # noqa: E402

TOOL = Path(__file__).resolve().parents[1] / "lauf_begrenzen.py"


def step(cost=0.001, reason="tool-calls"):
    return {"type": "step_finish", "part": {"cost": cost, "reason": reason}}


def call(command, status="completed"):
    return {"type": "tool_use", "part": {"tool": "shell", "state": {"status": status, "input": {"command": command}}}}


def agent(events, then="pass"):
    lines = "\n".join(json.dumps(e) for e in events)
    return [sys.executable, "-c", f"import time\nprint({lines!r}, flush=True)\n{then}"]


ENDLESS = "time.sleep(60)"


def said(number, *blocks):
    return {"type": "assistant", "message": {"id": f"m{number}", "content": list(blocks)}}


def use(command):
    return {"type": "tool_use", "name": "Bash", "input": {"command": command}}


def answer(failed):
    return {"type": "user", "message": {"content": [{"type": "tool_result", "is_error": failed}]}}


@pytest.mark.parametrize("events, expected", [
    ([said(n, use("ls")) for n in range(6)], "6-mal gleich"),
    ([e for n in range(8) for e in (said(n, use(str(n))), answer(True))], "8 Fehler in Folge"),
    ([said(n, use(str(n))) for n in range(51)], "Schrittgrenze"),
    ([{"type": "result", "subtype": "error_max_budget_usd", "total_cost_usd": 0.31}], "Kostengrenze"),
])
def test_stops_claude_code(tmp_path, events, expected):
    assert expected in run(agent(events, ENDLESS), tmp_path / "a.jsonl", Limits(seconds=30))[1]


def test_useful_claude_run_passes(tmp_path):
    # text and tool call of one message arrive as two events, the prompt is plain text
    events = [{"type": "user", "message": {"content": "Hallo"}}]
    events += [e for n in range(20) for e in (said(n, {"type": "text"}), said(n, use(str(n))), answer(n % 3 == 0))]
    events += [{"type": "result", "subtype": "success", "total_cost_usd": 0.52}]
    watch, reason, code = run(agent(events), tmp_path / "a.jsonl", Limits(cost=1))
    assert (reason, code, watch.steps, watch.cost) == ("", 0, 20, 0.52)


@pytest.mark.parametrize("events, expected", [
    ([e for _ in range(6) for e in (call("ls"), step())], "6-mal gleich"),
    # loop over two alternating calls, seen with Qwen 3.5 9B
    ([e for _ in range(6) for e in (call("a"), step(), call("b"), step())], "6-mal gleich"),
    ([call(str(n), "error") for n in range(8)], "8 Fehler in Folge"),
    ([e for n in range(50) for e in (call(str(n)), step())], "Schrittgrenze"),
    ([step(0.2), step(0.2)], "Kostengrenze"),
    ([step(None)], "keine Kostenangabe"),
    ([step(0)], "keine Kostenangabe"),
])
def test_stops_while_agent_is_still_running(tmp_path, events, expected):
    watch, reason, code = run(agent(events, ENDLESS), tmp_path / "a.jsonl", Limits(seconds=30))
    assert expected in reason and code != 0
    assert "ABGEBROCHEN" in (tmp_path / "a.err").read_text()


def test_unknown_log_is_no_passed_run(tmp_path):
    other = [{"type": "something_new", "n": n} for n in range(50)]
    assert "nicht lesbar" in run(agent(other, ENDLESS), tmp_path / "a.jsonl", Limits(seconds=30))[1]
    assert "nicht lesbar" in run(agent(other[:3]), tmp_path / "b.jsonl", Limits())[1]


def test_stops_silent_agent(tmp_path):
    assert "Zeitgrenze" in run(agent([], ENDLESS), tmp_path / "a.jsonl", Limits(seconds=0.5))[1]


def test_useful_run_passes(tmp_path):
    events = [e for n in range(33) for e in (call(str(n % 12)), step())] + [step(reason="stop")]
    watch, reason, code = run(agent(events), tmp_path / "a.jsonl", Limits())
    assert (reason, code, watch.steps) == ("", 0, 34)


def test_local_model_needs_no_cost(tmp_path):
    assert run(agent([step(0)]), tmp_path / "a.jsonl", Limits(free=True))[1] == ""


def test_stop_ends_child_processes(tmp_path):
    mark = tmp_path / "mark"
    child = f"import time,pathlib; time.sleep(2); pathlib.Path({str(mark)!r}).touch()"
    then = f"import subprocess,sys\nsubprocess.Popen([sys.executable, '-c', {child!r}])\nprint({json.dumps(step(1))!r}, flush=True)\n{ENDLESS}"
    assert run(agent([], then), tmp_path / "a.jsonl", Limits())[1]
    subprocess.run([sys.executable, "-c", "import time; time.sleep(2.5)"])
    assert not mark.exists()


def test_budget_counts_reservations(tmp_path):
    budget = Budget(tmp_path / "kasse.json", 1.0)
    assert [budget.reserve(str(n), 0.3) for n in range(4)] == [True, True, True, False]
    budget.settle("0", 0.05)
    assert budget.reserve("4", 0.3)


def test_command_line(tmp_path):
    def start(events, budget):
        return subprocess.run([sys.executable, str(TOOL), "--kasse", str(tmp_path / "k.json"), "--budget", budget,
                               "--ausgabe", str(tmp_path / "a.jsonl"), "--", *agent(events)], capture_output=True, text=True)
    assert start([step(0.1, "stop")], "0.35").returncode == 0
    refused = start([step(0.1, "stop")], "0.35")
    assert refused.returncode == 4 and "NICHT GESTARTET" in refused.stdout
    assert start([call("x")] * 6, "1").returncode == 3
