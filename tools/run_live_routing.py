"""Run the live five-policy comparison against the pinned endpoint.

The API key is read only from the environment variable named by --key-env.
It is never printed or written. Output is a partial record if a guard trips.
--dry-run resolves a variant and exits without a model request.

usage: MINIMAX_API_KEY=... python3 tools/run_live_routing.py OUTPUT.json
"""

from __future__ import annotations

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

from raee_reverse.live_routing import (  # noqa: E402
    ChatTransport,
    SpendGuard,
    dry_run_summary,
    clock_diagnostics,
    clock_snapshot,
    copy_abort_reasons,
    failed_attempt_retries_total,
    file_sha256,
    load_live_profiles,
    load_tasks,
    redact,
    repeat_agreement,
    resolve_plan,
    seal_record_text,
    select_tasks,
)
from raee_reverse.routing_compare import POLICIES, known_cost_lower_bound, measured_cost_ratio, run_policy  # noqa: E402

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


def _slim(report: dict, prices: dict, tasks: dict) -> dict:
    extra = _extras(report, prices, tasks)
    slim = {k: v for k, v in report.items() if k != "rows"}
    slim["rows"] = [
        {**row, "calls": [{k: v for k, v in call.items()} for call in row["calls"]]} for row in report["rows"]
    ]
    slim.update(extra)
    return slim


def _prepare(argv: list[str]):
    plan = resolve_plan(argv, REPO)
    try:
        task_list = select_tasks(load_tasks(plan.tasks_file), plan.task_ids, plan.limit_tasks)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    return plan, task_list


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    plan, task_list = _prepare(argv)
    if plan.dry_run:
        summary = dry_run_summary(plan, task_list, file_sha256(plan.tasks_file))
        text = json.dumps(summary, indent=1, ensure_ascii=False)
        key = os.environ.get(plan.key_env, "")
        if key and key in text:
            raise SystemExit("refusing to write: key present")
        print(text)
        return 0

    key = os.environ.get(plan.key_env, "")
    if not key:
        raise SystemExit(f"environment variable {plan.key_env} is not set")
    try:
        import requests
    except ImportError as exc:
        raise SystemExit("requests is required for a live run") from exc
    secrets = [key]

    profiles = load_live_profiles(PROFILES, PRICES)
    prices = json.loads(PRICES.read_text(encoding="utf-8"))
    endpoint = json.loads(PROFILES.read_text(encoding="utf-8"))["endpoint"]
    if endpoint != plan.endpoint:
        raise SystemExit("profile endpoint does not match the frozen endpoint")
    tasks = {t["task_id"]: t for t in task_list}

    started = time.time()
    clocks_started = clock_snapshot() if plan.record_run_diagnostics else None
    guard = SpendGuard(Decimal(plan.spend_cap_cny), started + plan.deadline_minutes * 60)
    session = requests.Session()
    transport = ChatTransport(
        endpoint=endpoint,
        api_key=key,
        session=session,
        guard=guard,
        max_completion_tokens=plan.max_completion_tokens,
        connect_timeout=plan.connect_timeout,
        read_timeout=plan.read_timeout,
        retries=plan.retries,
    )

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
            runs = []
            for index in range(plan.repeats):
                report = run_policy(
                    policy,
                    [dict(t) for t in task_list],
                    profiles,
                    transport,
                    missing_tier_fallback=plan.missing_tier_fallback,
                    length_as_unfinished=plan.length_as_unfinished,
                )
                if plan.repeats > 1:
                    for row in report["rows"]:
                        row["repeat_index"] = index + 1
                runs.append(report)
            reports[policy] = runs
        except Exception as exc:  # recorded, not hidden
            errors[policy] = redact(f"{type(exc).__name__}: {exc}", secrets)

    with ThreadPoolExecutor(max_workers=len(POLICIES)) as pool:
        list(pool.map(work, POLICIES))
    finished = time.time()
    clocks_finished = clock_snapshot() if plan.record_run_diagnostics else None

    policies_out = {}
    for policy in POLICIES:
        runs = reports.get(policy)
        if not runs:
            policies_out[policy] = {"executed": False, "error": errors.get(policy)}
            continue
        if plan.repeats == 1:
            policies_out[policy] = _slim(runs[0], prices, tasks)
            continue
        policies_out[policy] = {
            "repeats": [_slim(run, prices, tasks) for run in runs],
            "repeat_agreement": repeat_agreement(runs),
            "stable_improvement": False,
            "savings_percent": None,
        }

    ratios = {}
    ratio_by_repeat = None
    if plan.repeats == 1:
        base_runs = reports.get("fixed_high_tier") or []
        base = base_runs[0] if base_runs else None
        for policy in POLICIES:
            runs = reports.get(policy)
            if base and runs:
                ratios[policy] = measured_cost_ratio(runs[0], base)
    else:
        ratios = None
        ratio_by_repeat = []
        base_runs = reports.get("fixed_high_tier") or []
        for index in range(plan.repeats):
            base = base_runs[index] if index < len(base_runs) else None
            one = {}
            for policy in POLICIES:
                runs = reports.get(policy) or []
                if base and index < len(runs):
                    one[policy] = measured_cost_ratio(runs[index], base)
            ratio_by_repeat.append(one)
    spent = guard.spent
    retries_total = sum(e["retries"] for e in transport.log)
    failed_retries = failed_attempt_retries_total(transport.failed_attempts)
    row_calls = [
        call
        for runs in reports.values()
        for run in runs
        for row in run.get("rows") or []
        for call in row.get("calls") or []
    ]
    lower = known_cost_lower_bound(row_calls)
    record = {
        "executed": True,
        "completed": not guard.tripped and not errors,
        "guard_tripped": guard.tripped,
        "policy_errors": errors or None,
        "reduced_subset": bool(plan.limit_tasks) or plan.task_ids is not None,
        "tasks_run": len(task_list),
        "tasks_file": plan.tasks_file_rel,
        "spec": plan.spec,
        "savings_percent": None,
        "high_tier_answers_are_ground_truth": False,
        "counts_as_project_comparison": all(
            run.get("counts_as_project_comparison")
            for runs in reports.values()
            for run in runs
        ) and bool(reports),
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
            "length_as_unfinished": bool(plan.length_as_unfinished),
        },
        "total_list_price_cost_cny_all_policies": format(spent, "f"),
        "spend_cap_cny": plan.spend_cap_cny,
        "cost_note": "List-price equivalent in CNY from response token counts. The key may be a plan key billed in quota.",
        "measured_cost_ratio_vs_fixed_high_tier": ratios,
        "ratio_note": "Ratio of two measured totals on this run. It is not a savings claim and savings_percent stays null. known_cost_lower_bound_cny is not used for that ratio.",
        "retries_total": retries_total,
        "failed_attempt_retries_total": failed_retries,
        "retries_including_failed": retries_total + failed_retries,
        "known_cost_lower_bound_cny": lower["amount"],
        "unknown_cost_calls": lower["unknown_cost_calls"],
        "known_cost_lower_bound_note": lower["note"],
        "record_schema": "2026-12-06-additive",
        "call_log": transport.log,
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "requests": requests.__version__},
        "policies": policies_out,
    }
    if transport.failed_attempts:
        record["failed_attempts"] = transport.failed_attempts
        record["failed_attempt_note"] = (
            "Each entry is one request that did not return choices. "
            "cost_status is unknown because no usage was recorded. "
            "These attempts are not included in the list-price total."
        )
    if plan.missing_tier_fallback:
        record["missing_tier_fallback"] = plan.missing_tier_fallback
    if clocks_started is not None and clocks_finished is not None:
        record["record_run_diagnostics"] = True
        record["clock_diagnostics"] = clock_diagnostics(clocks_started, clocks_finished)
        record["abort_reason_rows_copied"] = copy_abort_reasons(policies_out)
    if not plan.closed_default:
        record["variant_id"] = plan.variant_id
        record["labeled_variant"] = plan.variant_id is not None
        record["repeats"] = plan.repeats
        record["task_ids"] = list(plan.task_ids) if plan.task_ids else None
        record["tasks_sha256"] = file_sha256(plan.tasks_file)
        record["deadline_minutes"] = plan.deadline_minutes
        record["stable_improvement"] = False
        record["concurrency"] = {
            "policies_in_parallel": len(POLICIES),
            "calls_within_policy": "sequential",
            "repeats_within_policy": "sequential" if plan.repeats > 1 else "not_repeated",
        }
        if ratio_by_repeat is not None:
            record["measured_cost_ratio_vs_fixed_high_tier_by_repeat"] = ratio_by_repeat
    try:
        text = seal_record_text(record, secrets)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    out = Path(plan.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    brief = {}
    for policy, value in policies_out.items():
        if "repeats" in value and "correct_completion_rate" not in value:
            brief[policy] = {"correct": [item.get("correct_completion_rate") for item in value["repeats"]]}
        else:
            brief[policy] = {
                "correct": value.get("correct_completion_rate"),
                "cost": (value.get("total_cost") or {}).get("amount"),
            }
    summary = {
        "completed": record["completed"],
        "guard_tripped": guard.tripped,
        "total_cost_cny": record["total_list_price_cost_cny_all_policies"],
        "policies": brief,
    }
    if not plan.closed_default:
        summary["savings_percent"] = None
        summary["stable_improvement"] = False
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
