# Live routing variants, recorded 2026-12-04

The three labeled variants in `docs/a18/live/SPEC_VARIANTS_2026-12-04.md` were executed on another host at checkout `3018173ddc9b03795d40bb255b12d438d53538f5`. This tree records those files. It does not re-run them. `savings_percent` is null on every record and every stdout brief. `stable_improvement` is false on every record, on every repeats-policy object, and on every stdout brief. A measured cost ratio is not a savings claim.

Evidence, byte for byte from that host, is `docs/a18/live/run_2026-12-04/`. The execution note is `NOTE.md` (SHA-256 `bfb1e3b76bb2a7cbd2188716b063a4bbd9c347cbed1e71e75a3e1b03b458a8aa`). The host line is `HOST.txt` (SHA-256 `b3d9ddd261ccb266962023ce978519c3125a55b53b89b876cc18b202d33b5265`). The 2026-11-28 files are unchanged. `src/raee_reverse/path_guard.py` is unchanged.

## Host

`HOST.txt` records Linux 6.12.113+ x86_64, an 8-core Intel Xeon, Python 3.13.5, requests 2.34.2, and gcc 14.2.0. That host is not the host of the earlier target measurements. Do not treat those numbers as one run.

The endpoint was `https://api.minimaxi.com/v1/chat/completions`. T1 stayed MiniMax-M3.1-Flash. T3 stayed MiniMax-M3. There is no T2. The endpoint also listed MiniMax-M4 and other models. The call logs call only MiniMax-M3.1-Flash and MiniMax-M3. Lua 5.5 was not used. The closed Lua parse misses stay missed.

Record stamps use `+08:00`. The execution note calls that clock Asia/Hong_Kong. Dry-runs were taken first and match the frozen catalog: `executed` false, `model_calls` 0, `savings_percent` null, `stable_improvement` false.

Combined recorded list-price is 1.95610878 + 2.59348264 + 0.16702890 = 4.71662032 CNY. The caps are 12, 4, and 4 CNY. No spend guard and no wall-clock guard tripped. Cost is a list-price estimate from response usage. The key may be a plan or quota key. These files do not contain the key.

## larger-cap-zlib

`larger-cap-zlib.json` (SHA-256 `a38dd91150efec76d7b9a189566a45b0151539ca56b3f03d736c79a604a7208c`). `executed` true. `completed` true. `guard_tripped` null. `max_completion_tokens` 16000. 20 zlib tasks. Task digest `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`. Spend cap 12 CNY. Window 2026-12-04 16:54:39 to 17:10:12 +08:00. Wall 932.7328963279724 seconds. List-price 1.95610878 CNY.

Call log: 94. `finish_reason` `stop` 88, `length` 6. Length calls: `counter-adler-sum1-zero` 3, `counter-crc-linearity` 3. `retries_total` 1.

| Policy | Correct | Finished | List-price cost |
| --- | --- | --- | --- |
| fixed_high_tier | 16/20 (0.8) | 19/20 | unknown |
| fixed_economy | 19/20 (0.95) | 20/20 | 0.52295492 CNY |
| fixed_by_task_type | 13/20 (0.65) | 15/20 | unknown |
| auto_difficulty_routing | 16/20 (0.8) | 19/20 | unknown |
| auto_routing_plus_context_optimization | 14/20 (0.7) | 19/20 | unknown |

`fixed_by_task_type` left four `explain` tasks unfinished because there is no T2 profile. Four MiniMax-M3 calls failed after four `ReadTimeout`s each (`counter-adler-sum1-zero` on fixed_high_tier, fixed_by_task_type, and auto_difficulty_routing; `counter-crc-linearity` on auto_routing_plus_context_optimization). Those four policies have `total_cost` unknown, so every measured ratio against fixed_high_tier is null. The 1.95610878 CNY figure is list-price from usage on completed responses only.

## repeats-length-subset

`repeats-length-subset.json` (SHA-256 `60ba3f60396889a0564ff1172845cf55fe847005ba8601d8c9dbaa33f3331e69`). `executed` true. `completed` true. `guard_tripped` null. `max_completion_tokens` 6000. Repeats 3. Task ids, in order: `explain-adler-ff-5553`, `counter-adler-halves`, `counter-adler-sum1-zero`, `counter-crc-linearity`. Spend cap 4 CNY. Window 2026-12-04 17:10:32 to 17:26:05 +08:00. Wall 933.0844368934631 seconds. List-price 2.59348264 CNY. Call log: 65. `stop` 25, `length` 40. `retries_total` 0. Every per-repeat cost status is known.

Correct counts per repeat (4 tasks): fixed_high_tier 1, 0, 2; fixed_economy 2, 1, 2; fixed_by_task_type 1, 1, 1; auto_difficulty_routing 2, 2, 2; auto_routing_plus_context_optimization 1, 1, 0. Agreement counts: fixed_high_tier 1 agreeing / 3 disagreeing; fixed_economy 1 / 3; fixed_by_task_type 2 / 2; auto_difficulty_routing 4 / 0; auto_routing_plus_context_optimization 2 / 2. `explain-adler-ff-5553` is unfinished on every `fixed_by_task_type` repeat because there is no T2. `stable_improvement` is false. Agreement is not a savings claim.

## lua-base64-tasks

`lua-base64-tasks.json` (SHA-256 `34ef42a74ada51009c1347179bf004214694108d6890df5bf733df2e1b11c536`). `executed` true. `completed` true. `guard_tripped` null. `max_completion_tokens` 6000. Six tasks. Task digest `d683b0f2b8a563a68599cc739ad17cc5eeb140abc70c467fcff6ef12d544be8f`. Spend cap 4 CNY. Window 2026-12-04 17:26:17 to 17:26:46 +08:00. Wall 29.010201692581177 seconds. List-price 0.16702890 CNY. Call log: 29, all `stop`. `retries_total` 0.

fixed_high_tier, fixed_economy, auto_difficulty_routing, and auto_routing_plus_context_optimization are 6/6 correct and 6/6 finished. fixed_by_task_type is 5/6 because `base64-explain-encode-hi` had no T2 profile. Known costs: 0.05319216, 0.0247734, 0.0220740, 0.05175992, and 0.01522942 CNY in that policy order.

## Unverified

Whether the larger-cap timed-out requests were billed: four calls that each exhausted four `ReadTimeout`s, and one `ReadTimeout` on `counter-adler-halves` / MiniMax-M3.1-Flash that was retried and then finished with `finish_reason` `stop`. Whether list-price CNY equals the key's actual billing if the key is a plan or quota key.
