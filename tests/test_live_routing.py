"""Live routing support. These tests send no network request and need no key."""

import hashlib
import json
import re
import subprocess
import sys
import zlib
from decimal import Decimal
from pathlib import Path

from raee_reverse.live_routing import (
    ChatTransport,
    SpendGuard,
    clean_text,
    load_live_profiles,
    load_tasks,
    make_oracle,
    redact,
)
from raee_reverse.routing_compare import run_policy

REPO = Path(__file__).resolve().parents[1]
TASKS = REPO / "docs" / "a18" / "live" / "tasks_2026-11-28.json"
SPEC = REPO / "docs" / "a18" / "live" / "SPEC.md"
FAKE_KEY = "sk-cp-FAKEKEYFORTESTSONLY"


class Resp:
    def __init__(self, status, body=None, text=""):
        self.status_code = status
        self._body = body
        self.text = text or json.dumps(body or {})

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


def ok_body(text, prompt=100, cached=40, completion=20):
    return {
        "id": "req-1",
        "choices": [{"finish_reason": "stop", "message": {"content": text}}],
        "usage": {
            "prompt_tokens": prompt,
            "completion_tokens": completion,
            "completion_tokens_details": {"reasoning_tokens": 5},
            "prompt_tokens_details": {"cached_tokens": cached},
        },
    }


class FakeSession:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0

    def post(self, url, headers=None, json=None, timeout=None):
        self.calls += 1
        item = self.replies.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def _profiles():
    return load_live_profiles(REPO / "config/live/minimax_cn_profiles.json", REPO / "config/live/minimax_cn_prices.json")


def _transport(replies, **kw):
    guard = SpendGuard(Decimal("100"))
    return ChatTransport(endpoint="https://example.invalid/v1/chat/completions", api_key=FAKE_KEY, session=FakeSession(replies), guard=guard, sleep=lambda s: None, **kw), guard


def test_task_set_is_frozen_and_regenerates_from_the_pinned_tarball(tmp_path):
    digest = hashlib.sha256(TASKS.read_bytes()).hexdigest()
    assert digest in SPEC.read_text(encoding="utf-8")
    out = tmp_path / "tasks.json"
    subprocess.run([sys.executable, str(REPO / "tools/build_live_routing_tasks.py"), str(out)], check=True, capture_output=True)
    assert out.read_bytes() == TASKS.read_bytes()


def test_task_set_covers_five_types_with_four_tasks_each():
    data = json.loads(TASKS.read_text(encoding="utf-8"))
    kinds = [t["task_type"] for t in data["tasks"]]
    assert {k: kinds.count(k) for k in set(kinds)} == {"locate": 4, "structure": 4, "explain": 4, "conflict": 4, "counterexample": 4}
    for task in data["tasks"]:
        assert "answer" not in task and "expected" not in task["context"]


def test_oracles_accept_the_truth_and_reject_wrong_answers():
    assert make_oracle({"kind": "int", "value": 65521, "base": 10})("65521")
    assert not make_oracle({"kind": "int", "value": 65521, "base": 10})("65536")
    adler = zlib.adler32(b"Wikipedia")
    check = make_oracle({"kind": "int", "value": adler, "base": 16})
    assert check("0x11E60398") and check("11e60398") and not check("11e60399")
    assert make_oracle({"kind": "set", "value": ["A", "D"]})("d, a")
    assert not make_oracle({"kind": "set", "value": ["A", "D"]})("A")
    assert make_oracle({"kind": "adler_high_lt_low"})("ff" * 23)
    assert not make_oracle({"kind": "adler_high_lt_low"})("00")
    assert make_oracle({"kind": "adler_collision3"})("000200,010001")
    assert not make_oracle({"kind": "adler_collision3"})("000200,000200")
    zero = bytes([255] * 256 + [240])
    assert make_oracle({"kind": "adler_sum1_zero", "max_bytes": 300})(zero.hex())
    assert not make_oracle({"kind": "adler_sum1_zero", "max_bytes": 300})("ff")
    assert make_oracle({"kind": "crc_nonlinear"})("00,00")
    assert not make_oracle({"kind": "crc_nonlinear"})("00,0000")


def test_every_frozen_expected_answer_passes_its_own_oracle_for_int_and_set_kinds():
    data = json.loads(TASKS.read_text(encoding="utf-8"))
    for task in data["tasks"]:
        spec = task["oracle"]
        if spec["kind"] == "int":
            text = format(spec["value"], "x") if spec["base"] == 16 else str(spec["value"])
            assert make_oracle(spec)(text), task["task_id"]
        if spec["kind"] == "set":
            assert make_oracle(spec)(",".join(spec["value"])), task["task_id"]


def test_clean_text_strips_think_fences_and_non_string_answers():
    assert json.loads(clean_text('<think>x</think>\n```json\n{"answer": "1", "evidence_refs": ["a"]}\n```'))["answer"] == "1"
    assert json.loads(clean_text('{"answer": 14, "evidence_refs": ["a"]}'))["answer"] == "14"
    assert clean_text("no json here") == "no json here"


def test_transport_counts_cached_tokens_as_other_and_prices_in_cny():
    transport, guard = _transport([Resp(200, ok_body('{"answer":"1","evidence_refs":["x"]}'))])
    profile = _profiles()[0]
    result = transport.call(profile=profile, prompt="p", task_id="t")
    assert (result["input_tokens"], result["other_billed_tokens"], result["output_tokens"]) == (60, 40, 20)
    expected = (Decimal(60) * Decimal("1.00") + Decimal(20) * Decimal("4.00") + Decimal(40) * Decimal("0.10")) / Decimal(1_000_000)
    assert guard.spent == expected
    assert profile["price"]["currency"] == "CNY"


def test_transport_retries_then_succeeds_and_keeps_failed_attempts_out_of_usage():
    transport, _ = _transport([TimeoutError("slow"), Resp(429, text="rate"), Resp(200, ok_body("{}"))])
    result = transport.call(profile=_profiles()[0], prompt="p", task_id="t")
    assert result["retries"] == 2
    assert transport.session.calls == 3


def test_auth_failure_is_not_retried_and_the_key_never_appears_in_the_error():
    transport, _ = _transport([Resp(401, text=f"bad key {FAKE_KEY}")])
    try:
        transport.call(profile=_profiles()[0], prompt="p", task_id="t")
    except RuntimeError as exc:
        assert FAKE_KEY not in str(exc)
        assert "401" in str(exc)
    else:
        raise AssertionError("expected failure")
    assert transport.session.calls == 1


def test_retries_are_bounded_and_the_guard_stops_calls():
    transport, _ = _transport([TimeoutError("x")] * 4, retries=3)
    try:
        transport.call(profile=_profiles()[0], prompt="p", task_id="t")
    except RuntimeError as exc:
        assert str(exc).count("TimeoutError") == 4
    guard = SpendGuard(Decimal("0"))
    stopped = ChatTransport(endpoint="x", api_key=FAKE_KEY, session=FakeSession([]), guard=guard, sleep=lambda s: None)
    try:
        stopped.call(profile=_profiles()[0], prompt="p", task_id="t")
    except RuntimeError as exc:
        assert "spend cap" in str(exc)
    assert stopped.session.calls == 0


def test_redact_removes_the_key():
    assert FAKE_KEY not in redact(f"x {FAKE_KEY} y", [FAKE_KEY])


def test_harness_over_the_chat_transport_marks_the_run_live_and_leaves_t2_unfinished():
    task = load_tasks(TASKS)[0]
    task["task_type"] = "explain"
    replies = [Resp(200, ok_body(json.dumps({"answer": "65521", "evidence_refs": ["adler32.c:9"]})))]
    transport, _ = _transport(replies)
    report = run_policy("fixed_by_task_type", [task], _profiles(), transport)
    assert report["counts_as_project_comparison"] is True
    assert report["rows"][0]["finished"] is False
    assert "no available profile" in report["rows"][0]["reason"]
    assert report["savings_percent"] is None
    transport, _ = _transport([Resp(200, ok_body(json.dumps({"answer": "65521", "evidence_refs": ["adler32.c:9"]})))])
    task["task_type"] = "locate"
    report = run_policy("fixed_economy", [task], _profiles(), transport)
    assert report["rows"][0]["correct"] is True
    assert report["total_cost"]["status"] == "known"


def test_live_profiles_have_no_t2_and_are_not_labelled_calibrated():
    profiles = _profiles()
    assert {p["tier"] for p in profiles} == {"T1", "T3"}
    assert all(p["calibrated"] is False and p["price_status"] == "known" for p in profiles)
