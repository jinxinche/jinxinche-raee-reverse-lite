"""Opt-in run diagnostics. These tests send no network request and need no key."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path

from raee_reverse.live_routing import clock_diagnostics, clock_snapshot, copy_abort_reasons, resolve_plan

REPO = Path(__file__).resolve().parents[1]
RESULT = REPO / "docs" / "a18" / "live" / "run_2026-12-11" / "harness_rerun.json"
GOAL_COMMAND = [
    "unused.json",
    "--tasks", "docs/a18/live/tasks_2026-11-28.json",
    "--max-completion-tokens", "16000",
    "--read-timeout", "scale",
    "--connect-timeout", "10",
    "--retries", "3",
    "--missing-tier-fallback", "T1",
    "--length-as-unfinished",
    "--spend-cap-cny", "12",
    "--deadline-minutes", "90",
    "--key-env", "MINIMAX_API_KEY",
]


def _runner():
    spec = importlib.util.spec_from_file_location("run_live_routing_diagnostics", REPO / "tools" / "run_live_routing.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_diagnostics_are_off_by_default_and_dry_runs_are_unchanged(capsys):
    assert resolve_plan(["unused.json"], REPO).record_run_diagnostics is False
    assert resolve_plan(["unused.json"], REPO).closed_default is True
    assert resolve_plan(GOAL_COMMAND, REPO).record_run_diagnostics is False
    runner = _runner()
    assert runner.main(GOAL_COMMAND + ["--dry-run"]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert "record_run_diagnostics" not in printed


def test_diagnostics_flag_is_opt_in_and_variants_refuse_it(capsys):
    plan = resolve_plan(GOAL_COMMAND + ["--record-run-diagnostics"], REPO)
    assert plan.record_run_diagnostics is True
    assert plan.closed_default is False
    runner = _runner()
    assert runner.main(GOAL_COMMAND + ["--record-run-diagnostics", "--dry-run"]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed["record_run_diagnostics"] is True
    assert printed["executed"] is False and printed["model_calls"] == 0
    assert printed["savings_percent"] is None and printed["stable_improvement"] is False
    try:
        resolve_plan(["unused.json", "--variant", "larger-cap-zlib", "--record-run-diagnostics"], REPO)
    except SystemExit as exc:
        assert "measurement overrides" in str(exc)
    else:
        raise AssertionError("frozen variant accepted --record-run-diagnostics")
    assert not (REPO / "unused.json").exists()


def test_clock_diagnostics_report_each_clock_without_a_verdict():
    start = {"wall": 1000.0, "monotonic": 50.0, "boottime": 80.0}
    end = {"wall": 28473.0, "monotonic": 1250.0, "boottime": 28753.0}
    diag = clock_diagnostics(start, end)
    assert diag["wall_elapsed_seconds"] == 27473.0
    assert diag["monotonic_elapsed_seconds"] == 1200.0
    assert diag["boottime_elapsed_seconds"] == 28673.0
    assert diag["boottime_minus_monotonic_seconds"] == 27473.0
    assert diag["wall_minus_boottime_seconds"] == -1200.0
    missing = clock_diagnostics({"wall": 0.0, "monotonic": 0.0, "boottime": None}, {"wall": 5.0, "monotonic": 4.0, "boottime": None})
    assert missing["boottime_elapsed_seconds"] is None
    snap = clock_snapshot()
    assert set(snap) == {"wall", "monotonic", "boottime"}
    assert snap["boottime"] is None or snap["boottime"] >= snap["monotonic"] - 0.01


def _unfinished_rows(policies):
    return {
        (policy, row["task_id"]): row
        for policy, value in policies.items()
        for row in value["rows"]
        if not row["finished"]
    }


def _aborted_fixture():
    """Three deadline-aborted rows, matching the shape of the 2026-12-11 record."""
    def aborted(task_id, earlier=None):
        calls = []
        if earlier is not None:
            calls.append(earlier)
        calls.append({
            "finish_reason": None,
            "error": "TransportFailure: aborted before request: wall-clock deadline reached",
        })
        return {
            "task_id": task_id,
            "finished": False,
            "correct": False,
            "reason": "",
            "calls": calls,
        }

    length_then_abort = aborted(
        "counter-adler-sum1-zero",
        {"finish_reason": "length", "error": None},
    )
    return {
        "savings_percent": None,
        "stable_improvement": False,
        "policies": {
            "fixed_economy": {"rows": [
                length_then_abort,
                aborted("counter-crc-linearity"),
                {"task_id": "explain-adler-wikipedia", "finished": True, "correct": True, "reason": "", "calls": [{"finish_reason": "stop", "error": None}]},
            ]},
            "auto_routing_plus_context_optimization": {"rows": [
                aborted("counter-crc-linearity"),
                {"task_id": "counter-adler-sum1-zero", "finished": False, "correct": False, "reason": "finish_reason length", "length_scored_unfinished": True, "calls": [{"finish_reason": "length", "error": None}]},
            ]},
        },
    }


def _assert_abort_copy(record):
    before = copy.deepcopy(record["policies"])
    policies = copy.deepcopy(record["policies"])
    changed = copy_abort_reasons(policies)
    assert changed == 3
    rows = _unfinished_rows(policies)
    aborted = [
        ("fixed_economy", "counter-adler-sum1-zero"),
        ("fixed_economy", "counter-crc-linearity"),
        ("auto_routing_plus_context_optimization", "counter-crc-linearity"),
    ]
    for key in aborted:
        row = rows[key]
        assert row["reason"] == "aborted before request: wall-clock deadline reached"
        assert row["abort_reason"] == row["reason"]
    old = _unfinished_rows(before)
    for key, row in rows.items():
        assert row["finished"] == old[key]["finished"]
        assert row["correct"] == old[key]["correct"]
        assert row.get("length_scored_unfinished") == old[key].get("length_scored_unfinished")
        if key not in aborted:
            assert row["reason"] == old[key]["reason"]
    economy = rows[("fixed_economy", "counter-adler-sum1-zero")]
    assert economy["calls"][0]["finish_reason"] == "length"
    assert "length_scored_unfinished" not in economy
    assert record["savings_percent"] is None and record["stable_improvement"] is False


def test_abort_reason_is_copied_onto_the_recorded_rows_without_rescoring():
    _assert_abort_copy(_aborted_fixture())
    if not RESULT.exists():
        return
    record = json.loads(RESULT.read_text(encoding="utf-8"))
    _assert_abort_copy(record)

def test_abort_reason_copy_leaves_rows_that_already_have_a_reason():
    policies = {
        "p": {"rows": [
            {"reason": "finish_reason length", "calls": [{"error": "TransportFailure: aborted before request: wall-clock deadline reached"}]},
            {"reason": "", "calls": [{"error": "TransportFailure: ReadTimeout"}]},
            {"reason": "", "calls": []},
        ]},
        "q": {"repeats": [{"rows": [
            {"reason": "", "calls": [{"error": None}, {"error": "TransportFailure: aborted before request: spend cap reached (12 >= 12)"}]},
        ]}]},
    }
    assert copy_abort_reasons(policies) == 1
    assert policies["p"]["rows"][0]["reason"] == "finish_reason length"
    assert "abort_reason" not in policies["p"]["rows"][0]
    assert policies["p"]["rows"][1]["reason"] == ""
    assert policies["q"]["repeats"][0]["rows"][0]["reason"] == "aborted before request: spend cap reached (12 >= 12)"


PARTIAL_SHA256 = "3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c"


def test_partial_paid_record_bytes_and_incomplete_flags():
    assert RESULT.is_file()
    assert hashlib.sha256(RESULT.read_bytes()).hexdigest() == PARTIAL_SHA256
    record = json.loads(RESULT.read_text(encoding="utf-8"))
    assert record["executed"] is True
    assert record["completed"] is False
    assert record["guard_tripped"] == "wall-clock deadline reached"
    assert record["wall_seconds"] == 27473.58597946167
    assert record["savings_percent"] is None
    assert record["stable_improvement"] is False
    assert "clock_diagnostics" not in record
    assert "abort_reason_rows_copied" not in record
