"""Harness follow-ups. These tests send no network request and need no key."""

import importlib.util
import json
from decimal import Decimal
from pathlib import Path

from raee_reverse.live_routing import (
    ChatTransport,
    SpendGuard,
    load_live_profiles,
    load_tasks,
    resolve_plan,
    scaled_read_timeout,
)
from raee_reverse.routing_compare import run_policy

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "docs" / "a18" / "live" / "run_2026-12-04"
FAKE_KEY = "sk-cp-FAKEKEYFORTESTSONLY"


def _runner():
    path = REPO / "tools" / "run_live_routing.py"
    spec = importlib.util.spec_from_file_location("run_live_routing_followup", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Resp:
    def __init__(self, status, body=None, text=""):
        self.status_code = status
        self._body = body
        self.text = text or json.dumps(body or {})

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


class FakeSession:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        self.timeouts = []

    def post(self, url, headers=None, json=None, timeout=None):
        self.calls += 1
        self.timeouts.append(timeout)
        item = self.replies.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def _profiles():
    return load_live_profiles(REPO / "config/live/minimax_cn_profiles.json", REPO / "config/live/minimax_cn_prices.json")


def test_frozen_variant_dry_runs_match_the_recorded_plans(capsys):
    runner = _runner()
    for variant in ("larger-cap-zlib", "repeats-length-subset", "lua-base64-tasks"):
        assert runner.main(["unused.json", "--variant", variant, "--dry-run"]) == 0
        printed = capsys.readouterr().out
        recorded = (RUN / f"{variant}.dry-run.json").read_text(encoding="utf-8")
        assert printed == recorded
        assert json.loads(printed)["savings_percent"] is None
        assert json.loads(printed)["stable_improvement"] is False


def test_default_timeouts_stay_closed_and_scale_is_opt_in():
    default = resolve_plan(["unused.json"], REPO)
    assert default.closed_default is True
    assert (default.connect_timeout, default.read_timeout, default.retries) == (10.0, 150.0, 3)
    assert default.missing_tier_fallback is None
    assert default.read_timeout_mode == "default"
    scaled = resolve_plan(["unused.json", "--max-completion-tokens", "16000", "--read-timeout", "scale"], REPO)
    assert scaled.closed_default is False
    assert scaled.read_timeout == scaled_read_timeout(16000) == 400.0
    assert scaled.read_timeout_mode == "scale"
    explicit = resolve_plan(["unused.json", "--read-timeout", "240", "--retries", "1", "--connect-timeout", "5"], REPO)
    assert (explicit.connect_timeout, explicit.read_timeout, explicit.retries) == (5.0, 240.0, 1)
    try:
        resolve_plan(["unused.json", "--variant", "larger-cap-zlib", "--read-timeout", "scale"], REPO)
    except SystemExit as exc:
        assert "measurement overrides" in str(exc)
    else:
        raise AssertionError("frozen variant accepted a timeout override")


def test_failed_attempts_record_error_class_elapsed_time_and_unknown_cost():
    session = FakeSession([TimeoutError("slow"), TimeoutError("slow")])
    guard = SpendGuard(Decimal("100"))
    transport = ChatTransport(
        endpoint="https://example.invalid/v1/chat/completions",
        api_key=FAKE_KEY,
        session=session,
        guard=guard,
        retries=1,
        sleep=lambda _seconds: None,
    )
    try:
        transport.call(profile={"model": "MiniMax-M3", "tier": "T3", "price_status": "known", "price": {}}, prompt="p", task_id="counter-adler-sum1-zero")
    except RuntimeError as exc:
        assert str(exc).count("TimeoutError") == 2
        assert FAKE_KEY not in str(exc)
        attempts = exc.failed_attempts
    else:
        raise AssertionError("expected failure")
    assert len(attempts) == 2
    assert attempts[0]["error_class"] == "TimeoutError"
    assert attempts[0]["elapsed_seconds"] >= 0
    assert attempts[0]["cost_status"] == "unknown"
    assert attempts[0]["input_tokens"] is None and attempts[0]["output_tokens"] is None
    assert transport.failed_attempts == attempts
    assert transport.log == []
    task = load_tasks(REPO / "docs/a18/live/tasks_2026-11-28.json")[0]
    task["task_type"] = "locate"
    task["max_upgrades"] = 0
    session = FakeSession([TimeoutError("slow")])
    transport = ChatTransport(
        endpoint="https://example.invalid/v1/chat/completions",
        api_key=FAKE_KEY,
        session=session,
        guard=SpendGuard(Decimal("100")),
        retries=0,
        sleep=lambda _seconds: None,
    )
    report = run_policy("fixed_economy", [task], _profiles(), transport)
    call = report["rows"][0]["calls"][0]
    assert call["cost_status"] == "unknown" and call["cost"] is None
    assert call["failed_attempts"][0]["error_class"] == "TimeoutError"
    assert report["savings_percent"] is None
    assert report["total_cost"]["status"] == "unknown"


def test_missing_tier_fallback_is_off_by_default_and_labeled_when_on():
    tasks = load_tasks(REPO / "docs/a18/live/tasks_lua_base64_2026-12-04.json")
    explain = next(task for task in tasks if task["task_id"] == "base64-explain-encode-hi")
    explain["max_upgrades"] = 0

    class Counting:
        live = False

        def __init__(self):
            self.tiers = []

        def call(self, *, profile, prompt, task_id):
            self.tiers.append(profile["tier"])
            return {
                "text": json.dumps({"answer": "aGk=", "evidence_refs": ["tables.c:4"]}),
                "input_tokens": 1,
                "output_tokens": 1,
                "other_billed_tokens": 0,
                "latency_seconds": 0.01,
            }

    profiles = _profiles()
    silent = Counting()
    report = run_policy("fixed_by_task_type", [explain], profiles, silent)
    assert silent.tiers == []
    assert report["rows"][0]["finished"] is False
    assert report["rows"][0]["reason"] == "no available profile for the chosen tier"
    assert "tier_fallback" not in report["rows"][0]
    assert report["savings_percent"] is None

    opted = Counting()
    report = run_policy("fixed_by_task_type", [explain], profiles, opted, missing_tier_fallback="T3")
    assert opted.tiers == ["T3"]
    assert report["rows"][0]["correct"] is True
    assert report["rows"][0]["tier_fallback"] == {"requested_tier": "T2", "used_tier": "T3"}
    assert report["savings_percent"] is None
    assert report.get("stable_improvement") is not True
