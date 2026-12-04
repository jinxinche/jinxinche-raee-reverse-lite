"""Frozen MiniMax variants. These tests send no network request and need no key."""

import hashlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tarfile
from decimal import Decimal
from pathlib import Path

import pytest

from raee_reverse.live_routing import (
    CLOSED_FILE_SHA256,
    CLOSED_TASKS_SHA256,
    LARGER_CAP_TOKENS,
    LENGTH_SUBSET,
    ChatTransport,
    SpendGuard,
    file_sha256,
    load_tasks,
    make_oracle,
    repeat_agreement,
    resolve_plan,
    seal_record_text,
)
REPO = Path(__file__).resolve().parents[1]
SPEC = REPO / "docs" / "a18" / "live" / "SPEC_VARIANTS_2026-12-04.md"
CATALOG = REPO / "docs" / "a18" / "live" / "variants_2026-12-04.json"
LUA_TASKS = REPO / "docs" / "a18" / "live" / "tasks_lua_base64_2026-12-04.json"
ZLIB_TASKS = REPO / "docs" / "a18" / "live" / "tasks_2026-11-28.json"
FAKE_KEY = "sk-cp-FAKEKEYFORTESTSONLY"
CATALOG_SHA256 = "eab8069ba9307bb5b9d515e99c202806ce91a1d03105dd204beeb51a708c82d8"
LUA_TASKS_SHA256 = "d683b0f2b8a563a68599cc739ad17cc5eeb140abc70c467fcff6ef12d544be8f"


def _logical(data: bytes) -> bytes:
    if b"\0" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def _runner():
    path = REPO / "tools" / "run_live_routing.py"
    spec = importlib.util.spec_from_file_location("run_live_routing_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _member(path: Path, suffix: str) -> str:
    data = path.read_bytes()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for item in tar.getmembers():
            if item.isfile() and item.name.endswith(suffix):
                return tar.extractfile(item).read().decode("utf-8", "replace")
    raise AssertionError(suffix)


class Resp:
    def __init__(self, body):
        self.status_code = 200
        self._body = body
        self.text = json.dumps(body)

    def json(self):
        return self._body


class FakeSession:
    def __init__(self):
        self.payloads = []

    def post(self, url, headers=None, json=None, timeout=None):
        self.payloads.append(json)
        return Resp({
            "id": "req-1",
            "choices": [{"finish_reason": "stop", "message": {"content": "{\"answer\":\"1\",\"evidence_refs\":[\"a\"]}"}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 2, "prompt_tokens_details": {"cached_tokens": 0}},
        })


def test_closed_live_files_and_path_guard_are_unchanged():
    for rel, digest in CLOSED_FILE_SHA256.items():
        assert hashlib.sha256(_logical((REPO / rel).read_bytes())).hexdigest() == digest
    assert "max_completion_tokens` 6000" in (REPO / "docs" / "a18" / "live" / "SPEC.md").read_text(encoding="utf-8")


def test_variant_spec_freezes_the_three_labeled_runs_and_the_catalog_digest():
    text = SPEC.read_text(encoding="utf-8")
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert file_sha256(CATALOG) == CATALOG_SHA256
    assert CATALOG_SHA256 in text
    assert CLOSED_TASKS_SHA256 in text
    assert LUA_TASKS_SHA256 in text
    assert file_sha256(ZLIB_TASKS) == CLOSED_TASKS_SHA256
    assert file_sha256(LUA_TASKS) == LUA_TASKS_SHA256
    assert catalog["savings_percent"] is None
    assert catalog["stable_improvement"] is False
    assert catalog["combined_spend_cap_cny"] == "20"
    assert catalog["no_t2"] is True
    assert [item["id"] for item in catalog["variants"]] == ["larger-cap-zlib", "repeats-length-subset", "lua-base64-tasks"]
    assert "savings_percent` stays null" in text
    assert "stable_improvement` stays false" in text
    assert "There is no T2." in text
    assert "Lua 5.5 is not substituted." in text
    for task_id in LENGTH_SUBSET:
        assert task_id in text
    assert "16000" in text
    assert "131072" in text
    assert "524288" in text
    spends = [item["spend_cap_cny"] for item in catalog["variants"]]
    assert spends == ["12", "4", "4"]
    assert all(item["deadline_minutes"] == 90 for item in catalog["variants"])


def test_default_plan_matches_the_closed_6000_path():
    plan = resolve_plan(["unused.json"], REPO)
    assert plan.closed_default is True
    assert plan.variant_id is None
    assert plan.max_completion_tokens == 6000
    assert plan.repeats == 1
    assert plan.task_ids is None
    assert plan.limit_tasks == 0
    assert plan.spend_cap_cny == "20"
    assert plan.deadline_minutes == 90.0
    assert plan.tasks_file_rel == "docs/a18/live/tasks_2026-11-28.json"
    assert plan.spec == "docs/a18/live/SPEC.md"


def test_labeled_variants_keep_one_change_each():
    larger = resolve_plan(["unused.json", "--variant", "larger-cap-zlib"], REPO)
    assert larger.max_completion_tokens == LARGER_CAP_TOKENS
    assert larger.repeats == 1 and larger.task_ids is None
    assert larger.tasks_file_rel == "docs/a18/live/tasks_2026-11-28.json"
    assert larger.spend_cap_cny == "12" and larger.closed_default is False
    repeats = resolve_plan(["unused.json", "--variant", "repeats-length-subset"], REPO)
    assert repeats.repeats == 3 and repeats.task_ids == LENGTH_SUBSET
    assert repeats.max_completion_tokens == 6000 and repeats.spend_cap_cny == "4"
    lua = resolve_plan(["unused.json", "--variant", "lua-base64-tasks"], REPO)
    assert lua.repeats == 1 and lua.max_completion_tokens == 6000
    assert lua.tasks_file_rel == "docs/a18/live/tasks_lua_base64_2026-12-04.json"
    assert lua.spend_cap_cny == "4"
    with pytest.raises(SystemExit, match="measurement overrides"):
        resolve_plan(["unused.json", "--variant", "larger-cap-zlib", "--max-completion-tokens", "32000"], REPO)
    with pytest.raises(SystemExit, match="unknown variant"):
        resolve_plan(["unused.json", "--variant", "not-a-variant"], REPO)


def test_dry_run_prints_the_plan_and_does_not_call_a_model(tmp_path, monkeypatch):
    monkeypatch.setenv("MINIMAX_API_KEY", FAKE_KEY)
    out = tmp_path / "not-written.json"
    module = _runner()
    captured = io.StringIO()
    monkeypatch.setattr(sys, "stdout", captured)
    assert module.main([str(out), "--variant", "repeats-length-subset", "--dry-run"]) == 0
    assert not out.exists()
    text = captured.getvalue()
    assert FAKE_KEY not in text
    summary = json.loads(text)
    assert summary["dry_run"] is True and summary["executed"] is False and summary["model_calls"] == 0
    assert summary["repeats"] == 3 and summary["max_completion_tokens"] == 6000
    assert summary["task_ids"] == list(LENGTH_SUBSET)
    assert summary["savings_percent"] is None and summary["stable_improvement"] is False
    assert summary["tasks_sha256"] == CLOSED_TASKS_SHA256
    captured.seek(0)
    captured.truncate(0)
    assert module.main([str(out), "--dry-run"]) == 0
    default = json.loads(captured.getvalue())
    assert default["closed_default"] is True and default["max_completion_tokens"] == 6000
    assert default["tasks_selected"] == 20 and FAKE_KEY not in captured.getvalue()


def test_missing_key_exits_before_a_live_client(tmp_path, monkeypatch):
    monkeypatch.delenv("MINIMAX_API_KEY", raising=False)
    out = tmp_path / "not-written.json"
    with pytest.raises(SystemExit, match="is not set"):
        _runner().main([str(out), "--variant", "larger-cap-zlib"])
    assert not out.exists()


def test_help_lists_the_variant_flags_and_has_no_key_argument():
    completed = subprocess.run(
        [sys.executable, str(REPO / "tools" / "run_live_routing.py"), "--help"],
        check=True,
        capture_output=True,
        text=True,
    )
    help_text = completed.stdout
    assert "--variant" in help_text
    assert "--max-completion-tokens" in help_text
    assert "--tasks" in help_text
    assert "--repeats" in help_text
    assert "--spend-cap-cny" in help_text
    assert "--dry-run" in help_text
    assert "--api-key" not in help_text
    assert "environment" in help_text


def test_variant_cap_is_the_value_the_transport_would_send():
    plan = resolve_plan(["unused.json", "--variant", "larger-cap-zlib"], REPO)
    session = FakeSession()
    guard = SpendGuard(Decimal("100"))
    transport = ChatTransport(
        endpoint="https://example.invalid/v1/chat/completions",
        api_key=FAKE_KEY,
        session=session,
        guard=guard,
        max_completion_tokens=plan.max_completion_tokens,
        sleep=lambda _seconds: None,
    )
    transport.call(profile={"model": "MiniMax-M3", "tier": "T3", "price_status": "unknown"}, prompt="p", task_id="t")
    assert session.payloads[0]["max_completion_tokens"] == 16000
    assert FAKE_KEY not in json.dumps(session.payloads)
    default = resolve_plan(["unused.json"], REPO)
    assert default.max_completion_tokens == 6000


def test_repeat_agreement_stays_false_for_stable_improvement():
    def run(flags):
        return {"rows": [{"task_id": "explain-adler-ff-5553", "correct": flag} for flag in flags]}

    same = repeat_agreement([run([True]), run([True]), run([True])])
    assert same["agreeing"] == 1 and same["disagreeing"] == 0 and same["stable_improvement"] is False
    split = repeat_agreement([run([True]), run([False]), run([True])])
    assert split["agreeing"] == 0 and split["disagreeing"] == 1 and split["stable_improvement"] is False
    once = repeat_agreement([run([True])])
    assert once["compared"] is False and once["stable_improvement"] is False


def test_seal_record_text_redacts_the_key_and_refuses_a_leaked_key(monkeypatch):
    sealed = seal_record_text({"error": f"bad {FAKE_KEY}", "savings_percent": None, "stable_improvement": False}, [FAKE_KEY])
    assert FAKE_KEY not in sealed
    assert '"savings_percent": null' in sealed
    monkeypatch.setattr("raee_reverse.live_routing.redact", lambda text, secrets: text)
    with pytest.raises(ValueError, match="refusing to write: key present"):
        seal_record_text({"error": FAKE_KEY, "savings_percent": None}, [FAKE_KEY])


def test_lua_base64_task_file_regenerates_from_the_pins(tmp_path):
    out = tmp_path / "tasks.json"
    subprocess.run(
        [sys.executable, str(REPO / "tools" / "build_live_routing_tasks_lua_base64.py"), str(out)],
        check=True,
        capture_output=True,
    )
    assert out.read_bytes() == LUA_TASKS.read_bytes()
    data = json.loads(LUA_TASKS.read_text(encoding="utf-8"))
    assert data["lua_5_5_substituted"] is False and data["not_a_parse_timing_rerun"] is True
    assert data["sources"][0]["version"] == "5.4.9"
    ids = [task["task_id"] for task in data["tasks"]]
    assert ids == [
        "lua-locate-version-release-num",
        "lua-structure-debug-members",
        "lua-conflict-version-notes",
        "base64-locate-force-plain",
        "base64-structure-state-members",
        "base64-explain-encode-hi",
    ]
    assert {task["target"] for task in data["tasks"]} == {"lua", "base64"}
    for task in data["tasks"]:
        assert "answer" not in task
    loaded = load_tasks(LUA_TASKS)
    assert len(loaded) == 6
    by_id = {task["task_id"]: task for task in data["tasks"]}
    assert make_oracle(by_id["lua-locate-version-release-num"]["oracle"])("50409")
    assert make_oracle(by_id["lua-structure-debug-members"]["oracle"])("17")
    assert make_oracle(by_id["lua-conflict-version-notes"]["oracle"])("B")
    assert not make_oracle(by_id["lua-conflict-version-notes"]["oracle"])("A, B")
    assert make_oracle(by_id["base64-locate-force-plain"]["oracle"])("8")
    assert make_oracle(by_id["base64-structure-state-members"]["oracle"])("4")
    assert make_oracle(by_id["base64-explain-encode-hi"]["oracle"])("aGk=")
    assert not make_oracle(by_id["base64-explain-encode-hi"]["oracle"])("aGk")
    assert not make_oracle(by_id["base64-explain-encode-hi"]["oracle"])("AGK=")


def test_lua_and_base64_oracles_match_the_pinned_tarballs():
    lua = _member(REPO / "targets" / "lua" / "dist" / "lua-5.4.9.tar.gz", "src/lua.h")
    assert (REPO / "targets" / "lua" / "dist" / "lua-5.4.9.tar.gz").is_file()
    assert list((REPO / "targets" / "lua" / "dist").glob("lua-5.5*")) == []
    version = int(re.search(r"#define\s+LUA_VERSION_NUM\s+(\d+)", lua).group(1))
    assert version == 504
    assert re.search(r"#define\s+LUA_VERSION_RELEASE_NUM\s+\(LUA_VERSION_NUM\s*\*\s*100\s*\+\s*9\)", lua)
    assert version * 100 + 9 == 50409
    debug = lua.split("struct lua_Debug {", 1)[1].split("};", 1)[0]
    members = [line for line in debug.splitlines() if ";" in line and not line.strip().startswith("/*")]
    assert len(members) == 17
    header = _member(REPO / "targets" / "base64" / "dist" / "base64-0.5.3.tar.gz", "include/libbase64.h")
    assert re.search(r"#define\s+BASE64_FORCE_PLAIN\s+\(1\s*<<\s*3\)", header)
    state = header.split("struct base64_state {", 1)[1].split("};", 1)[0]
    assert len([line for line in state.splitlines() if ";" in line]) == 4
    tables = _member(REPO / "targets" / "base64" / "dist" / "base64-0.5.3.tar.gz", "lib/tables/tables.c")
    lib = _member(REPO / "targets" / "base64" / "dist" / "base64-0.5.3.tar.gz", "lib/lib.c")
    parts = re.search(
        r'base64_table_enc_6bit\[\]\s*=\s*"([A-Za-z0-9+/]*)"\s*"([A-Za-z0-9+/]*)"\s*"([A-Za-z0-9+/]*)"\s*"([A-Za-z0-9+/]*)"',
        tables,
    )
    alphabet = "".join(parts.groups())
    assert alphabet == "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    assert "state->bytes == 2" in lib and "*o++ = '=';" in lib
    # 0x68, 0x69 -> a G k =
    number = (0x68 << 16) | (0x69 << 8)
    encoded = alphabet[(number >> 18) & 63] + alphabet[(number >> 12) & 63] + alphabet[(number >> 6) & 63] + "="
    assert encoded == "aGk="
    data = json.loads(LUA_TASKS.read_text(encoding="utf-8"))
    oracles = {task["task_id"]: task["oracle"] for task in data["tasks"]}
    assert oracles["lua-locate-version-release-num"]["value"] == 50409
    assert oracles["lua-structure-debug-members"]["value"] == 17
    assert oracles["lua-conflict-version-notes"]["value"] == ["B"]
    assert oracles["base64-locate-force-plain"]["value"] == 8
    assert oracles["base64-structure-state-members"]["value"] == 4
    assert oracles["base64-explain-encode-hi"]["value"] == "aGk="


def test_unknown_task_id_is_an_error_before_any_call():
    with pytest.raises(SystemExit, match="unknown task ids"):
        _runner().main(["unused.json", "--tasks", "docs/a18/live/tasks_2026-11-28.json", "--task-ids", "not-a-task", "--dry-run"])
