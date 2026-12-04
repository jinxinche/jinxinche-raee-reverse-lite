# MiniMax live-routing variants 2026-12-04 — execution note

Times below are Asia/Hong_Kong (HKT, UTC+8). No pull request was opened. Nothing was committed or pushed from this checkout. The API key was loaded only into the environment variable `MINIMAX_API_KEY` from `/home/box/secrets/minimax_api_key` and passed with `--key-env MINIMAX_API_KEY`. The key value is not in this note or in the files listed here.

## Checkout and host

- Checkout: `/workspace/raee-reverse-lite-live-3018173d`
- `git rev-parse HEAD`: `3018173ddc9b03795d40bb255b12d438d53538f5` (verified before the first live call and again after all three runs; worktree clean)
- Frozen catalog SHA-256 (`docs/a18/live/variants_2026-12-04.json`): `eab8069ba9307bb5b9d515e99c202806ce91a1d03105dd204beeb51a708c82d8`
- Lua/base64 task file SHA-256: `d683b0f2b8a563a68599cc739ad17cc5eeb140abc70c467fcff6ef12d544be8f`
- Closed 2026-11-28 files and `src/raee_reverse/path_guard.py` were not modified; their catalog SHA-256 values still match
- Host: see `HOST.txt` (Linux 6.12.113+ x86_64, Intel Xeon 8 cores, Python 3.13.5, requests 2.34.2, gcc 14.2.0)
- Endpoint used: `https://api.minimaxi.com/v1/chat/completions` (China). T1 = MiniMax-M3.1-Flash, T3 = MiniMax-M3. No T2 profile. The endpoint also listed MiniMax-M4 and other models; those were not called. `savings_percent` is null in every record and every policy. `stable_improvement` is false in every record and every policy. No savings claim is made.

## Commands (no key value)

Working directory: `/workspace/raee-reverse-lite-live-3018173d`.

Dry-run (no live call; key env was not required and was not set for these):

```
python3 tools/run_live_routing.py /workspace/minimax-variants-2026-12-04/larger-cap-zlib.dry-run.json --variant larger-cap-zlib --key-env MINIMAX_API_KEY --dry-run
python3 tools/run_live_routing.py /workspace/minimax-variants-2026-12-04/repeats-length-subset.dry-run.json --variant repeats-length-subset --key-env MINIMAX_API_KEY --dry-run
python3 tools/run_live_routing.py /workspace/minimax-variants-2026-12-04/lua-base64-tasks.dry-run.json --variant lua-base64-tasks --key-env MINIMAX_API_KEY --dry-run
```

The runner prints the plan to stdout and does not write the output path on `--dry-run`. Stdout was captured to the `*.dry-run.json` files above.

Live (key loaded first with `export MINIMAX_API_KEY="$(cat /home/box/secrets/minimax_api_key)"`, then each command in order, one at a time):

```
python3 tools/run_live_routing.py /workspace/minimax-variants-2026-12-04/larger-cap-zlib.json --variant larger-cap-zlib --key-env MINIMAX_API_KEY
python3 tools/run_live_routing.py /workspace/minimax-variants-2026-12-04/repeats-length-subset.json --variant repeats-length-subset --key-env MINIMAX_API_KEY
python3 tools/run_live_routing.py /workspace/minimax-variants-2026-12-04/lua-base64-tasks.json --variant lua-base64-tasks --key-env MINIMAX_API_KEY
```

Stdout of each live run was also captured to the matching `*.stdout.json` (brief summary). Stderr files exist and are empty.

## Dry-run confirmation

All three dry-run plans matched the frozen catalog:

1. `larger-cap-zlib`: 20 tasks from `docs/a18/live/tasks_2026-11-28.json`, digest `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`, repeats 1, `max_completion_tokens` 16000, spend cap 12 CNY, deadline 90 minutes, executed false, model_calls 0.
2. `repeats-length-subset`: same task file and digest; task ids in order `explain-adler-ff-5553`, `counter-adler-halves`, `counter-adler-sum1-zero`, `counter-crc-linearity`; repeats 3; cap 6000; spend cap 4 CNY; deadline 90 minutes; executed false, model_calls 0.
3. `lua-base64-tasks`: `docs/a18/live/tasks_lua_base64_2026-12-04.json`, digest `d683b0f2b8a563a68599cc739ad17cc5eeb140abc70c467fcff6ef12d544be8f`, 6 tasks as in the catalog, repeats 1, cap 6000, spend cap 4 CNY, deadline 90 minutes, executed false, model_calls 0.

Shared dry-run fields: endpoint `https://api.minimaxi.com/v1/chat/completions`, T1 MiniMax-M3.1-Flash, T3 MiniMax-M3, `no_t2_profile` true, `savings_percent` null, `stable_improvement` false, spec `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`.

## Variant 1: larger-cap-zlib — executed, completed

- Evidence: `/workspace/minimax-variants-2026-12-04/larger-cap-zlib.json`
- Started 2026-12-04 16:54:39 HKT, finished 17:10:12 HKT, wall 932.7328963279724 seconds (~15.55 minutes). Under the 90-minute cap.
- `executed` true, `completed` true, `guard_tripped` null, `policy_errors` null. Spend cap 12 CNY was not exceeded.
- List-price spend recorded from response token counts: 1.95610878 CNY. Per-policy `total_cost` is known only for `fixed_economy` (0.52295492 CNY). The other four policies have `total_cost.status` unknown because each had one timed-out call, so `measured_cost_ratio_vs_fixed_high_tier` is null for every policy. That list-price total therefore omits any tokens from those failed attempts.
- Call log: 94 calls, finish_reasons `stop` 88, `length` 6. Length breakdown: `counter-adler-sum1-zero` 3 (MiniMax-M3 ×2, MiniMax-M3.1-Flash ×1, reasoning_tokens 15999–16002); `counter-crc-linearity` 3 (all MiniMax-M3, reasoning_tokens 15998–15999). The other two closed-run length task ids (`explain-adler-ff-5553`, `counter-adler-halves`) did not appear as `length` in this call log.
- `retries_total` 1: one successful retry after a ReadTimeout on `counter-adler-halves` / MiniMax-M3.1-Flash (`finish_reason` stop).
- Four calls failed after four ReadTimeouts each (initial plus three retries), all MiniMax-M3, recorded in policy rows but not as a `finish_reason` in the call log: `fixed_high_tier` / `counter-adler-sum1-zero`; `fixed_by_task_type` / `counter-adler-sum1-zero`; `auto_difficulty_routing` / `counter-adler-sum1-zero`; `auto_routing_plus_context_optimization` / `counter-crc-linearity`.
- Correct / finished out of 20 tasks:
  - `fixed_high_tier`: 16 correct, 19 finished (0.8). Unfinished: timeout on `counter-adler-sum1-zero`.
  - `fixed_economy`: 19 correct, 20 finished (0.95). Only miss: `counter-adler-sum1-zero` (finished, incorrect).
  - `fixed_by_task_type`: 13 correct, 15 finished (0.65). Four `explain` tasks unfinished with `no available profile for the chosen tier` (expected: no T2). One timeout on `counter-adler-sum1-zero`.
  - `auto_difficulty_routing`: 16 correct, 19 finished (0.8). Unfinished: timeout on `counter-adler-sum1-zero`.
  - `auto_routing_plus_context_optimization`: 14 correct, 19 finished (0.7). Unfinished: timeout on `counter-crc-linearity`.
- Unverified: whether the four fully timed-out requests (and the one retried ReadTimeout that later succeeded) were billed by the provider. The recorded 1.95610878 CNY is list-price from usage on completed responses only. Also unverified: actual invoice vs this list-price figure; the runner's own cost note says the key may be a plan/quota key.

## Variant 2: repeats-length-subset — executed, completed

- Evidence: `/workspace/minimax-variants-2026-12-04/repeats-length-subset.json`
- Started 2026-12-04 17:10:32 HKT, finished 17:26:05 HKT, wall 933.0844368934631 seconds (~15.55 minutes). Under the 90-minute cap.
- `executed` true, `completed` true, `guard_tripped` null, `policy_errors` null. Spend cap 4 CNY was not exceeded. `reduced_subset` true. `max_completion_tokens` 6000. repeats 3. No call errors, `retries_total` 0. All per-repeat policy costs have status known.
- List-price spend recorded: 2.59348264 CNY.
- Call log: 65 calls, finish_reasons `stop` 25, `length` 40. Length by task: `explain-adler-ff-5553` 3, `counter-adler-halves` 8, `counter-adler-sum1-zero` 18, `counter-crc-linearity` 11.
- Correct counts per repeat (4 tasks each; rates in the stdout brief). `stable_improvement` remains false; agreement is not reported as improvement or savings.
  - `fixed_high_tier`: 1, 0, 2 correct (rates 0.25, 0.0, 0.5). Agreement: 1 agreeing / 3 disagreeing. Only `counter-adler-sum1-zero` agreed (all false).
  - `fixed_economy`: 2, 1, 2 correct (0.5, 0.25, 0.5). Agreement: 1 / 3. Only `counter-adler-sum1-zero` agreed (all false).
  - `fixed_by_task_type`: 1, 1, 1 correct (0.25, 0.25, 0.25). Agreement: 2 / 2. `explain-adler-ff-5553` unfinished each repeat with `no available profile for the chosen tier`. `counter-adler-sum1-zero` agreed all false. Each repeat finished 3/4.
  - `auto_difficulty_routing`: 2, 2, 2 correct (0.5, 0.5, 0.5). Agreement: 4 / 0. `explain-adler-ff-5553` and `counter-adler-halves` all true; the other two all false.
  - `auto_routing_plus_context_optimization`: 1, 1, 0 correct (0.25, 0.25, 0.0). Agreement: 2 / 2. `counter-adler-halves` and `counter-adler-sum1-zero` agreed all false.
- Unverified: actual invoice vs this list-price figure. No timeouts in this variant.

## Variant 3: lua-base64-tasks — executed, completed

- Evidence: `/workspace/minimax-variants-2026-12-04/lua-base64-tasks.json`
- Started 2026-12-04 17:26:17 HKT, finished 17:26:46 HKT, wall 29.010201692581177 seconds. Under the 90-minute cap. This short wall time is the recorded duration; six shorter tasks ran with five policies in parallel and no retries.
- `executed` true, `completed` true, `guard_tripped` null, `policy_errors` null. Spend cap 4 CNY was not exceeded. `max_completion_tokens` 6000. repeats 1. `retries_total` 0. No call errors.
- List-price spend recorded: 0.16702890 CNY. All five policy costs known.
- Call log: 29 calls, finish_reasons `stop` 29, no `length`.
- Correct / finished out of 6 tasks:
  - `fixed_high_tier`: 6/6 correct, 6/6 finished (1.0), cost 0.05319216 CNY, T3 only.
  - `fixed_economy`: 6/6 correct, 6/6 finished (1.0), cost 0.0247734 CNY, T1 only.
  - `fixed_by_task_type`: 5/6 correct, 5/6 finished (0.8333333333333334), cost 0.0220740 CNY. `base64-explain-encode-hi` unfinished with `no available profile for the chosen tier` (expected: no T2 for explain).
  - `auto_difficulty_routing`: 6/6 correct, 6/6 finished (1.0), cost 0.05175992 CNY.
  - `auto_routing_plus_context_optimization`: 6/6 correct, 6/6 finished (1.0), cost 0.01522942 CNY.
- Lua 5.5 was not used. This run did not reopen or re-time the closed Lua parse misses.

## Combined caps and what remains unverified

- Combined recorded list-price: 1.95610878 + 2.59348264 + 0.16702890 = 4.71662032 CNY, under the 20 CNY combined list-price cap (12+4+4, not pooled). No cap was loosened. No variant was left unfinished or blocked by a spend or wall-clock guard.
- `savings_percent` remained null on all three records (and in stdout briefs). Ratios present in variants 2 and 3 are measured cost ratios, not savings claims.
- Unverified: provider billing for the variant-1 timed-out requests (four exhausted ReadTimeouts, plus one retried timeout that later succeeded). Unverified: whether list-price CNY equals what the key is actually billed, if it is billed in quota. Unverified: nothing else about execution of the three labeled variants; all three ran to completion on this box.

## Evidence paths

- `/workspace/minimax-variants-2026-12-04/HOST.txt`
- `/workspace/minimax-variants-2026-12-04/NOTE.md`
- `/workspace/minimax-variants-2026-12-04/larger-cap-zlib.dry-run.json`
- `/workspace/minimax-variants-2026-12-04/larger-cap-zlib.json`
- `/workspace/minimax-variants-2026-12-04/larger-cap-zlib.stdout.json`
- `/workspace/minimax-variants-2026-12-04/repeats-length-subset.dry-run.json`
- `/workspace/minimax-variants-2026-12-04/repeats-length-subset.json`
- `/workspace/minimax-variants-2026-12-04/repeats-length-subset.stdout.json`
- `/workspace/minimax-variants-2026-12-04/lua-base64-tasks.dry-run.json`
- `/workspace/minimax-variants-2026-12-04/lua-base64-tasks.json`
- `/workspace/minimax-variants-2026-12-04/lua-base64-tasks.stdout.json`
