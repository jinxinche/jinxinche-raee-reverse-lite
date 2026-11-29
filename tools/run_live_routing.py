"""Run the live five-policy comparison against the pinned endpoint.

The API key is read only from the environment variable named by --key-env.
It is never printed or written. Output is a partial record if a guard trips.

usage: MINIMAX_API_KEY=... python3 tools/run_live_routing.py OUTPUT.json
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

import requests  # noqa: E402

from raee_reverse.live_routing import (  # noqa: E402
    ChatTransport,
    SpendGuard,
    load_live_profiles,
    load_tasks,
    redact,
)
from raee_reverse.routing_compare import POLICIES, measured_cost_ratio, run_policy  # noqa: E402

TASKS = REPO / "docs" / "a18" / "live" / "tasks_2026-11-28.json"
PROFILES = REPO / "config" / "live" / "minimax_cn_profiles.json"
PRICES = REPO / "config" / "live" / "minimax_cn_prices.json"


def _stamp(epoch: float) -> dict:
    moment = datetime.fromtimestamp(epoch, timezone.utc)
    return {
        "utc": moment.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "asia_shanghai": (moment + timedelta(hours=8)).strftime("%Y-%m-%dT%H:%M:%S+08:00"),
    }


def _latency(values: list[float]) -> dict:
    if not values:
        return {"calls": 0}
    ordered = sorted(values)
    return {
        "calls": len(values),
        "median": statistics.median(ordered),
        "p95": ordered[min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))],
        "max": ordered[-1],
        "sum": sum(ordered),
    }


def _extras(report: dict, prices: dict, tasks: dict) -> dict:
    """Breakdowns computed from rows. Nothing here changes the harness metrics."""
    by_type: dict = {}
    no_cache = Decimal(0)
    cache_known = True
    for row in report["rows"]:
        kind = tasks[row["task_id"]]["task_type"]
        slot = by_type.setdefault(kind, {"tasks": 0, "correct": 0, "finished": 0, "unfinished_reasons": []})
        slot["tasks"] += 1
        slot["correct"] += int(bool(row["correct"]))
        slot["finished"] += int(bool(row["finished"]))
        if row.get("reason"):
            slot["unfinished_reasons"].append(row["reason"])
        for call in row["calls"]:
            entry = prices["prices"].get(call.get("model"))
            if entry is None or call.get("input_tokens") is None or call.get("output_tokens") is None or call.get("other_billed_tokens") is None:
                cache_known = False
                continue
            no_cache += (
                Decimal(call["input_tokens"] + call["other_billed_tokens"]) * Decimal(entry["input_per_million"])
                + Decimal(call["output_tokens"]) * Decimal(entry["output_per_million"])
            ) / Decimal(1_000_000)
    return {
        "by_task_type": by_type,
        "cost_cny_all_prompt_tokens_at_input_price": format(no_cache, "f") if cache_known else None,
        "latency_summary_seconds": _latency(report["latency_seconds"]),
        "tiers_called": sorted({call["tier"] for row in report["rows"] for call in row["calls"]}),
        "models_called": sorted({call["model"] for row in report["rows"] for call in row["calls"]}),
        "calls_total": sum(len(row["calls"]) for row in report["rows"]),
        "calls_with_error": sum(1 for row in report["rows"] for call in row["calls"] if call.get("error")),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--key-env", default="MINIMAX_API_KEY")
    parser.add_argument("--spend-cap-cny", default="20")
    parser.add_argument("--deadline-minutes", type=float, default=90.0)
    parser.add_argument("--limit-tasks", type=int, default=0, help="reduced subset; recorded in the output")
    args = parser.parse_args()
    key = os.environ.get(args.key_env, "")
    if not key:
        raise SystemExit(f"environment variable {args.key_env} is not set")
    secrets = [key]

    profiles = load_live_profiles(PROFILES, PRICES)
    prices = json.loads(PRICES.read_text(encoding="utf-8"))
    endpoint = json.loads(PROFILES.read_text(encoding="utf-8"))["endpoint"]
    task_list = load_tasks(TASKS)
    if args.limit_tasks:
        task_list = task_list[: args.limit_tasks]
    tasks = {t["task_id"]: t for t in task_list}

    started = time.time()
    guard = SpendGuard(Decimal(args.spend_cap_cny), started + args.deadline_minutes * 60)
    session = requests.Session()
    transport = ChatTransport(endpoint=endpoint, api_key=key, session=session, guard=guard)

    models_listing = None
    try:
        host = endpoint.rsplit("/chat/completions", 1)[0]
        listing = session.get(host + "/models", headers={"Authorization": f"Bearer {key}"}, timeout=(10, 30))
        if listing.status_code == 200:
            models_listing = [m.get("id") for m in listing.json().get("data", [])]
        else:
            models_listing = f"HTTP {listing.status_code}"
    except Exception as exc:
        models_listing = f"{type(exc).__name__}"

    reports: dict = {}
    errors: dict = {}

    def work(policy: str) -> None:
        try:
            reports[policy] = run_policy(policy, [dict(t) for t in task_list], profiles, transport)
        except Exception as exc:  # recorded, not hidden
            errors[policy] = redact(f"{type(exc).__name__}: {exc}", secrets)

    with ThreadPoolExecutor(max_workers=len(POLICIES)) as pool:
        list(pool.map(work, POLICIES))
    finished = time.time()

    policies_out = {}
    for policy in POLICIES:
        report = reports.get(policy)
        if report is None:
            policies_out[policy] = {"executed": False, "error": errors.get(policy)}
            continue
        extra = _extras(report, prices, tasks)
        slim = {k: v for k, v in report.items() if k != "rows"}
        slim["rows"] = [
            {**row, "calls": [{k: v for k, v in call.items()} for call in row["calls"]]} for row in report["rows"]
        ]
        slim.update(extra)
        policies_out[policy] = slim

    base = reports.get("fixed_high_tier")
    ratios = {}
    for policy in POLICIES:
        if base and policy in reports:
            ratios[policy] = measured_cost_ratio(reports[policy], base)
    spent = guard.spent
    record = {
        "executed": True,
        "completed": not guard.tripped and not errors,
        "guard_tripped": guard.tripped,
        "policy_errors": errors or None,
        "reduced_subset": bool(args.limit_tasks),
        "tasks_run": len(task_list),
        "tasks_file": "docs/a18/live/tasks_2026-11-28.json",
        "spec": "docs/a18/live/SPEC.md",
        "savings_percent": None,
        "high_tier_answers_are_ground_truth": False,
        "counts_as_project_comparison": all(r.get("counts_as_project_comparison") for r in reports.values()) and bool(reports),
        "provider": "minimax",
        "endpoint": endpoint,
        "endpoint_host": "api.minimaxi.com",
        "models_listed_by_endpoint": models_listing,
        "tier_map": {p["tier"]: p["model"] for p in profiles if p["tier"] != "T0"},
        "no_t2_profile": True,
        "price_source": {
            "url": prices["source_url"],
            "retrieved_at_utc": prices["retrieved_at_utc"],
            "page_sha256": prices["source_page_sha256"],
            "currency": prices["currency"],
            "prices": prices["prices"],
        },
        "started_at": _stamp(started),
        "finished_at": _stamp(finished),
        "wall_seconds": finished - started,
        "concurrency": {"policies_in_parallel": len(POLICIES), "calls_within_policy": "sequential"},
        "request_settings": {
            "max_completion_tokens": transport.max_completion_tokens,
            "connect_timeout": transport.timeout[0],
            "read_timeout": transport.timeout[1],
            "retries": transport.retries,
            "backoff_seconds": transport.backoff,
        },
        "total_list_price_cost_cny_all_policies": format(spent, "f"),
        "spend_cap_cny": args.spend_cap_cny,
        "cost_note": "List-price equivalent in CNY from response token counts. The key may be a plan key billed in quota.",
        "measured_cost_ratio_vs_fixed_high_tier": ratios,
        "ratio_note": "Ratio of two measured totals on this run. It is not a savings claim and savings_percent stays null.",
        "retries_total": sum(e["retries"] for e in transport.log),
        "call_log": transport.log,
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "requests": requests.__version__},
        "policies": policies_out,
    }
    text = json.dumps(record, indent=1, ensure_ascii=False, default=str)
    text = redact(text, secrets)
    if key in text:
        raise SystemExit("refusing to write: key present")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "completed": record["completed"],
        "guard_tripped": guard.tripped,
        "total_cost_cny": record["total_list_price_cost_cny_all_policies"],
        "policies": {p: {"correct": v.get("correct_completion_rate"), "cost": (v.get("total_cost") or {}).get("amount")} for p, v in policies_out.items()},
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
