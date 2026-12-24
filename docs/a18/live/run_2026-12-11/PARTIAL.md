# Partial MiniMax live run, 2026-12-11

`harness_rerun.json` in this directory is a local paid MiniMax run. It is preserved byte for byte. It was not rewritten, rescored, or re-sent. SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`. This label is separate from that file.

**Partial.** `executed` is true. `completed` is false. `guard_tripped` is `wall-clock deadline reached`. `wall_seconds` is 27473.58597946167. `deadline_minutes` is 90. `savings_percent` is null. `stable_improvement` is false. `variant_id` is null. `labeled_variant` is false. The task file is `docs/a18/live/tasks_2026-11-28.json`, 20 tasks, SHA-256 `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`.

Recorded request settings: `max_completion_tokens` 16000, `connect_timeout` 10, `read_timeout` 400, `retries` 3, `missing_tier_fallback` `T1`, `length_as_unfinished` true. The list-price field `total_list_price_cost_cny_all_policies` is `2.20747270`. `unknown_cost_calls` is 3. `known_cost_lower_bound_cny` is `2.20747270`. That lower bound is not a savings figure. `measured_cost_ratio_vs_fixed_high_tier` is not a savings claim: `fixed_high_tier` is `1`, `fixed_by_task_type` is `0.5626990339580518775305836046`, `auto_difficulty_routing` is `0.9197915644908261321403682882`, and `fixed_economy` and `auto_routing_plus_context_optimization` are null.

Started `2026-12-10T16:38:15Z` (`2026-12-11T00:38:15+08:00`). Finished `2026-12-11T00:16:08Z` (`2026-12-11T08:16:08+08:00`). The record's environment line is `Linux-6.12.115+-x86_64-with-glibc2.41`, Python 3.13.5, requests 2.34.2. T1 is MiniMax-M3.1-Flash. T3 is MiniMax-M3. There is no T2 profile. The endpoint listed other model ids. This note does not claim those other models were called.

Recorded correct-completion rates on the unfinished run: `fixed_high_tier` 0.85, `fixed_economy` 0.85, `fixed_by_task_type` 0.95, `auto_difficulty_routing` 0.75, `auto_routing_plus_context_optimization` 0.8. Three rows have an empty `reason` and a final call error containing `aborted before request: wall-clock deadline reached`: `fixed_economy` / `counter-adler-sum1-zero`, `fixed_economy` / `counter-crc-linearity`, and `auto_routing_plus_context_optimization` / `counter-crc-linearity`. Other unfinished rows already carry `finish_reason length`. This note does not change those scores. The JSON field `counts_as_project_comparison` is true. That field is not a savings claim and does not set `stable_improvement`.

**Not proven.** The file says the wall-clock guard tripped and the recorded wall time is far above 90 minutes. It does not establish why. A decode of a request id as a timestamp is an inference only. It is not a demonstrated cause, and this note does not use one.

**Unverified.** Whether the list-price field equals an invoice, and whether the aborted calls were billed. The key may be a plan or quota key. The key value is not in this note or in `harness_rerun.json`.

**Not done.** No savings percentage. `savings_percent` stays null. `stable_improvement` stays false. The preserved record has no `clock_diagnostics` field. `--record-run-diagnostics` was not on this run. This repository did not send a new paid request to finish it.
