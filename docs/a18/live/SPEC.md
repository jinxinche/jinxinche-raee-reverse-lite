# Live five-policy routing comparison: frozen spec (2026-11-28)

This file is written and committed before any model request is sent. It does not replace or edit `docs/a18/routing_comparison.json`, `routing_comparison_2026-11-15.json`, or `routing_comparison_2026-11-17.json`.

## What is compared

The five policies are the ones in `src/raee_reverse/routing_compare.py`, run by its unchanged `run_policy`:
`fixed_high_tier`, `fixed_economy`, `fixed_by_task_type`, `auto_difficulty_routing`, `auto_routing_plus_context_optimization`.

## Endpoint and models

- Endpoint: `https://api.minimaxi.com/v1/chat/completions` (OpenAI-style, China region). The global host `api.minimax.io` rejected this key with HTTP 401 (code 2049) on 2026-11-28, so the China host is pinned.
- `GET /v1/models` on that host lists MiniMax-M3.1-Flash, MiniMax-M3, MiniMax-M2.7, MiniMax-M2.7-highspeed, M2.5, M2.5-highspeed, M2.1, M2.1-highspeed, M2. MiniMax's China model page lists only M3.1-Flash and M3 as current text models and says M2.5/M2.7 are routed to M3.1-Flash for plan keys, so those are not a separate tier.
- Tier map (by list price, not a verified capability ranking; `calibrated` false): T1 = MiniMax-M3.1-Flash, T3 = MiniMax-M3. **There is no T2.** No model is invented for T2. Tasks whose policy asks for T2 (`fixed_by_task_type` on `explain` tasks) therefore have no profile and stay unfinished, exactly as `run_policy` records it.
- Capability sets per tier are copied from `config/model_profiles.json` (T1: locate, structure, local_explain; T3: conflict, call_graph, counterexample, explain, test_gen). They decide eligibility in `route`.
- Request: one user message, `max_completion_tokens` 6000, provider default thinking and temperature, no other tuning. `<think>` blocks and code fences are stripped and a non-string `answer` is converted to text before the harness parses it. Nothing else is changed.
- Per request: connect timeout 10 s, read timeout 150 s, up to 3 retries with 2/4/8 s backoff on timeouts, connection errors, 429 and 5xx. HTTP 400/401/403/404 are not retried. Failed attempts carry no usage and count as zero tokens; this is unverified against MiniMax's billing.

## Tasks

`docs/a18/live/tasks_2026-11-28.json`, SHA-256 `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`, built by `tools/build_live_routing_tasks.py` from the pinned `targets/zlib/dist/zlib-1.4.tar.gz` (SHA-256 `02dd1597…ad584`). 20 tasks, 4 per type: locate, structure, explain, conflict, counterexample. Every expected answer comes from the pinned source or the Python standard library `zlib`; none comes from a model. Counterexample tasks are checked by running the claim on the submitted bytes. The model answer is never ground truth.

- `fixed_high_tier`, `fixed_economy`, `fixed_by_task_type`, `auto_difficulty_routing` send the raw prompt: the question plus whole source files (line numbered).
- `auto_routing_plus_context_optimization` sends `compress_context(...)["kept"]` as JSON: the question, the answer format, and a hand-selected line range of the same source. **The saving of this policy depends on how the raw prompt and the excerpt were authored. It is not a general estimate.**
- Upgrade rule is the harness rule: after a failed independent check, one upgrade to the next available tier (`max_upgrades` 1). With T1 and T3 only, T1 failures upgrade to T3; T3 has nowhere to go.
- Each task is run once per policy. This is a 20-task, single-run, non-seeded sample. Differences of a few tasks are noise and carry no significance claim.

## Metrics and cost

Metrics are the 15 in `routing_compare.summarize`. Token counts come from the response `usage`: input = `prompt_tokens` minus cached tokens, other billed = cached tokens (cache-read price), output = `completion_tokens` (includes reasoning tokens). Cost = tokens × public CNY price from `config/live/minimax_cn_prices.json` (source URL, retrieval time and page hash recorded there). Currency stays CNY. Prompt caching can lower later calls on the same prompt, and policies run in parallel threads, so the cached share per policy is order dependent. The record therefore also reports a second cost with all prompt tokens at the input price.

`savings_percent` stays null. A ratio of measured totals is not a savings claim. Latency is wall time per call including retries, measured with 5 policies running concurrently, so it is not an isolated latency.

## Limits

- Spend cap ¥20 (list-price estimate) and a 90 minute wall clock. If either is reached the record is written as partial with `completed` false.
- The key has the `sk-cp` prefix and may be a plan key whose real deduction is quota, not CNY.
- Rate limiting, provider-side routing of model names, and whether MiniMax-M3 is billed as listed for this key are unverified.
