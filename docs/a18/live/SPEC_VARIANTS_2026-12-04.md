# Live routing variants: frozen spec (2026-12-04)

This file is committed before any model request for these variants. It does not edit `docs/a18/live/SPEC.md`, `docs/a18/live/tasks_2026-11-28.json`, `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, or `docs/a18/live/routing_live_minimax_cn_2026-11-28.json`. Those four files, and `src/raee_reverse/path_guard.py`, stay byte-identical. Their SHA-256 values are in `docs/a18/live/variants_2026-12-04.json` (SHA-256 `eab8069ba9307bb5b9d515e99c202806ce91a1d03105dd204beeb51a708c82d8`). The runner refuses a labeled variant if any of those hashes change.

The 2026-11-28 five-policy run remains a closed record. Its own note said 11 responses ended with `finish_reason` `length` at `max_completion_tokens` 6000, and that a larger cap, other tasks, or repeated runs were not run. This file pre-declares three labeled follow-ups. It does not report their results. `savings_percent` stays null. `stable_improvement` stays false. A ratio of measured totals is not a savings claim.

No live request was sent to write this file. The runner reads the API key only from the environment variable named by `--key-env` (default `MINIMAX_API_KEY`). There is no key flag, no key file, and the dry-run path does not put the key in its output.

## Shared rules

- Endpoint: `https://api.minimaxi.com/v1/chat/completions`.
- Tier map, unchanged: T1 = MiniMax-M3.1-Flash, T3 = MiniMax-M3. There is no T2. No model is invented for T2. A later public page also lists MiniMax-M4. This spec does not add M4 and does not move either tier.
- The five policies are the ones in `src/raee_reverse/routing_compare.py`: `fixed_high_tier`, `fixed_economy`, `fixed_by_task_type`, `auto_difficulty_routing`, `auto_routing_plus_context_optimization`. `fixed_by_task_type` still has no profile for `explain` tasks.
- Request shape matches the closed spec: one user message, provider default thinking and temperature, no other tuning. `<think>` blocks and code fences are stripped the same way. Thinking is not disabled. `reasoning_effort` is not set.
- Upgrade rule is unchanged: `max_upgrades` 1, to the next available tier.
- Metrics stay the 15 in `routing_compare.summarize`. Token counts come from response `usage`. Cost is tokens times the CNY list prices in `config/live/minimax_cn_prices.json`. Currency stays CNY.
- `savings_percent` is null on every new record. `stable_improvement` is false on every new record. The runner does not set either from a result.
- Cost is a list-price estimate. The key used for the closed run has the `sk-cp` prefix and may be a plan or quota key rather than CNY billing. That note is already in `config/live/minimax_cn_prices.json`. These variants do not change it.
- Hard list-price spend cap across the three variants: 20 CNY. The per-variant caps below sum to 20 and are not a pool. A later operator does not move an unused remainder from one variant to another after seeing a result. Wall-clock cap: 90 minutes per variant, also not pooled. Run one variant at a time. The guards are per process, so two variants at once can pass 20 CNY before either guard sees the other. If a guard trips, that variant's record is partial with `completed` false.
- Per variant: `larger-cap-zlib` 12 CNY, `repeats-length-subset` 4 CNY, `lua-base64-tasks` 4 CNY.

## Output cap source

China OpenAPI document `https://platform.minimaxi.com/docs/api-reference/text/api/openapi-chat-openai.json`, retrieved 2026-12-04T07:41:15Z, SHA-256 `12ab0a22c032883da608b3d37aa8bfb0665e888d44946c884bdfac0badb216c5`. The `max_completion_tokens` description says, for MiniMax-M3.1-Flash and MiniMax-M3, recommended value 131072 (128K) and maximum 524288 (512K). The human page is `https://platform.minimaxi.com/docs/api-reference/text-chat-openai`. The English page `https://platform.minimax.io/docs/api-reference/text-chat-openai` stated the same recommended value and the same maximum for those two models on the same day. That English page is not the hashed file.

Chosen request cap for the larger-cap variant: **16000**. It is above the closed 6000 cap, below the documented maximum, and inside the documented range (minimum 1). It is not the recommended 131072.

Why 16000, and not 131072: the closed call log has 11 `finish_reason` `length` responses, 10 of them MiniMax-M3 and 1 MiniMax-M3.1-Flash, with `reasoning_tokens` from 5917 to 6001. At the recorded list prices, growing those 11 completions from 6000 to 16000 tokens is 10 × 10000 × 8.40 / 1000000 + 1 × 10000 × 4.00 / 1000000 = 0.88 CNY of extra output. Added to the closed run's list-price total of 1.67128332 CNY, that is 2.55128332 CNY if nothing else grows. One MiniMax-M3 completion at the documented recommended 131072 tokens is 131072 × 8.40 / 1000000 = 1.1010048 CNY of output before input tokens. A full matrix at that recommended cap can exhaust the 20 CNY combined cap. 16000 leaves 10000 tokens past the observed 6000-token thinking length, which is enough to test whether those truncated answers complete. The variant's own cap of 12 CNY can still stop the run if every call fills 16000 tokens. That stop is a partial record, not a reason to raise the cap after the fact.

Provider default thinking stays on. Turning thinking off would change the question the closed run actually asked.

## Variant larger-cap-zlib

One change from the closed run: `max_completion_tokens` 16000. Same task file `docs/a18/live/tasks_2026-11-28.json`, SHA-256 `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`. The file is not copied and not edited. 20 tasks, one run, five policies. Spend cap 12 CNY. Wall clock 90 minutes.

```bash
python3 tools/run_live_routing.py OUTPUT.json --variant larger-cap-zlib --key-env MINIMAX_API_KEY
```

## Variant repeats-length-subset

Repeat count 3, chosen here, before any new response. The subset is the four task ids that the closed call log records with `finish_reason` `length`. In task-file order:

1. `explain-adler-ff-5553` (1 length response in the closed log)
2. `counter-adler-halves` (2)
3. `counter-adler-sum1-zero` (5)
4. `counter-crc-linearity` (3)

That is 11 responses. The closed note calls these counterexample and long-arithmetic tasks. `counter-adler-collision` and the other explain tasks did not record `finish_reason` `length` in that log, so they are not in this subset. The full 5 × 20 matrix is not multiplied by 3.

Same task file and the same digest as above. `max_completion_tokens` stays 6000 so this variant is not confounded with the cap change. Five policies. Spend cap 4 CNY. Wall clock 90 minutes. Repeats run in order inside each policy. Policies still run in parallel, as in the closed run.

Stability protocol, pre-declared, and not a result: for each policy and each of the four task ids, `agree` is true only when the three `correct` booleans are equal. The record stores those booleans and the agreeing and disagreeing counts. `stable_improvement` stays false. Agreement is not an improvement, not a ranking, and not a savings claim. The runner never sets `stable_improvement` true. One repeat does not apply this comparison.

```bash
python3 tools/run_live_routing.py OUTPUT.json --variant repeats-length-subset --key-env MINIMAX_API_KEY
```

## Variant lua-base64-tasks

New tasks in `docs/a18/live/tasks_lua_base64_2026-12-04.json`, SHA-256 `d683b0f2b8a563a68599cc739ad17cc5eeb140abc70c467fcff6ef12d544be8f`, built by `tools/build_live_routing_tasks_lua_base64.py`. Six tasks, three from each pin. Expected answers come from the pinned sources. None come from a model.

- Lua pin: `targets/lua/dist/lua-5.4.9.tar.gz`, SHA-256 `2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6`, tag 5.4.9. Lua 5.5 is not substituted.
- base64 pin: `targets/base64/dist/base64-0.5.3.tar.gz`, SHA-256 `74f83a5396660dfe5a09f0339982c03c44ef018e459a8bfcde8b31ca7444aa42`, tag v0.5.3.

| Task | Target | Type | Oracle |
| --- | --- | --- | --- |
| `lua-locate-version-release-num` | lua | locate | int 50409, from `LUA_VERSION_NUM` 504 and `LUA_VERSION_RELEASE_NUM` = that value times 100 plus 9 |
| `lua-structure-debug-members` | lua | structure | int 17, data members of `struct lua_Debug` including `i_ci` |
| `lua-conflict-version-notes` | lua | conflict | set `B`. Note A says 504, note B says 509, note C says the release string 9 and 504. Only B disagrees with `lua.h` |
| `base64-locate-force-plain` | base64 | locate | int 8, `BASE64_FORCE_PLAIN` is `(1 << 3)` |
| `base64-structure-state-members` | base64 | structure | int 4, data members of `struct base64_state` |
| `base64-explain-encode-hi` | base64 | explain | text `aGk=`, alphabet `base64_table_enc_6bit` plus the `=` padding in `base64_stream_encode_final`, for ASCII `hi` |

This variant does not time `luac -p`, does not rebuild Lua or base64, and does not reopen the closed Lua parse misses in `docs/phase4/LUA_RESULT.md` and `docs/phase4/LUA_ATTEMPT2_RESULT.md`. Those misses stay missed.

`max_completion_tokens` stays 6000 so the new tasks are not confounded with the cap change. One run. Five policies. The explain task still has no T2 profile. Spend cap 4 CNY. Wall clock 90 minutes. The pins are in the tree, so this variant is runnable.

```bash
python3 tools/run_live_routing.py OUTPUT.json --variant lua-base64-tasks --key-env MINIMAX_API_KEY
```

## What a later run must not do

- Do not pass `--max-completion-tokens`, `--tasks`, `--repeats`, `--task-ids`, `--spend-cap-cny`, `--deadline-minutes`, or `--limit-tasks` together with `--variant`. The runner exits if those overrides are present. An unlabeled command may use the flags, and that command is not one of these three variants.
- Do not set `savings_percent`. Do not set `stable_improvement` true from the repeat counts.
- Do not edit the closed 2026-11-28 files or `src/raee_reverse/path_guard.py`.
- `--dry-run` prints the resolved plan and exits. It does not call the endpoint. It is not a result.
