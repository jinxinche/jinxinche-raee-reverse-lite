# RAEE Reverse Lite

Introductions translated from this English page: [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md). Those files add no results. This page stays the source.

RAEE Reverse Lite is a local evidence ledger for a small reverse-engineering workflow. Version 0.1.0 records requirements, artifacts, observations, claims, retractions, and task state. It does not reimplement zlib, and a checkout of this tool is not proof that a target was improved or verified. A finished command is not a verified claim.

The method reference is [jinxinche/RAEE](https://github.com/jinxinche/RAEE) (read-only). This repository does not modify that one.

This tree ships:

- A Python CLI (`rrl` / `python3 -m raee_reverse`) and an MCP stdio server on an append-only ledger. `accepted_pass` is a derived gate, not a confidence score. `ok: true` means the command finished.
- Frozen measurements on three real targets (zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3) and a synthetic dev sample. Some one-sample bars were met. Several speed and parse goals were missed and stay missed.
- Acceptance checks that the records label as blind or not-blind, including a sealed enwik8 set and a later sealed broad set.
- A five-policy model-routing harness. The 2026-11-17 record was not executed. A 2026-11-28 live run against MiniMax (China endpoint) was executed. `savings_percent` is null in both records. Read `docs/a18/live/ROUTING_LIVE_2026-11-28.md` before quoting any number from the live run. Three labeled follow-ups were later executed on another host and recorded in `docs/a18/live/run_2026-12-04/`. `savings_percent` is null. `stable_improvement` stays false. Read `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` before quoting any number. A later local paid MiniMax run is preserved byte for byte at `docs/a18/live/run_2026-12-11/harness_rerun.json`. It is partial: `executed` true, `completed` false, `guard_tripped` `wall-clock deadline reached`, `wall_seconds` 27473.58597946167. `savings_percent` is null. `stable_improvement` is false. The cause of that overrun is not proven. A request-id timestamp decode is an inference only. Read `docs/a18/live/run_2026-12-11/PARTIAL.md`. `--record-run-diagnostics` is implemented and off by default. It records wall, monotonic, and boottime elapsed and can copy a guard-abort reason onto a row whose reason is empty. It does not rescore. This change did not send a new paid request.
- A one-sample static comparison with REA 6.9.0 in `docs/a18/REA_COMPARISON.md`. That comparison is not a suite score.

Status: 0.1.0, development status Alpha. This release is the Phase 1 foundation, not the full pipeline. Supported Python is 3.11 up to, and not including, 3.16. The core CI matrix is Linux, Windows, and macOS on 3.11 and 3.15. There are no runtime dependencies. Delivery notes, including implemented / executed / unverified / not-done distinctions, are in `docs/DELIVERY.md`.

## 简述

这是一个本地证据账本，用来记录小型逆向工程流程里的需求、产物、观察、主张、撤回和任务状态。它不重新实现 zlib，也不把命令跑完当成验证通过。方法参考是只读的 [jinxinche/RAEE](https://github.com/jinxinche/RAEE)，本仓库不修改那个仓库。

当前版本是 0.1.0（Alpha，Phase 1 基础，不是完整流水线）。账本、沙箱、门禁和若干目标上的冻结测量已经实现并执行过：有的一次性样本达标，有的目标未达标，未达标的记录保持未达标。2026-11-28 对 MiniMax（中国节点）执行过一轮五策略路由对比，`savings_percent` 仍为 null；引用其中任何数字前请先读 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`。2026-12-04 冻结了三个标注过的后续变体（更大输出上限、截断子集重复 3 次、Lua 5.4.9 与 base64 0.5.3 任务），见 `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`。这三个变体后来在另一台机器上执行，记录在 `docs/a18/live/run_2026-12-04/`，`savings_percent` 仍为 null，`stable_improvement` 仍为 false；引用其中任何数字前请先读 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`。更早的 2026-11-17 路由记录仍是未执行。2026-12-11 的一次本地付费 MiniMax 运行按原字节保存在 `docs/a18/live/run_2026-12-11/harness_rerun.json`，是部分记录：`executed` 为 true，`completed` 为 false，`guard_tripped` 为 `wall-clock deadline reached`，`wall_seconds` 为 27473.58597946167。`savings_percent` 仍为 null，`stable_improvement` 仍为 false。超时原因并未被证明。把 request id 解成时间戳只是推断。说明见 `docs/a18/live/run_2026-12-11/PARTIAL.md`。`--record-run-diagnostics` 已实现且默认关闭，不重新计分，这次也没有发出新的付费请求。完整的简体中文介绍见 `README.zh-CN.md`。完整交付说明见 `docs/DELIVERY.md`。

## Install

These commands were run on this VM with CPython 3.12.3:

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` printed `raee-reverse-lite 0.1.0`.

Python range: 3.11 up to, and not including, 3.16. The core CI matrix is Linux, Windows, and macOS on 3.11 and 3.15. Hosted results are per commit: `docs/ci/12735f05.md` is a failure, and `docs/ci/0a74bed.md`, `docs/ci/c661219.md`, `docs/ci/746addd.md`, and `docs/ci/dce3995.md` are successes for those SHAs.

There are no runtime dependencies. `pytest` is a test extra (`pip install ".[dev]"`).

## Verify

The hosted core workflow installs the package and runs:

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

The committed collection floor in `tests/COLLECTED_IDS.txt` is 200 tests. Earlier notes in this file and in `docs/DELIVERY.md` record smaller floors for those older trees, including 164 and an earlier 57-test run. Those counts stay records of those trees.

## Minimal CLI

`ok: true` means the command finished. It is not a verification pass. `rrl gate` exits 0 only when that claim's `accepted_pass` is true, and exits 2 otherwise.

This flow was run with `--root /tmp/rrl-readme`. The gate exited 2 because the new claim had no support:

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` also runs a linked observation, a passing gate, and a retraction.

## Results at a glance

These figures are already in this repository. They are one-host, one-sample or one-run results unless the linked record says otherwise. No savings percentage is claimed. `savings_percent` stays null.

| Area | Outcome in this tree | Record |
| --- | --- | --- |
| zlib LTO / closed minigzip wall-time goal | Missed. Stays missed. | `docs/evidence/zlib_enhancement.json` |
| zlib crc32 PCLMULQDQ goal | Met on one sample. `stable_improvement` is false. | `docs/evidence/zlib_crc32_goal.json`, `docs/phase4/GOAL_CRC32.md` |
| minigzip attempts 2 and 3 (sandboxed wall time) | Missed. `stable_improvement` is false. Those misses stay misses. | `docs/phase4/ATTEMPT2_RESULT.md`, `docs/phase4/ATTEMPT3_RESULT.md` |
| minigzip attempt 4 (in-process inflate/deflate) | Missed (decompress median ratio 1.1347656764517347). Changing the metric did not turn the earlier wall-time misses into passes. `stable_improvement` is false. | `docs/phase4/ATTEMPT4_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3` parse | Missed (median ratio 0.9475223614074023 against 0.90). `stable_improvement` is false. | `docs/phase4/LUA_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3 -flto` parse, 2026-12-04 | Missed on a new host (median ratio 0.9023412865685713 against 0.90). The closed `-O3` miss stays missed. `stable_improvement` is false. | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| aklomp/base64 0.5.3 README x86 codecs | Met the 0.90 bar on one sample (median ratio 0.652379288319424). `bin/base64` grew from 35568 bytes to 84720 bytes. `stable_improvement` is false. | `docs/phase4/BASE64_RESULT.md` |
| Held-out zlib inputs | Recorded as a pass. Not blind. | `targets/zlib/NON_BLIND.md`, `docs/evidence/held_out_check.json` |
| Canterbury published-corpus check | Recorded as a pass. Not blind. Expected gzip bytes are not stored. | `targets/zlib/published_acceptance/` |
| enwik8 acceptance | Sealed before the frozen binaries were run. `blind` is true. | `docs/evidence/BLIND_ACCEPTANCE.md` |
| Broad blind set (SQLite 3.54.1 Linux x64 tools and NIST STS 2.1.2 data) | Sealed before those candidates were run. The enwik8 records are unchanged. Canterbury stays `blind` false. | `targets/zlib/blind_broad/` |
| Five-policy routing, 2026-11-17 | Not executed. `executed` false. `savings_percent` null. | `docs/a18/routing_comparison_2026-11-17.json` |
| Five-policy routing, 2026-11-28, MiniMax China endpoint | Executed: 20 zlib tasks, one run per policy, models M3.1-Flash and M3, no T2. `executed` true. `savings_percent` null. Read the linked note before quoting any number. | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| Five-policy routing variants, recorded 2026-12-04 | Executed on another host at checkout `3018173`. Combined list-price 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Read the linked note before quoting any number. | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/run_2026-12-04/` |
| Five-policy routing, local paid MiniMax run preserved from 2026-12-11 | Partial. `executed` true. `completed` false. `guard_tripped` is `wall-clock deadline reached`. `wall_seconds` is 27473.58597946167. `savings_percent` null. `stable_improvement` false. The overrun cause is not proven. | `docs/a18/live/run_2026-12-11/harness_rerun.json`, `docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | Implemented. Off by default. Records wall, monotonic, and boottime elapsed, and copies a guard-abort reason onto an empty-reason row. It does not rescore. No new paid request was sent. | `src/raee_reverse/live_routing.py`, `tools/run_live_routing.py` |
| REA 6.9.0 | One-sample static comparison, not a suite score. A 2026-11-17 runtime run scored four pairs and is not a ranking. | `docs/a18/REA_COMPARISON.md`, `docs/a18/REA_RUNTIME_2026-11-17.md` |
| Standard stress tier | An earlier load remains a failure. A later run passed the declared floors. | `docs/a19/standard_tier.json`, `docs/a19/standard_tier_v3.json` |
| Extended stress tier | Passed the floors declared in `docs/a19/EXTENDED_TIER_BUDGET.md`. The earlier standard-tier failures stay failures. | `docs/a19/extended_tier.json` |
| Rizin function-list parity, 2026-12-04 | Executed on this host. Not identical. `accepted_pass` is false. `savings_percent` is null. The closed radare2 miss stays a miss. | `docs/evidence/engine_parity_rizin.json` |

Unverified, among other items listed in `docs/DELIVERY.md` and the live routing notes: whether the larger-cap variant's timed-out requests were billed, and whether list-price CNY equals actual billing if the key is a plan or quota key. The three variant runs are recorded in `docs/a18/live/run_2026-12-04/`. `savings_percent` is null. No savings figure is claimed. There is no T2 model, so the by-task-type policy could not serve `explain` tasks. An earlier slice had no `rizin` on `PATH`. On 2026-12-04 this host installed rizin 0.8.2 from the official OBS repository and ran the existing backup-engine comparison: `parity_executed` true, `identical` false, `accepted_pass` false, `savings_percent` null. `docs/evidence/engine_parity_rizin.json`.

## Where evidence lives

- Delivery and four-way status: `docs/DELIVERY.md`.
- How the evidence model works: `docs/RAEE_IN_THIS_SYSTEM.md`.
- Target pins and phase notes: `docs/phase0/`, `docs/phase2/`, `docs/phase4/`.
- Frozen measurement records: `docs/evidence/`.
- REA and routing records: `docs/a18/`, with the live MiniMax run under `docs/a18/live/`.
- Stress-tier records: `docs/a19/`.
- Hosted CI notes for recorded SHAs: `docs/ci/`.
- Task graph: `docs/tasks/graph.json`. One agent wrote those states. A scheduler `SUCCEEDED` is not `accepted_pass`.
- Optional isolation, engine, and compiler checks: `docs/optional/CHECKS.md`.
- Layout: `src/raee_reverse/` (library and CLI), `tools/` (measurement and check scripts), `tests/` (core suite), `targets/` (pinned trees and acceptance sets), `config/` (model profiles and prices), `generated/` and `repro/` (baselines).

## What was executed

- Phase 0 notes: `docs/phase0/`.
- `python3 -m pip install .` and `python3 -m pytest -q` on this VM after the ledger change: 57 passed in 6.49s.
- Synthetic ELF plus headless Ghidra 12.2: `docs/phase2/DEV_SAMPLE.md`.
- zlib 1.4 sandbox build and sealed surfaces: `docs/phase2/ZLIB.md`. Acceptance is non-blind.
- Compatible baseline: `generated/zlib-baseline/`. It matched the sealed surfaces. Reproduction copy: `repro/zlib-baseline/`.
- LTO candidate missed the frozen speed goal: `docs/evidence/zlib_enhancement.json`. That goal stays missed.
- A separate crc32 goal is in `docs/phase4/GOAL_CRC32.md`. Its measurement is `docs/evidence/zlib_crc32_goal.json`.
- Minigzip attempt 2 missed the same wall-time bar: `docs/phase4/ATTEMPT2_RESULT.md`. `stable_improvement` is false.
- Minigzip attempt 3 missed that bar again: `docs/phase4/ATTEMPT3_RESULT.md`. Decompress median ratio 0.9977490944434495. `stable_improvement` is false.
- Two later real targets, pinned before they were built: Lua 5.4.9 `luac -p` and aklomp/base64 0.5.3. They are not the synthetic dev sample. Notes: `docs/phase2/LUA.md` and `docs/phase2/BASE64.md`.
- The Lua `-O3` parse goal missed: median ratio 0.9475223614074023 against 0.90. `docs/phase4/LUA_RESULT.md`. `stable_improvement` is false.
- Lua parse attempt 2, frozen in `ac928b6c79deac755c7cf39422c88ec164752af9` before the build, missed on this host: median ratio 0.9023412865685713 against 0.90. Correct. `stable_improvement` is false. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. The closed `-O3` miss stays missed.
- The base64 x86-codec goal met its 0.90 bar on one sample: median ratio 0.652379288319424. `bin/base64` grew from 35568 bytes to 84720 bytes. `docs/phase4/BASE64_RESULT.md`. `stable_improvement` is false.
- Minigzip attempt 4 clocks in-process inflate and deflate instead of sandboxed wall time: `docs/phase4/ATTEMPT4_RESULT.md`. Decompress median ratio 1.1347656764517347. The earlier wall-time misses stay misses. `stable_improvement` is false.
- REA 6.9.0 static comparison: `docs/a18/REA_COMPARISON.md`. The 2026-11-15 runtime attempt did not become a comparison. A 2026-11-17 run scored four pairs and is not a ranking: `docs/a18/REA_RUNTIME_2026-11-17.md`.
- The five routing policies were not executed. `docs/a18/routing_comparison_2026-11-17.json` has `executed` false and `savings_percent` null.
- Update 2026-11-28: a live five-policy comparison was run against MiniMax (China endpoint, models M3.1-Flash and M3, no T2) on 20 zlib tasks, one run per policy. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` has `executed` true and `savings_percent` null. Read `docs/a18/live/ROUTING_LIVE_2026-11-28.md` before quoting any number. The 2026-11-17 record above is unchanged.
- Update 2026-12-04: three labeled MiniMax follow-ups were frozen before any request. `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`. They were later executed on another host at checkout `3018173ddc9b03795d40bb255b12d438d53538f5` and recorded in `docs/a18/live/run_2026-12-04/`. Combined list-price 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Read `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` before quoting any number.
- Update 2026-12-11: a local paid MiniMax run is preserved byte for byte at `docs/a18/live/run_2026-12-11/harness_rerun.json` (SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`). Partial: `executed` true, `completed` false, `guard_tripped` `wall-clock deadline reached`, `wall_seconds` 27473.58597946167, deadline 90 minutes, list-price field 2.20747270 CNY, `unknown_cost_calls` 3. `savings_percent` null. `stable_improvement` false. The overrun cause is not proven. A request-id timestamp decode is an inference only. `docs/a18/live/run_2026-12-11/PARTIAL.md`. This repository did not send that request again. `--record-run-diagnostics` is implemented, off by default, and was not used on that preserved record. It does not rescore.
- Standard stress tier: the stopped load remains a failure in `docs/a19/standard_tier.json`. A later run passed the declared floors: `docs/a19/standard_tier_v3.json`.
- Held-out zlib inputs are in `targets/zlib/held_out/`. They are not blind. `targets/zlib/NON_BLIND.md` is unchanged.
- The Canterbury corpus under `targets/zlib/published_acceptance/` is a separate check. It is not blind. Expected gzip bytes are not stored.
- The enwik8 check under `targets/zlib/blind_acceptance/` was sealed before the frozen binaries were run. `blind` is true. Result: `docs/evidence/BLIND_ACCEPTANCE.md`. The MIT license does not cover `enwik8.zip`.
- A second blind set is under `targets/zlib/blind_broad/`: the SQLite 3.54.1 Linux x64 tools and the NIST STS 2.1.2 data files. It was sealed before those candidates were run. The enwik8 records are unchanged. The Canterbury set remains `blind` false. The MIT license does not cover those zips.
- Extended stress tier passed the floors declared in `docs/a19/EXTENDED_TIER_BUDGET.md`. The earlier standard-tier failures stay failures. Result: `docs/a19/extended_tier.json`.
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` chose `deterministic_tool` at T0. `accepted_pass` in that result was false. Record id `d5ead1c546af4d1398f43f7daf259908`.
- Network isolation for target runs is probed in order: `unshare -rn`, `bwrap --unshare-net` when installed, then a seccomp filter that returns EPERM from `socket()` unless the domain is `AF_UNIX`. On this host `unshare -n` still exits with `Operation not permitted`. `unshare -rn` was confirmed: a loopback connect succeeded outside it and failed inside it with errno 101. `network_isolated` is true and `network_namespace` is true for that run. `bwrap` and seccomp were not tried after that confirmation. Record: `docs/evidence/network_isolation.json`.
- Backup engine: `r2pipe` 2.1.0 driving `radare2` 5.5.0. `rizin` was not on `PATH`. `apt-cache show rizin` reports no package. `angr` was not installed and was not selected. The rebuilt `minigzip` sha256 matches the pinned Ghidra binary. Normalized function lists are not identical: 7 names only in the Ghidra export, 6 only in radare2, 162 raw entry disagreements, 0 raw entry matches. 132 single-address disagreements are `0x100000` (1048576), which is the gap between Ghidra's addresses and the ELF vaddrs. radare2's program entry matches the ELF header. After subtracting that constant, 132 addresses match and 30 entry disagreements remain. `accepted_pass` is false. `docs/evidence/engine_parity_zlib.json`.
- Rizin, 2026-12-04: Ubuntu 24.04.5 has no `rizin` package. `rizin` 0.8.2-1 from the official OBS repository `home:RizinOrg` for `xUbuntu_24.04` was installed and ran (`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`). radare2 was not installed, so the existing locator selected rizin through r2pipe 2.1.0. The rebuilt `minigzip` sha256 matches the pinned Ghidra binary. Normalized function lists are not identical: 12 names only in the Ghidra export, 11 only in rizin, 157 raw entry disagreements, 0 raw entry matches. 127 single-address disagreements are `0x100000` (1048576). rizin's program entry matches the ELF header. After subtracting that constant, 127 addresses match and 30 entry disagreements remain. `identical` stays false. `accepted_pass` is false. `savings_percent` is null. The radare2 record was not relabeled. `docs/evidence/engine_parity_rizin.json`.
- gcc 13.3.0 and clang 18.1.3 built zlib 1.4 `minigzip` with requested CFLAGS `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN`. Gzip stdout was identical for empty, `abc`, `hello`, and a 4096-byte input. `identical` is true. `accepted_pass` is false. `docs/evidence/compiler_gzip_bytes.json`.
- The three records are summarized in `docs/optional/CHECKS.md`.

Task states: `docs/tasks/graph.json`. One agent wrote them. A scheduler `SUCCEEDED` is not `accepted_pass`.
