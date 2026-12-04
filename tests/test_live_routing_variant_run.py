"""Recorded 2026-12-04 variant runs. These tests send no network request."""

import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "docs" / "a18" / "live" / "run_2026-12-04"
NOTE = REPO / "docs" / "a18" / "live" / "ROUTING_LIVE_VARIANTS_2026-12-04.md"

DIGESTS = {
    "NOTE.md": "bfb1e3b76bb2a7cbd2188716b063a4bbd9c347cbed1e71e75a3e1b03b458a8aa",
    "HOST.txt": "b3d9ddd261ccb266962023ce978519c3125a55b53b89b876cc18b202d33b5265",
    "larger-cap-zlib.json": "a38dd91150efec76d7b9a189566a45b0151539ca56b3f03d736c79a604a7208c",
    "larger-cap-zlib.dry-run.json": "17e9e9b033c6e00e5ff5495f55260d952236ea21ecc222145965edbe5704e6c0",
    "larger-cap-zlib.stdout.json": "15e418cc89bc249cb8a8b531fa9c48b3815e3a55ab394368e0cb429276afdae0",
    "repeats-length-subset.json": "60ba3f60396889a0564ff1172845cf55fe847005ba8601d8c9dbaa33f3331e69",
    "repeats-length-subset.dry-run.json": "3c16a6d9240f86d0ae7c55e4e143ebdd4295840609025cec42162b86d9eaa82d",
    "repeats-length-subset.stdout.json": "82ca83b2c290cbcfb1a5de0a0d53d5aa3dac97d406c436fbe050a08254c1ae32",
    "lua-base64-tasks.json": "34ef42a74ada51009c1347179bf004214694108d6890df5bf733df2e1b11c536",
    "lua-base64-tasks.dry-run.json": "4c886d5ca302eb65ebcd594178ad228816ebc35d3ee02a8cfb2ded9416e0f2a4",
    "lua-base64-tasks.stdout.json": "b46f29f4bb272090cfb74bdc178192cbe674223c919f102a345c73facc508db2",
}
KEY_PATTERN = re.compile(r"sk-cp-[A-Za-z0-9_\-]{8,}")


def _logical(data: bytes) -> bytes:
    if b"\0" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def _load(name: str) -> dict:
    return json.loads((RUN / name).read_text(encoding="utf-8"))


def test_recorded_variant_files_match_the_execution_digests():
    for name, digest in DIGESTS.items():
        raw = (RUN / name).read_bytes()
        assert hashlib.sha256(_logical(raw)).hexdigest() == digest
    text = NOTE.read_text(encoding="utf-8")
    assert "4.71662032" in text
    assert "savings_percent` is null" in text
    assert "stable_improvement` is false" in text
    assert "3018173ddc9b03795d40bb255b12d438d53538f5" in text


def test_records_keep_savings_null_and_do_not_call_other_models():
    total = Decimal(0)
    for name in ("larger-cap-zlib.json", "repeats-length-subset.json", "lua-base64-tasks.json"):
        record = _load(name)
        assert record["executed"] is True and record["completed"] is True
        assert record["guard_tripped"] is None
        assert record["savings_percent"] is None
        assert record["stable_improvement"] is False
        assert record["tier_map"] == {"T1": "MiniMax-M3.1-Flash", "T3": "MiniMax-M3"}
        assert record["no_t2_profile"] is True
        called = {entry["model"] for entry in record["call_log"]}
        assert called <= {"MiniMax-M3.1-Flash", "MiniMax-M3"}
        assert "MiniMax-M4" in record["models_listed_by_endpoint"]
        assert "MiniMax-M4" not in called
        for policy in record["policies"].values():
            assert policy["savings_percent"] is None
            if "stable_improvement" in policy:
                assert policy["stable_improvement"] is False
        total += Decimal(record["total_list_price_cost_cny_all_policies"])
        stdout = _load(name.replace(".json", ".stdout.json"))
        assert stdout["savings_percent"] is None and stdout["stable_improvement"] is False
        dry = _load(name.replace(".json", ".dry-run.json"))
        assert dry["executed"] is False and dry["model_calls"] == 0
        assert dry["savings_percent"] is None and dry["stable_improvement"] is False
    assert total == Decimal("4.71662032")
    assert Decimal("4.71662032") < Decimal("20")


def test_variant_run_files_contain_no_api_key():
    for path in [NOTE, *RUN.iterdir()]:
        text = path.read_text(encoding="utf-8")
        assert KEY_PATTERN.search(text) is None
        assert "Bearer " not in text
        assert "Authorization" not in text
