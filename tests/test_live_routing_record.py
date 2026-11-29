"""The recorded live run is internally consistent. This does not re-run any model."""

import json
import re
from decimal import Decimal
from pathlib import Path

from raee_reverse.routing_compare import POLICIES

REPO = Path(__file__).resolve().parents[1]
RECORD = REPO / "docs" / "a18" / "live" / "routing_live_minimax_cn_2026-11-28.json"


def _record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def test_record_states_a_live_run_without_inventing_savings():
    record = _record()
    assert record["executed"] is True
    assert record["savings_percent"] is None
    assert record["high_tier_answers_are_ground_truth"] is False
    assert record["counts_as_project_comparison"] is True
    assert record["endpoint_host"] == "api.minimaxi.com"
    assert record["price_source"]["currency"] == "CNY"
    assert record["price_source"]["url"].startswith("https://platform.minimaxi.com/")
    assert record["no_t2_profile"] is True and set(record["tier_map"]) == {"T1", "T3"}
    assert set(record["policies"]) == set(POLICIES)
    assert record["tasks_run"] == 20 and record["reduced_subset"] is False


def test_no_api_key_material_is_in_the_record():
    text = RECORD.read_text(encoding="utf-8")
    assert not re.search(r"sk-cp-[A-Za-z0-9_\-]{8,}", text)
    assert "Authorization" not in text and "Bearer" not in text


def test_every_known_call_cost_matches_tokens_times_the_recorded_price():
    record = _record()
    prices = record["price_source"]["prices"]
    seen = 0
    for policy in record["policies"].values():
        for row in policy["rows"]:
            for call in row["calls"]:
                if call["cost_status"] != "known":
                    assert call["cost"] is None
                    continue
                price = prices[call["model"]]
                expected = (
                    Decimal(call["input_tokens"]) * Decimal(price["input_per_million"])
                    + Decimal(call["output_tokens"]) * Decimal(price["output_per_million"])
                    + Decimal(call["other_billed_tokens"]) * Decimal(price["cache_read_per_million"])
                ) / Decimal(1_000_000)
                assert Decimal(call["cost"]) == expected
                seen += 1
    assert seen > 50


def test_policy_totals_equal_the_sum_of_their_calls_and_unknown_stays_unknown():
    record = _record()
    grand = Decimal(0)
    for name, policy in record["policies"].items():
        calls = [call for row in policy["rows"] for call in row["calls"]]
        known = [Decimal(c["cost"]) for c in calls if c["cost_status"] == "known"]
        grand += sum(known, Decimal(0))
        if all(c["cost_status"] == "known" for c in calls):
            assert policy["total_cost"]["status"] == "known"
            assert Decimal(policy["total_cost"]["amount"]) == sum(known, Decimal(0))
        else:
            assert policy["total_cost"] == {"status": "unknown", "amount": None}
            assert policy["cost_per_success"] is None
    assert grand == Decimal(record["total_list_price_cost_cny_all_policies"])
    assert grand < Decimal(record["spend_cap_cny"])


def test_a_policy_that_found_no_tier_stays_unfinished_not_correct():
    policy = _record()["policies"]["fixed_by_task_type"]
    rows = [r for r in policy["rows"] if r["task_id"].startswith("explain-")]
    assert rows and all(not r["finished"] and not r["correct"] and r["calls"] == [] for r in rows)
