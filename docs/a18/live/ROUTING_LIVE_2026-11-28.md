# Live five-policy routing comparison, 2026-11-28

Record: `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` (`executed` true, `completed` true, `savings_percent` null). Spec frozen before any request: `docs/a18/live/SPEC.md` (commit 9e48ba4). The 2026-11-15 and 2026-11-17 unexecuted records are unchanged.

## Setup

- Endpoint `https://api.minimaxi.com/v1/chat/completions` (the global host rejected the key with 401). Models: T1 MiniMax-M3.1-Flash, T3 MiniMax-M3. **There is no T2**, and no model was invented for it.
- Prices: MiniMax China pricing page, https://platform.minimaxi.com/docs/guides/pricing-paygo, retrieved 2026-11-28T10:53:38Z (18:53 +08:00), page SHA-256 `c64641b0…f64a`. CNY per million tokens: M3.1-Flash 1.00 in / 4.00 out / 0.10 cache read; M3 2.10 / 8.40 / 0.42 (the page's permanent 50% off price). Currency stays CNY.
- 20 tasks from the pinned zlib 1.4 source (4 each: locate, structure, explain, conflict, counterexample), one run per policy, 5 policies in parallel. Answers are checked by deterministic oracles, not by a model.
- Run window 2026-11-28 18:55:32 to 19:32:54 +08:00 (2242 s). 97 requests, 4 retried timeouts, `max_completion_tokens` 6000.

## Results (real, one run, n=20 per policy)

| Policy | Requests | Correct | Unfinished | Input / cached / output tokens | Cost (CNY, list price) | Median / p95 call latency (s) |
|---|---|---|---|---|---|---|
| fixed_high_tier (M3) | 20 | 18/20 (0.90) | 0 | 99,598 / 100,746 / 24,212 | 0.4548 | 3.6 / 46.4 |
| fixed_economy (M3.1-Flash, upgrade on failure) | 22 | 18/20 (0.90) | 1 | 148,503 / 54,425 / 27,429 | unknown (one call timed out, usage missing); 0.2927 for the 21 known calls | 4.3 / 222.2 |
| fixed_by_task_type | 16 | 15/20 (0.75) | 4 (+1 empty) | 154,143 / 25,349 / 14,350 | 0.3569 | 3.0 / 39.0 |
| auto_difficulty_routing | 20 | 13/20 (0.65) | 0 | 82,521 / 117,854 / 21,261 | 0.3145 | 3.3 / 59.4 |
| auto_routing_plus_context_optimization | 20 | 14/20 (0.70) | 0 | 7,157 / 3,353 / 28,890 | 0.2523 | 2.8 / 53.2 |

Total list-price cost across the five policies is ¥1.6713, plus about ¥0.02 for a 2-task pre-run check and the earlier smoke calls. This is a list-price equivalent. The key has the `sk-cp` prefix and may be a plan key whose real deduction is quota.

Cost per correct answer (policies with a known total): fixed_high_tier 0.0253, fixed_by_task_type 0.0238, auto_difficulty_routing 0.0242, auto_routing_plus_context_optimization 0.0180. Measured cost ratios against fixed_high_tier on this run: by_task_type 0.78, auto 0.69, auto + context 0.55 (all-prompt-tokens-at-input-price variant is in the JSON). These are ratios of measured totals, not a savings claim.

Correct by task type (fixed_high_tier / fixed_economy / by_task_type / auto / auto+context): locate 4/4/4/4/4, structure 4/4/4/4/4, conflict 4/4/4/4/4, explain 4/4/0/1/2, counterexample 2/2/3/0/0.

## What the numbers do and do not say

- Price order is not capability order. On this set M3 (T3) was not better than M3.1-Flash (T1): fixed_economy matched fixed_high_tier at 18/20. Policies that sent explain and counterexample tasks to M3 lost accuracy.
- Many failures are budget truncation, not wrong answers. 11 responses ended with `finish_reason` "length" at the 6000 token cap (almost all M3 on counterexample and long-arithmetic tasks), leaving an empty answer. That is a result under the frozen setting. A larger cap might change the ranking; it was not run. Empty answers also inflate `unsupported_conclusion_rate`.
- `fixed_by_task_type` has 0/4 on explain only because T2 does not exist, so no model was called for those tasks. That is a missing tier, not a policy result.
- `auto_routing_plus_context_optimization` input tokens are low because the raw prompts contain whole source files and the compressed prompt contains a hand-selected excerpt. That saving comes from how the prompts were authored and is not a general estimate. Its prompt is also a JSON bundle rather than the raw text, so its accuracy and the other policies' are not on identical prompts.
- Prompt caching made input vs cached tokens differ by policy and run order, with policies in parallel. Latency is measured under that concurrency and includes retries, so it is not an isolated latency.
- 20 tasks, one run, no seeds. A gap of a few tasks is noise.

## Unverified and not done

- Whether timed-out requests (4 retried, 1 call failed after 4 timeouts in fixed_economy) were billed by MiniMax.
- Whether the key's real billing is plan quota or CNY, and whether M3 is billed at the listed price for this key.
- Whether the same routing holds with a larger output cap, other tasks, other targets, or repeated runs.
- No savings percentage is claimed and none is derived.
