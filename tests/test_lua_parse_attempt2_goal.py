"""The second Lua parse goal keeps the 0.90 bar and is not the closed -O3 miss."""

import hashlib
import json
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

GOAL_MD = "dae198327355d396530bfcd44c04cbb6c9040781f059ad9ff46517c0a4707111"
GOAL_JSON = "9316ad8cc6910282c8a819eece083b64d4e94d2fd97f15603fc9e4b35ead7aab"
RESULT_MD = "85fa3b41464b08ab9cbcee763f46f247db7730663b4af34da7970b1a9c893ac3"
EVIDENCE = "a31a27803a8aa5a692126d154f79384ac926b65458d00710c67c25ac29bcfe4c"
CLOSED_GOAL_MD = "e65dd23b78079951234d9805fc1cc9fdbd04438c7b9f3189b7d13f139bd21298"
CLOSED_GOAL_JSON = "d96acfbcf9bad2dfa0678c33c28a82934658b29c377d14e5103be1d566e7b6ea"


def _logical(data: bytes) -> bytes:
    if b"\0" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def test_lua_attempt2_goal_keeps_the_bar_and_is_not_the_o3_miss():
    markdown = REPO / "docs" / "phase4" / "GOAL_LUA_ATTEMPT2.md"
    payload = REPO / "docs" / "phase4" / "GOAL_LUA_ATTEMPT2.json"
    assert hashlib.sha256(_logical(markdown.read_bytes())).hexdigest() == GOAL_MD
    assert hashlib.sha256(_logical(payload.read_bytes())).hexdigest() == GOAL_JSON
    assert hashlib.sha256(_logical((REPO / "docs/phase4/GOAL_LUA.md").read_bytes())).hexdigest() == CLOSED_GOAL_MD
    assert hashlib.sha256(_logical((REPO / "docs/phase4/GOAL_LUA.json").read_bytes())).hexdigest() == CLOSED_GOAL_JSON
    text = markdown.read_text(encoding="utf-8")
    body = payload.read_text(encoding="utf-8")
    goal = json.loads(body)
    assert "does not change" in text
    assert "0.9475223614074023" in text
    assert "0.90" in text
    assert 'MYCFLAGS="-O3 -flto"' in text
    assert "MYLDFLAGS=-flto" in text
    assert "make linux MYCFLAGS=-O3" in text
    assert "is not this candidate" in text
    assert "Linux 6.12.115+" in text
    assert "Linux 6.12.113+" in text
    assert "No stability protocol is declared" in text
    assert "one invocation" in text
    assert "CLOCK_MONOTONIC" in text
    assert '"ratio_max": 0.9' in body
    assert '"supersedes_closed_lua_goal": false' in body
    assert '"supersedes_closed_goal": false' in body
    assert '"source_edit": false' in body
    assert '"flto": true' in body
    assert '"candidate_is_o3_without_flto": false' in body
    assert '"stable_improvement_allowed_for_one_sample": false' in body
    assert '"stability_protocol_declared": false' in body
    assert '"closed_lua_ratio_is_not_this_baseline": true' in body
    assert '"payload_bytes": 1200000' in body
    assert '"runs": 21' in body
    assert '"warmup_excluded": 1' in body
    assert goal["candidate_argv"] == ["make", "linux", "MYCFLAGS=-O3 -flto", "MYLDFLAGS=-flto"]
    assert goal["baseline_argv"] == ["make", "linux"]
    assert goal["candidate_argv"] != ["make", "linux", "MYCFLAGS=-O3"]
    assert goal["closed_lua_goal_remains"] == "missed"
    closed = json.loads((REPO / "docs/evidence/lua_parse_goal.json").read_text(encoding="utf-8"))
    assert closed["ratio_candidate_over_baseline"] == 0.9475223614074023
    assert closed["attempt_status"] == "closed_missed"
    assert closed["enhancement_met"] is False
    assert closed["stable_improvement"] is False
    script = (REPO / "tools" / "measure_lua_parse_attempt2.py").read_text(encoding="utf-8")
    assert "install(REPO)" in script
    assert "sealed_observations" not in script
    assert "held_out" not in script
    assert "BAR = 0.90" in script
    assert "MYLDFLAGS=-flto" in script
    assert "MYCFLAGS=-O3 -flto" in script
    assert '"stable_improvement": False' in script
    assert "refusing to measure" in script
    assert "refusing the closed MYCFLAGS=-O3 candidate" in script
    assert "15521049" not in script
    assert "savings_percent" not in script
    assert ".gnu.lto_" in script
    assert "compares_against_closed_miss_baseline" in script
    harness = (REPO / "targets/lua/harness/loadbuffer_bench.c").read_text(encoding="utf-8")
    assert "CLOCK_MONOTONIC" in harness
    assert "luaL_loadbuffer" in harness
    assert "pthread" not in harness


def test_lua_attempt2_record_is_a_miss_on_this_host():
    evidence = REPO / "docs" / "evidence" / "lua_parse_attempt2.json"
    result = REPO / "docs" / "phase4" / "LUA_ATTEMPT2_RESULT.md"
    assert hashlib.sha256(_logical(evidence.read_bytes())).hexdigest() == EVIDENCE
    assert hashlib.sha256(_logical(result.read_bytes())).hexdigest() == RESULT_MD
    row = json.loads(evidence.read_text(encoding="utf-8"))
    assert row["synthetic"] is False
    assert row["attempt_kind"] == "new_host_new_goal"
    assert row["goal_commit"] == "ac928b6c79deac755c7cf39422c88ec164752af9"
    assert row["compares_against_closed_miss_baseline"] is False
    assert row["environment_matches_goal_host"] is True
    assert row["environment"]["uname"] == (
        "Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64"
    )
    assert len(row["baseline_samples_ns"]) == 21
    assert len(row["candidate_samples_ns"]) == 21
    assert statistics.median(row["baseline_samples_ns"]) == row["baseline_median_ns"] == 15723748
    assert statistics.median(row["candidate_samples_ns"]) == row["candidate_median_ns"] == 14188187
    assert row["candidate_median_ns"] / row["baseline_median_ns"] == row["ratio_candidate_over_baseline"]
    assert row["ratio_candidate_over_baseline"] > 0.9
    assert "0.9023412865685713" in evidence.read_text(encoding="utf-8")
    assert row["correct"] is True
    assert row["cli_ok"] is True
    assert row["bad_chunk_rejected"] is True
    assert row["enhancement_met"] is False
    assert row["stable_improvement"] is False
    assert row["stability_protocol_declared"] is False
    assert row["attempt_status"] == "closed_missed"
    assert row["baseline_median_ns"] != 15521049
    assert row["baseline_build"]["cflags_has_o3"] is False
    assert row["baseline_build"]["cflags_has_flto"] is False
    assert row["baseline_build"]["ldflags_has_flto"] is False
    assert row["baseline_build"]["llex_has_lto_section"] is False
    assert row["candidate_build"]["cflags_has_o3"] is True
    assert row["candidate_build"]["cflags_has_flto"] is True
    assert row["candidate_build"]["ldflags_has_flto"] is True
    assert row["candidate_build"]["llex_has_lto_section"] is True
    assert row["source_hashes_match"] is True
    assert row["binary_size_is_a_bar"] is False
    assert "savings_percent" not in row
    text = result.read_text(encoding="utf-8")
    assert "0.9023412865685713" in text
    assert "closed_missed" in text
    assert "stable_improvement` is false" in text
    assert "0.9475223614074023" in text
    assert "ac928b6c79deac755c7cf39422c88ec164752af9" in text
