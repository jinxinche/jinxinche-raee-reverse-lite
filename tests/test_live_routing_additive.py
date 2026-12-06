"""Additive routing fields. These tests send no network request and need no key."""

import json
from decimal import Decimal
from pathlib import Path

from raee_reverse.live_routing import failed_attempt_retries_total, load_live_profiles, load_tasks, resolve_plan
from raee_reverse.routing_compare import known_cost_lower_bound, measured_cost_ratio, run_policy

REPO = Path(__file__).resolve().parents[1]


def _profiles():
    return load_live_profiles(REPO / "config/live/minimax_cn_profiles.json", REPO / "config/live/minimax_cn_prices.json")


class LengthSession:
    def __init__(self, finish_reason):
        self.finish_reason = finish_reason

    def call(self, *, profile, prompt, task_id):
        return {
            "text": json.dumps({"answer": "65521", "evidence_refs": ["adler32.c:10"]}),
            "input_tokens": 10,
            "output_tokens": 4,
            "other_billed_tokens": 0,
            "latency_seconds": 0.2,
            "finish_reason": self.finish_reason,
        }


def _locate():
    task = load_tasks(REPO / "docs/a18/live/tasks_2026-11-28.json")[0]
    task["max_upgrades"] = 0
    return task


def test_finish_reason_is_recorded_and_length_scoring_stays_off_by_default():
    task = _locate()
    report = run_policy("fixed_economy", [task], _profiles(), LengthSession("length"))
    call = report["rows"][0]["calls"][0]
    assert call["finish_reason"] == "length"
    assert report["rows"][0]["correct"] is True
    assert report["rows"][0]["finished"] is True
    assert "length_scored_unfinished" not in report["rows"][0]
    assert report["length_truncated_calls"] == 1
    assert report["savings_percent"] is None
    stopped = run_policy("fixed_economy", [_locate()], _profiles(), LengthSession("stop"))
    assert stopped["length_truncated_calls"] == 0
    assert stopped["rows"][0]["calls"][0]["finish_reason"] == "stop"


def test_length_as_unfinished_is_opt_in_and_variants_refuse_it():
    report = run_policy("fixed_economy", [_locate()], _profiles(), LengthSession("length"), length_as_unfinished=True)
    row = report["rows"][0]
    assert row["finished"] is False and row["correct"] is False
    assert row["reason"] == "finish_reason length"
    assert row["length_scored_unfinished"] is True
    assert report["length_truncated_calls"] == 1
    assert report["savings_percent"] is None
    assert report.get("stable_improvement") is not True
    default = resolve_plan(["unused.json"], REPO)
    assert default.length_as_unfinished is False and default.closed_default is True
    try:
        resolve_plan(["unused.json", "--variant", "larger-cap-zlib", "--length-as-unfinished"], REPO)
    except SystemExit as exc:
        assert "measurement overrides" in str(exc)
    else:
        raise AssertionError("frozen variant accepted --length-as-unfinished")


def test_retries_including_failed_adds_retries_without_changing_retries_total():
    attempts = [
        {"attempt": 1},
        {"attempt": 2},
        {"attempt": 3},
        {"attempt": 4},
        {"attempt": 1},
        {"attempt": 2},
    ]
    failed = failed_attempt_retries_total(attempts)
    assert failed == 4
    retries_total = 1
    assert retries_total + failed == 5


def test_known_cost_lower_bound_does_not_replace_an_unknown_total_or_make_a_ratio():
    calls = [
        {"cost_status": "known", "cost": "1.25", "finish_reason": "stop"},
        {"cost_status": "unknown", "cost": None, "finish_reason": "length"},
    ]
    from raee_reverse.routing_compare import _sum_cost

    total = _sum_cost(calls)
    lower = known_cost_lower_bound(calls)
    assert total == {"status": "unknown", "amount": None}
    assert lower["status"] == "known_lower_bound"
    assert lower["amount"] == "1.25"
    assert lower["unknown_cost_calls"] == 1
    left = {"total_cost": total, "known_cost_lower_bound": {"amount": lower["amount"]}, "savings_percent": None}
    right = {"total_cost": {"status": "known", "amount": "2"}, "savings_percent": None}
    assert measured_cost_ratio(left, right) is None
