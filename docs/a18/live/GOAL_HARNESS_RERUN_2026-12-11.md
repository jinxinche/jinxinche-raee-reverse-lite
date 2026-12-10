# Harness rerun goal, frozen 2026-12-11

This file is committed before any model request for this goal. The owner approved the goal on 2026-12-11. A later paid MiniMax run, with a 12 CNY list-price cap, is a separate step on another host, and only after this freeze commit exists. This slice does not send that request.

Machine-readable copy: `docs/a18/live/goal_harness_rerun_2026-12-11.json`, SHA-256 `6359ad3c09bc31bd8319f39f163cf4e7b186dbb5e6aba2e1e46270cc798449ec`.

**Implemented.** The goal is frozen here. **Not executed.** No model request was sent to write this file.

`savings_percent` stays null. `stable_improvement` stays false. This is not a savings claim. A ratio of measured totals is not a savings claim.

## What the run is for

One real MiniMax run checks whether the opt-in harness options added in PR #19 and PR #20 record as designed under real requests.

The reference is the closed labeled record `docs/a18/live/run_2026-12-04/larger-cap-zlib.json`. On that run, four MiniMax-M3 calls each exhausted four ReadTimeouts, `fixed_by_task_type` left four explain tasks unfinished because there is no T2 profile, and 6 calls had `finish_reason` `length`. That record stays closed. It is not edited, rewritten, or re-scored. The new run is a separate labeled record.

## Why this command does not use `--variant`

The frozen labeled variants refuse measurement overrides, including `--read-timeout`, `--connect-timeout`, `--retries`, `--missing-tier-fallback`, and `--length-as-unfinished`. This goal is an unlabeled command with those flags written out. This file is what labels it. The dry-run of that command prints `labeled_variant` false, `variant_id` null, and `spec` null for that reason.

## Settings, pre-declared

- Tasks: `docs/a18/live/tasks_2026-11-28.json`, SHA-256 `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`, all 20 tasks.
- `max_completion_tokens` 16000. Five policies. Repeats 1.
- `--read-timeout scale`. That is 150 seconds times 16000/6000, which is 400 seconds. `--connect-timeout` 10. `--retries` 3.
- `--missing-tier-fallback T1`. T1 is MiniMax-M3.1-Flash. There is no T2 profile, so a fallback to T2 would do nothing. A row that uses the fallback must record `tier_fallback`.
- `--length-as-unfinished`. A final `finish_reason` of `length` is scored unfinished.
- Spend cap 12 CNY list-price (`--spend-cap-cny 12`). Wall clock 90 minutes (`--deadline-minutes 90`). If a guard trips, the record is partial with `completed` false. The cap is not raised afterwards.
- Endpoint `https://api.minimaxi.com/v1/chat/completions`. Tier map unchanged: T1 = MiniMax-M3.1-Flash, T3 = MiniMax-M3.
- The key is read only from the environment variable `MINIMAX_API_KEY`. It is never written. The key may be a plan or quota key. Costs are list-price equivalents in CNY.

## Command

Output path: `docs/a18/live/run_2026-12-11/harness_rerun.json`. That file is not produced in this slice.

```bash
python3 tools/run_live_routing.py docs/a18/live/run_2026-12-11/harness_rerun.json --tasks docs/a18/live/tasks_2026-11-28.json --max-completion-tokens 16000 --read-timeout scale --connect-timeout 10 --retries 3 --missing-tier-fallback T1 --length-as-unfinished --spend-cap-cny 12 --deadline-minutes 90 --key-env MINIMAX_API_KEY
```

The current CLI accepts those flag spellings. A dry-run of the same command, with `--dry-run` appended and no key set, printed `executed` false, `model_calls` 0, `max_completion_tokens` 16000, `read_timeout` 400.0, `read_timeout_mode` `scale`, `missing_tier_fallback` `T1`, `length_as_unfinished` true, `spend_cap_cny` `12`, `deadline_minutes` 90.0, `tasks_selected` 20, and the task digest above. `connect_timeout` 10 and `retries` 3 are the runner defaults, so the dry-run JSON omits them. `savings_percent` was null and `stable_improvement` was false. The dry-run did not create `docs/a18/live/run_2026-12-11/`.

## Observations, pre-declared, not pass gates

1. Whether timeouts still occur. If they do, whether `failed_attempts` records `error_class`, `elapsed_seconds`, and `cost_status` unknown.
2. Whether explain tasks that had no T2 record `tier_fallback`.
3. Whether length-truncated final answers are scored unfinished.
4. Whether `retries_including_failed` includes retries inside fully failed calls.
5. Whether `known_cost_lower_bound` sums only calls with recorded usage, and `total_cost` stays unknown when any call lacks usage.

## Files this goal must not touch

SHA-256 values are in `closed_files_sha256` in the JSON. They cover the 2026-11-28 live files, `docs/a18/live/run_2026-12-04/`, `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`, `docs/a18/live/variants_2026-12-04.json`, and `src/raee_reverse/path_guard.py`. `path_guard.py` stays `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`.
