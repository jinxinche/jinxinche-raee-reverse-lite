# Delivery report

One agent. The speed goal in `docs/phase4/GOAL.md` stays closed and missed. A different crc32 goal was frozen in `docs/phase4/GOAL_CRC32.md` before its measurement. A second minigzip wall-time goal was frozen in `docs/phase4/GOAL_MINIGZIP_ATTEMPT2.md` before its candidate was built. That attempt is closed as missed.

## Two more real targets

Pinned in `782cd114e8a4a19a801cca5652c187f5f0e33304` before either program was built. Goals frozen in `39ee2082521a5ef6944330e4f3a63cb43e9fbcfb` before either candidate was built. These are not the synthetic dev sample in `samples/dev/checksum_cli.c`. zlib evidence was not edited. Ghidra was not installed, so static decompilation is not done.

| Target | Why | Pin | Goal | Result |
| --- | --- | --- | --- | --- |
| Lua 5.4.9 `luac -p` | MIT language front end, not a compressor | `https://www.lua.org/ftp/lua-5.4.9.tar.gz` SHA-256 `2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6` | in-process `luaL_loadbuffer`, candidate `make linux MYCFLAGS=-O3`, ratio ≤ 0.90 | missed. Median 14706541 / 15521049 = 0.9475223614074023. Correct. `stable_improvement` false. |
| aklomp/base64 0.5.3 | BSD-2-Clause encoder, not a compressor | `https://github.com/aklomp/base64/archive/refs/tags/v0.5.3.tar.gz` SHA-256 `74f83a5396660dfe5a09f0339982c03c44ef018e459a8bfcde8b31ca7444aa42` | in-process `base64_encode` with flags 0, candidate is the README x86 codec line, ratio ≤ 0.90 | met on this one sample. Median 2764818 / 4238053 = 0.652379288319424. Encoded bytes matched. `bin/base64` grew from 35568 to 84720 bytes. `stable_improvement` false. |

jq 1.x and Lua 5.5.1 were not substituted after these numbers.

## Lua parse attempt 2, 2026-12-04

A new goal was frozen in `ac928b6c79deac755c7cf39422c88ec164752af9` before its candidate was built. It does not change the row above. The candidate is `make linux MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto` on this host (`Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64`), not a re-run of `MYCFLAGS=-O3` and not a comparison against that row's baseline. Median 14188187 / 15723748 = 0.9023412865685713 against 0.90. Correct. `enhancement_met` false. `stable_improvement` false. `attempt_status` `closed_missed`. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. `docs/evidence/lua_parse_attempt2.json`. The closed miss stays missed. Lua 5.5.x was not substituted. `savings_percent` was not computed.

On this slice, after that measurement, `python3 -m pip install ".[dev]"` and `python3 -m pytest -q --tb=line` : 164 passed in 10.00s. `python3 tools/check_collection_floor.py` printed `collection floor matches 164 tests`.

## Rizin engine parity, 2026-12-04

Ubuntu 24.04.5 on this host (`Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64`) has no `rizin` package. Before the install, `apt-cache show rizin` exited 100: `E: No packages found`. The Ubuntu package lists still contain no `Package: rizin`. The official page `https://rizin.re/install/` says to use the OBS instructions when the distribution does not ship rizin. The OBS HTML page returned HTTP 403 from this host. The repository that page names, `home:RizinOrg` for `xUbuntu_24.04`, answered and contained `rizin` 0.8.2-1. That package was installed. `rizin -v` printed `rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`. `/usr/bin/rizin` ran. radare2 was not installed. The existing locator selects rizin when radare2 is absent, so this run used rizin through the r2pipe 2.1.0 symlink. Command: `python3 tools/record_engine_parity_rizin.py`. `parity_executed` true. `identical` false. `accepted_pass` false. `savings_percent` null. Counts: only_ghidra=12, only_backup=11, entry_disagreements=157, entry_matches=0. 127 single-address disagreements differ by 1048576. After that constant, entry_matches=127, remaining entry_disagreements=30, and identical stays false. The rebuilt minigzip sha256 matches the pinned Ghidra binary. rizin's program entry matches the ELF header. r2pipe's hello command `?V` produced `ERROR: core: Error while parsing command: ?V` on stderr. The function list was still returned. The counts were not retuned. The closed radare2 record stays `parity_executed` true, `identical` false, `accepted_pass` false. `docs/evidence/engine_parity_rizin.json`. `docs/optional/RIZIN_PARITY.md`.

On this slice, after that measurement, `python3 -m pip install ".[dev]"` and `python3 -m pytest -q --tb=line` : 168 passed in 14.42s. `python3 tools/check_collection_floor.py` printed `collection floor matches 168 tests`. `src/raee_reverse/path_guard.py` SHA-256 stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`.

Hosted CI for `a4070dc4a57598cdfcb8b0b5d12cf6523b080a5f` failed on Windows. Ubuntu and macOS passed. `windows-latest / py3.11` and `windows-latest / py3.15` failed `tests/test_engine_parity_rizin.py::test_path_guard_bytes_stay_sealed` because checkout rewrote `src/raee_reverse/path_guard.py` to CRLF. The working-tree SHA-256 was `d33d4802af06777044e463b173f655a529feaa21e7fd0343a9096e56f7837347`. The LF hash stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`. The test was not deleted and the sealed file was not edited. `.gitattributes` now asks Git to keep that file as LF, and the test hashes the LF bytes. `docs/ci/a4070dc.md`.

## Versions

- Tool: `raee-reverse-lite` 0.1.0.
- Python for the commands on this slice: CPython 3.12.3. Supported range `>=3.11,<3.16`.
- Host for the measurements on this slice: `Linux 6.12.113+ #1 SMP PREEMPT_DYNAMIC Mon Nov 16 16:06:22 UTC 2026 x86_64`, gcc 13, 4 CPUs, Intel Xeon.
- zlib: tag `v1.4`, tarball SHA-256 `02dd159783677a749c04adbdd02b55b8a2bcc7e054f51b76b549199a916ad584`.
- Ghidra: 12.2 public, with Temurin JDK 25.0.5. Not re-run on this slice.
- REA: `rea-agents` 6.9.0 from `/tmp/rea-6.9.0`. `rea --version` printed `6.9.0`.
- GDB: `GNU gdb (Ubuntu 15.1-1ubuntu1~24.04.1) 15.1`. On that measurement slice `rizin` was not on `PATH` and apt had no `rizin` package. A later backup-engine run used radare2 5.5.0 (`radare2 5.5.0 0 @ linux-x86-64 git.5.5.0`) through r2pipe 2.1.0. `rizin` was still not on `PATH`. `parity_executed` is true. Normalized function lists are not identical (`identical` false). `accepted_pass` is false. `docs/evidence/engine_parity_zlib.json`. `docs/optional/CHECKS.md`. On 2026-12-04 this host installed rizin 0.8.2 (`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`) from OBS `home:RizinOrg` for `xUbuntu_24.04`. Ubuntu's own archive still had no `rizin` package. `parity_executed` is true. `identical` is false. `accepted_pass` is false. `savings_percent` is null. `docs/evidence/engine_parity_rizin.json`.
- GNU gzip 1.12. CPython's zlib is 1.3, which is not the zlib 1.4 under test.

## Four-way status

**Implemented.** The append-only ledger, sandbox, gates (`accepted_pass`), CLI, MCP stdio server, and offline HTML report. Target work in this tree: the zlib 1.4 baseline, the crc32 PCLMULQDQ candidate, minigzip measurement scripts, Lua 5.4.9 and aklomp/base64 0.5.3, the held-out checker and path guard, a published-corpus acceptance checker, and sealed enwik8 and broad blind-set checkers. Isolation probe order: `unshare -rn`, then `bwrap --unshare-net`, then a seccomp filter that denies socket families other than `AF_UNIX`. Engines: the Ghidra adapter and a radare2 backup path through r2pipe. That path selects rizin when radare2 is absent. The rizin run is `docs/evidence/engine_parity_rizin.json`. Routing: the five-policy comparison harness, the 2026-11-28 live-run record, and three labeled follow-ups frozen in `docs/a18/live/SPEC_VARIANTS_2026-12-04.md` (larger output cap, three repeats of the length-truncated subset, and six Lua 5.4.9 / base64 0.5.3 tasks). Those follow-ups were later executed on another host at checkout `3018173ddc9b03795d40bb255b12d438d53538f5`. The records are `docs/a18/live/run_2026-12-04/`. `savings_percent` stays null. `stable_improvement` stays false. Read `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` before quoting any number. Stress: the extended-tier probe and runner.

**Executed.**

- `12735f05` Actions: failure. Ubuntu passed; Windows and macOS failed. `docs/ci/12735f05.md`.
- `d38e889`, `0a74bed`, `345c7f8`, `45eff3c`, `772dfac`, `c661219`, `746addd`, and `27f9dde` Actions: 12 of 12 jobs succeeded on both the push run and the pull_request run for each of those commits. `docs/ci/27f9dde.md`.
- `31c3e00` push Actions: `macos-latest / py3.15` failed `tests/test_ledger_speed.py::test_support_batch_does_not_collapse` at about 8x. The pull_request run for that commit succeeded. `docs/ci/31c3e00.md`. The test was not deleted.
- Standard-tier load stopped at 10,041 relations and 21,000 records. Not a pass. `docs/a19/standard_tier.json`.
- Attempt 2 inserted 2,000 supports in 9.649 seconds and did not start the full tier. `docs/a19/attempt2.json`.
- Standard-tier v3 passed its own floors: load 19.814 seconds, mixed 1800.035 seconds, 50,003 relations. `docs/a19/standard_tier_v3.json`.
- LTO candidate missed the closed speed goal: decompress median ratio 0.9956544893408726 against 0.90, compress 1.0022963782068877 against 1.05. `docs/evidence/zlib_enhancement.json`.
- crc32 goal, second build, `make` exit 0 for both trees. Command: `python3 tools/measure_zlib_crc32.py /tmp/zlib-crc32-work /tmp/zlib-crc32-result.json`. Baseline median 0.00280024 seconds, candidate median 0.000744777 seconds, ratio 0.2659689883724252. Correct, including `cbf43926` for `123456789` and identical `minigzip` stdout for empty, `abc`, and `hello`. `enhancement_met` true for this one sample. `stable_improvement` false. `docs/evidence/zlib_crc32_goal.json`.
- An earlier candidate `make` exited 2 because the shared library did not link `crc32_z_pclmul_try`. That run is recorded in the same file and is not the acceptance measurement. Its ratio was 0.25433241847325494.
- Held-out check: `python3 tools/check_held_out.py /tmp/zlib-crc32-work/candidate/zlib-1.4/minigzip /tmp/zlib-crc32-work/candidate/zlib-1.4/crc32_bench /tmp/held-out-check.json`. `pass` true, `blind` false. Python zlib 1.3 agreed with `cbf43926`. GNU gzip 1.12 decompressed all five candidate gzip streams. `docs/evidence/held_out_check.json`.
- Routing availability: `python3 tools/record_routing_availability.py`. `executed` false, `savings_percent` null. `docs/a18/routing_comparison_2026-11-15.json`. No live model was called.
- REA runtime attempt: `python3 tools/run_rea_runtime.py /tmp/rea-runtime /tmp/rea-runtime.json /tmp/checksum_cli`. `comparison_complete` false. `docs/a18/rea_runtime_2026-11-15.json`. Scored pairs on that date: 0.
- Routing probe on 2026-11-17: `python3 tools/record_routing_probe.py docs/a18/routing_comparison_2026-11-17.json`. `executed` false, `savings_percent` null, `model_calls` 0. Ten provider hosts accepted TCP on port 443. No API key, no endpoint, and no price were present, so no model request was sent. `docs/a18/ROUTING_2026-11-17.md`.
- Published-corpus check, stock zlib 1.4 `minigzip`: `python3 tools/check_published_acceptance.py /tmp/zlib-base/zlib-1.4/minigzip /tmp/zlib-base/zlib-1.4/crc32_bench docs/evidence/published_acceptance_stock.json`. `pass` true, `blind` false, sample size 11. GNU gzip 1.12 and CPython zlib 1.3 agreed with the candidate bytes.
- The same check on the attempt-2 candidate: `pass` true, `blind` false, sample size 11. `docs/evidence/published_acceptance_attempt2.json`. The set was not used to edit the candidate.
- REA runtime on 2026-11-17: `python3 tools/run_rea_runtime.py /tmp/rea-runtime-2026 /tmp/rea-runtime-2026.json /tmp/checksum_cli`. `comparison_complete` true for four scored pairs. `ranking` false. `capture-process` still ended with signal 9 `idle_timeout` and did not show the contract line. One-shot `debug-with-gdb run` still reported `No executable file specified`. `docs/a18/rea_runtime_2026-11-17.json`.
- Minigzip attempt 2: `python3 tools/measure_zlib_minigzip_attempt2.py /tmp/zlib-minigzip-attempt2 /tmp/zlib-minigzip-attempt2.json`. Decompress median ratio 1.003810222421081 against 0.90. Compress median ratio 1.0277633298808058 against 1.05. Correct. `enhancement_met` false. `stable_improvement` false. `attempt_status` `closed_missed`. `docs/evidence/zlib_minigzip_attempt2.json`.
- Minigzip attempt 3: `python3 tools/measure_zlib_minigzip_attempt3.py /tmp/zlib-minigzip-attempt3 /tmp/zlib-minigzip-attempt3.json`. Decompress median ratio 0.9977490944434495 against 0.90. Compress median ratio 0.9976791199422619 against 1.05. Correct. `enhancement_met` false. `stable_improvement` false. `attempt_status` `closed_missed`. `docs/evidence/zlib_minigzip_attempt3.json`.
- Minigzip attempt 4: `python3 tools/measure_zlib_minigzip_attempt4.py /tmp/zlib-minigzip-attempt4 /tmp/zlib-minigzip-attempt4.json`. The metric is in-process gzip inflate and deflate, not sandboxed wall time. Decompress median ratio 1.1347656764517347 against 0.90. Compress median ratio 1.005786271052055 against 1.05. Correct. `enhancement_met` false. `stable_improvement` false. `attempt_status` `closed_missed`. `docs/evidence/zlib_minigzip_attempt4.json`. Changing that metric did not turn the earlier wall-time misses into passes.
- Extended probe: `python3 tools/probe_extended_tier.py /tmp/a19-extended-probe /tmp/a19-extended-probe.json`. Finished in 2.851 seconds. Projected 2336.889 seconds and 2,719,779,400 directory bytes. `start_allowed` true. `docs/a19/extended_probe.json`.
- Extended tier: `python3 tools/run_extended_tier.py /tmp/a19-extended /tmp/a19-extended-result.json /tmp/checksum_cli /tmp/a19-extended-probe.json`. `extended_tier_executed` true and `extended_tier_pass` true. Load 170.475 seconds, mixed 1801.876 seconds, 250,006 relations, 10,002 claims, 100,032 observations, 20 target runs, directory 682,324,385 bytes. Load P50/P95/P99 seconds: 0.000200465, 0.001171793, 0.004716798 (sample size 360,000). Mixed P50/P95/P99 seconds: 0.000451200, 0.518006233, 2.978321967 (sample size 13,081). `docs/a19/extended_tier.json`.
- Lua 5.4.9 `luac -p` and aklomp/base64 0.5.3 are the table at the top of this file. Those missed and met figures are unchanged. `stable_improvement` false for both. jq 1.x and Lua 5.5.1 were not substituted.
- Lua parse attempt 2, 2026-12-04: `python3 tools/measure_lua_parse_attempt2.py /tmp/lua-parse-attempt2 /tmp/lua-parse-attempt2.json`. New host, new goal, candidate `make linux MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto`. Median ratio 0.9023412865685713 against 0.90. Correct. `enhancement_met` false. `stable_improvement` false. `attempt_status` `closed_missed`. `docs/evidence/lua_parse_attempt2.json`. The closed Lua `-O3` miss stays missed.
- Live five-policy comparison, 2026-11-28, MiniMax China endpoint: `executed` true. `savings_percent` null. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json`. Read `docs/a18/live/ROUTING_LIVE_2026-11-28.md` before quoting any number from that run. The 2026-11-15 and 2026-11-17 routing records stay `executed` false and `savings_percent` null.
- Live routing variants, recorded from another host at checkout `3018173ddc9b03795d40bb255b12d438d53538f5`: three labeled runs, `executed` true, `completed` true. Combined list-price 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. `docs/a18/live/run_2026-12-04/`. Read `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` before quoting any number. This repository did not send those requests.
- Sealed enwik8 acceptance, and a later sealed broad set (SQLite 3.54.1 Linux x64 tools and NIST STS 2.1.2 data). `blind` is true on those records. `docs/evidence/BLIND_ACCEPTANCE.md`. `targets/zlib/blind_broad/`. Held-out and Canterbury stay `blind` false.
- Network isolation on the recording host: `unshare -rn` was confirmed. A loopback connect succeeded outside it and failed inside it with errno 101. `network_isolated` is true. `network_namespace` is true. `accepted_pass` is false. `bwrap` and seccomp were not tried after that confirmation. On that same record, `unshare -n` returned `Operation not permitted`. The isolation result on that record is the confirmed `unshare -rn` run. `docs/phase0/ENVIRONMENT.md` records the same `unshare -n` failure on 2026-11-14. `docs/evidence/network_isolation.json`. `docs/optional/CHECKS.md`.
- Backup engine: radare2 5.5.0 via r2pipe 2.1.0. `rizin` was not on `PATH`. `parity_executed` is true. `identical` is false. `accepted_pass` is false. `docs/evidence/engine_parity_zlib.json`.
- Rizin backup engine, 2026-12-04: `python3 tools/record_engine_parity_rizin.py`. rizin 0.8.2-1 from OBS `home:RizinOrg` `xUbuntu_24.04`, r2pipe 2.1.0, radare2 not installed. `parity_executed` true. `identical` false. `accepted_pass` false. `savings_percent` null. `docs/evidence/engine_parity_rizin.json`. The radare2 record was not relabeled.

**Unverified.** Whether another compiler or another machine emits the same crc32 ratio or the same attempt-2 minigzip ratio. Each ratio is one pair of medians on this host. Whether the four-task REA sample would look the same on another host. The 2026-11-28 live run does not produce a savings percentage (`savings_percent` null). The three 2026-12-04 variants are recorded in `docs/a18/live/run_2026-12-04/`. Whether the larger-cap timed-out requests were billed stays unverified: four MiniMax-M3 calls each exhausted four ReadTimeouts, and one ReadTimeout on counter-adler-halves / MiniMax-M3.1-Flash was retried and then stopped. The recorded 1.95610878 CNY is list-price from usage on completed responses. Whether list-price CNY equals actual billing if the key is a plan or quota key also stays unverified. The 2026-11-28 run's own timed-out billing stays unverified. There is no T2 model, so the by-task-type policy could not serve `explain` tasks. Read `docs/a18/live/ROUTING_LIVE_2026-11-28.md` before quoting any number from that run. Whether the attempt-3 16-byte copy reduces inflate CPU time. That CPU time was not clocked. Hosted CI for `dce3995` is recorded below. This paragraph is a later commit, so it is not itself that green SHA. Attempt 4 later clocked in-process inflate and deflate on one host. That ratio is `docs/evidence/zlib_minigzip_attempt4.json`. It does not replace the attempt-3 wall-time result. Whether another host or another rizin build would emit the same function list as `docs/evidence/engine_parity_rizin.json`. That file is one run. `savings_percent` on that record is null.

**Not done.** No savings percentage is claimed. `savings_percent` stays null on the 2026-11-15, 2026-11-17, and 2026-11-28 routing records. The 2026-11-15 and 2026-11-17 records stay not executed. Held-out and Canterbury checks stay not-blind: one agent wrote the held-out inputs, and the same agent selected the Canterbury corpus, wrote the harness, and wrote the attempt-2 candidate. On the earlier backup-engine host, `rizin` was not on `PATH` and `apt-cache show rizin` found no package. That radare2 comparison stays `accepted_pass` false. Ubuntu 24.04.5 still has no `rizin` package in the archive. This host installed rizin 0.8.2-1 from the official OBS repository `home:RizinOrg` for `xUbuntu_24.04` and ran the existing comparison. `parity_executed` is true. `identical` is false. `accepted_pass` is false. `savings_percent` is null. The counts were not retuned. `docs/evidence/engine_parity_rizin.json`. `docs/optional/RIZIN_PARITY.md`. Acceptance of that function list is unfinished. The closed zlib wall-time goal was not met and was not reopened. Attempt 2 on the same metric was also missed and was not turned into a pass. Attempt 3 on that metric was missed and was not turned into a pass. Attempt 4 changed the clock to in-process time and missed that bar. Changing the metric did not turn those three misses into passes. Attempt 4 did not run the held-out or Canterbury checkers and did not invent a blind-set result. The later sealed enwik8 and broad sets are separate records. They do not reopen those misses. The radare2 function-list comparison is not a pass. jq 1.x and Lua 5.5.1 were not substituted. The 2026-12-04 variant records do not claim a savings percentage. `savings_percent` stays null. `stable_improvement` stays false. Measured cost ratios in those records are not a savings claim. Billing of the larger-cap timeouts is not settled.

## Live models

The 2026-11-15 and 2026-11-17 comparisons were not executed. `docs/a18/routing_comparison_2026-11-15.json` and `docs/a18/routing_comparison_2026-11-17.json` have `executed` false and `savings_percent` null. The 2026-11-17 probe, recorded in `docs/a18/ROUTING_2026-11-17.md`, found no model profile with `available` true, no endpoint URL on the shipped profiles, empty `config/prices.json` (`observed_at` null), no checked provider API key, no listener on local ports 11434, 1234, and 8080, and no local model binary on `PATH`. Ten public API hosts accepted TCP on port 443 that day. That was not an endpoint this project called, and no price was invented from it. The harness in `src/raee_reverse/routing_compare.py` is covered by unit tests with a scripted transport. Those tests set `counts_as_project_comparison` false. They are not the comparison. Those two records are unchanged.

The current default `config/model_profiles.json` has a T0 local profile with `available` true and example remote profiles with `available` false. It still has no endpoint URL. `config/prices.json` is still empty and `observed_at` is still null. Those files are not the 2026-11-28 run.

A later live five-policy comparison was executed against the MiniMax China endpoint. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` has `executed` true and `savings_percent` null. Profiles and CNY list prices for that run are `config/live/minimax_cn_profiles.json` and `config/live/minimax_cn_prices.json`. Read `docs/a18/live/ROUTING_LIVE_2026-11-28.md` before quoting any number from that run.

Three labeled follow-ups were frozen in `docs/a18/live/SPEC_VARIANTS_2026-12-04.md` and `docs/a18/live/variants_2026-12-04.json`, then executed on another host and recorded in `docs/a18/live/run_2026-12-04/`. `savings_percent` stays null. `stable_improvement` stays false. The 2026-11-28 files were not edited. Read `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` before quoting any number.

## New zlib goal

`docs/phase4/GOAL_CRC32.md`. Median in-process `crc32()` time on one 16 MiB buffer, candidate at most 90% of the zlib 1.4 baseline, one thread, same tarball, default `./configure && make`, not `CFLAGS="-O3 -flto"`. Outcome on the clean rebuild: pass for this sample, ratio 0.2659689883724252. Not a stable improvement. The closed goal remains missed.

`docs/phase4/GOAL_MINIGZIP_ATTEMPT2.md` is the same minigzip wall-time metric as the closed goal: 4 MiB buffer, sandboxed process, 21-run median, decompress ratio at most 0.90, compress ratio at most 1.05. Both trees use `./configure && make` with no `CFLAGS` or `LDFLAGS` override. The candidate changes `minigzip` buffering and hooks the existing PCLMULQDQ crc32 path. Outcome: closed as missed. Decompress ratio 1.003810222421081. Compress ratio 1.0277633298808058. `stable_improvement` false.

`docs/phase4/GOAL_MINIGZIP_ATTEMPT3.md` keeps that metric and those bars. The candidate is a 16-byte SSE2 copy on the direct match path in `inflate_fast`. Outcome: closed as missed. Decompress ratio 0.9977490944434495. Compress ratio 0.9976791199422619. `stable_improvement` false.

`docs/phase4/GOAL_MINIGZIP_ATTEMPT4.md` is a different metric: median in-process gzip inflate time of the same 4 MiB buffer, with the same 0.90 and 1.05 bars. The candidate is that same 16-byte copy, not retuned. Outcome: closed as missed. Decompress ratio 1.1347656764517347. Compress ratio 1.005786271052055. `stable_improvement` false. The three wall-time attempts stay missed.

## Acceptance

The held-out set is not blind. One agent wrote those inputs, the checker, and the candidate. Isolation is the path guard in the measurement process, a manifest hash in `targets/zlib/held_out/SEAL.sha256`, and the absence of stored expected gzip bytes. The published CRC `cbf43926` and GNU gzip 1.12 are external checks. An injected CRC `00000000` fails `judge_crc`. `targets/zlib/NON_BLIND.md` is unchanged.

The Canterbury set under `targets/zlib/published_acceptance/` is also not blind. The inputs are the published corpus (`cantrbry.tar.gz`, SHA-256 `f140e8a5b73d3f53198555a63bfb827889394a42f20825df33c810c3d5e3f8fb`), not bytes invented for this candidate. Expected gzip bytes are not stored. The oracles are GNU gzip 1.12 and CPython zlib 1.3. The same agent selected the files, wrote the harness, and wrote the attempt-2 candidate, so `blind` stays false. The measurement process refuses that directory. Both the stock zlib 1.4 `minigzip` and the attempt-2 candidate passed all 11 files on this host. An injected CRC `00000000` fails `judge_observed_crc`.

Sealed blind sets came later and do not change those labels. enwik8 is `docs/evidence/BLIND_ACCEPTANCE.md` (`blind` true). The broad set is `targets/zlib/blind_broad/` (`blind` true). Held-out and Canterbury stay `blind` false.

## Extended tier

Budget and floors were written in `docs/a19/EXTENDED_TIER_BUDGET.md` before the probe. Cap: projected seconds at most 4,200 and directory at most 4 GiB. The probe was inside the cap, so the full run started. It passed the declared floors. The 10,041-relation stop and attempt 2 stay failures. The standard-tier v3 pass stays a pass of the standard floors.

## REA

`rea-agents` 6.9.0. The 2026-11-15 attempt stays scored-pairs 0: `capture-process` returned signal 9 `idle_timeout` and did not show `count=3 sum=294`, and `debug-with-gdb run` reported that no executable was loaded.

On 2026-11-17 those two failures were run again and still failed the same way. A persistent GDB session then ran `file` and `run < <stdin file>` for four stdin values (`abc`, empty, `a`, `hello`). This tool's sandbox ran the same bytes. All four pairs were scored and both sides matched the contract stdout. `comparison_complete` is true for that task set. `ranking` is false. Model cost is unknown. `rizin` is still absent on that runtime record. A later backup-engine run used radare2 5.5.0 through r2pipe 2.1.0 and recorded `accepted_pass` false. `docs/a18/REA_RUNTIME_2026-11-17.md`. `docs/evidence/engine_parity_zlib.json`.

## Local tests on this tree

On this slice, after the measurements above, `python3 -m pip install .` and `python3 -m pytest -q --tb=line` : 104 passed in 6.96s. `python3 tools/check_collection_floor.py` printed `collection floor matches 104 tests`. The earlier 93-test run stays a record of that tree.

On the attempt-4 slice, after that measurement, `python3 -m pip install .` and `python3 -m pytest -q --tb=line` : 112 passed in 7.72s. `python3 tools/check_collection_floor.py` printed `collection floor matches 112 tests`.

Hosted CI for `dce39956bc96275342517d9aa307be2ffc743435` succeeded on both runs. Each run had six jobs: Ubuntu, Windows, and macOS, on Python 3.11 and 3.15.

- Push: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/44025474427 success.
- Pull request: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/44025503417 success.

`docs/ci/dce3995.md`. This paragraph is newer than `dce3995`.

Commands from the previous slice, in order, on that host with CPython 3.12.3:

- `python3 -m pip install .`
- `python3 -m pytest -q --tb=line` : 1 failed, 92 passed, 1 warning, in 6.70s. `tests/test_scheduler.py::test_dependencies_retries_cancel_and_exclusivity` asserted `RUNNING == CANCELLED`. The scheduler thread then raised `task not found` while the fixture was closing the store. The test was not changed and was not skipped.
- `python3 -m pytest tests/test_scheduler.py::test_dependencies_retries_cancel_and_exclusivity -q --tb=line` : 1 passed in 0.43s.
- `python3 -m pytest -q --tb=line` : 93 passed in 6.79s.
- `python3 tools/check_collection_floor.py` printed `collection floor matches 93 tests`.
- `python3 -m raee_reverse --version` printed `raee-reverse-lite 0.1.0`.

Hosted CI for `52d4a9e8b4918f75653b2912602a23d1cf510088`:

- Push: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/43695797385 failure.
- Pull request: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/43695808476 failure.

On the pull request run, Ubuntu and macOS passed for 3.11 and 3.15. Both Windows jobs failed in `python -m pytest`. `tests/test_frozen_records.py::test_closed_failures_are_unchanged` saw SHA-256 `fb477586213a3b73dc55aeee71d0e78f93d2dc986da4c00d41257eed36de79d8` for `docs/phase4/GOAL.md` instead of `d20552ca4b56fb3db6c2ca8e498e0cde1fd0712d0f3700b791793650998bf2eb`. `tests/test_held_out.py::test_manifest_is_not_blind_and_the_seal_matches` saw the seal miss. Windows checkout rewrote those text files to CRLF. The tests were not deleted. The checker and the frozen-record test now hash LF text, and `.gitattributes` asks Git to keep those files as LF. `docs/ci/52d4a9e.md`.

The 31c3e00 macOS Python 3.15 failure stays on the record.

Hosted CI for `4b469df2dd581591f03bb0b60170a4a97efda435`:

- Pull request: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/43696080740 success. Six jobs, including Windows 3.11 and 3.15.
- Push: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/43696077652 failure. `macos-latest / py3.11` failed `tests/test_ledger_speed.py::test_support_batch_does_not_collapse` with `1.124669541000003 < (0.05146579200001611 * 12)`, about 22x. The other five push jobs passed. The test was not deleted. The 12x bound stays under the pre-fix ratio of about 18. A second batch is required only when the first window exceeds 12x. `docs/ci/4b469df.md`.

Hosted CI for `af0f4df42ec8adac70ef72f35f99b55353aec15a` succeeded on both runs. Each run had six jobs: Ubuntu, Windows, and macOS, on Python 3.11 and 3.15.

- Push: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/43696321259 success.
- Pull request: https://github.com/jinxinche/jinxinche-raee-reverse-lite/actions/runs/43696324483 success.

`docs/ci/af0f4df.md`. This paragraph is newer than `af0f4df`.

## Update 2026-11-28: live routing run

**Executed.** `docs/a18/live/routing_live_minimax_cn_2026-11-28.json`: five policies, 20 zlib tasks each, real MiniMax China endpoint responses, real token counts, CNY list prices from `https://platform.minimaxi.com/docs/guides/pricing-paygo` retrieved 2026-11-28. `savings_percent` null. Details and limits: `docs/a18/live/ROUTING_LIVE_2026-11-28.md`. The four-way status above records this run. It does not change the 2026-11-15 and 2026-11-17 records, which stay not executed.

**Unverified.** Billing of timed-out requests, the key's real billing basis, results with a larger output cap, repeated runs, other targets. There is no T2 model, so the by-task-type policy could not serve `explain` tasks.

## Update 2026-12-04: live routing variants frozen, not executed

**Not executed.** Three labeled variants are frozen in `docs/a18/live/SPEC_VARIANTS_2026-12-04.md` and `docs/a18/live/variants_2026-12-04.json` before any model request. `larger-cap-zlib` raises `max_completion_tokens` from 6000 to 16000 on the same `docs/a18/live/tasks_2026-11-28.json` (SHA-256 `abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7`), one run, spend cap 12 CNY. `repeats-length-subset` repeats three times the four task ids that the closed call log records with `finish_reason` `length` (`explain-adler-ff-5553`, `counter-adler-halves`, `counter-adler-sum1-zero`, `counter-crc-linearity`), cap stays 6000, spend cap 4 CNY. `stable_improvement` stays false. `lua-base64-tasks` is six new tasks in `docs/a18/live/tasks_lua_base64_2026-12-04.json` from pinned Lua 5.4.9 and aklomp/base64 0.5.3, cap stays 6000, spend cap 4 CNY. The combined list-price cap is 20 CNY. Wall clock is 90 minutes per variant. T1 stays MiniMax-M3.1-Flash and T3 stays MiniMax-M3. There is no T2. `savings_percent` stays null. The 2026-11-28 files were not edited. `src/raee_reverse/path_guard.py` was not edited. No API key was present and no live model request was sent. A later operator runs `python3 tools/run_live_routing.py OUTPUT.json --variant <id>` with the key only in the environment.

**Unverified.** Results of those three variants. The chosen cap is 16000, not the provider recommended 131072. Whether a later run would finish inside the caps is not known. Cost remains a list-price estimate. The key may be a plan or quota key rather than CNY billing.

On this slice, `python3 -m pip install -e ".[dev]"` and `python3 -m pytest -q --tb=line` : 181 passed in 11.27s. `python3 tools/check_collection_floor.py` printed `collection floor matches 181 tests`. `src/raee_reverse/path_guard.py` SHA-256 stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`. `docs/a18/live/tasks_lua_base64_2026-12-04.json` SHA-256 is `d683b0f2b8a563a68599cc739ad17cc5eeb140abc70c467fcff6ef12d544be8f`. `docs/a18/live/variants_2026-12-04.json` SHA-256 is `eab8069ba9307bb5b9d515e99c202806ce91a1d03105dd204beeb51a708c82d8`.

## Update 2026-12-04: variant runs recorded, not re-run

**Executed on another host.** Checkout `3018173ddc9b03795d40bb255b12d438d53538f5`. The three labeled variants ran there after dry-runs matched the frozen catalog. This repository copies those key-free files into `docs/a18/live/run_2026-12-04/` and does not send the requests again. Read `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` before quoting a number. `savings_percent` is null. `stable_improvement` is false. Combined list-price 4.71662032 CNY under the 20 CNY cap. No spend or wall-clock guard tripped. Host: Linux 6.12.113+ x86_64, 8-core Intel Xeon, Python 3.13.5, requests 2.34.2, gcc 14.2.0. That host is not the host of the earlier target measurements.

**Unverified.** Whether the larger-cap timed-out requests were billed, and whether list-price CNY equals actual billing if the key is a plan or quota key. The 1.95610878 CNY figure is list-price from usage on completed responses only.

On this slice, `python3 -m pytest -q --tb=line` : 184 passed in 9.93s. `python3 tools/check_collection_floor.py` printed `collection floor matches 184 tests`. `src/raee_reverse/path_guard.py` SHA-256 stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`.

## Update 2026-12-05: harness follow-up, not executed

**Implemented.** The live runner can take `--connect-timeout`, `--read-timeout` (a number of seconds, or `scale`), `--retries`, and `--missing-tier-fallback`. `scale` multiplies the closed 150 second read timeout by `max_completion_tokens / 6000` (16000 tokens is 400 seconds). Those flags are off on the closed 6000-token path and on the three frozen variants. `--variant` still refuses them. A request that never returns choices is recorded as a failed attempt with `error_class`, `elapsed_seconds`, and `cost_status` `unknown`. It is not added to the list-price total. `missing_tier_fallback` is opt-in. With it unset, `fixed_by_task_type` still leaves `explain` tasks unfinished because there is no T2. With it set, the row records `tier_fallback`. `savings_percent` stays null. `stable_improvement` stays false.

**Not executed.** No model request was sent. The 2026-11-28 files, `docs/a18/live/run_2026-12-04/`, `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, and the frozen variant catalog and spec were not edited. A later live re-run that uses the new timeout or fallback options needs a new frozen goal. This change does not freeze one.

**Not changed.** A `finish_reason` of `length` is still scored by the oracle the same way as `stop` when the response has choices. The call log already stores `finish_reason`. Policy rows do not gain that field on successful calls. `retries_total` still sums retries on calls that returned choices. Fully failed calls are the separate `failed_attempts` list.

On this slice, `python3 -m pytest -q --tb=line` : 188 passed in 9.96s. `python3 tools/check_collection_floor.py` printed `collection floor matches 188 tests`. `src/raee_reverse/path_guard.py` SHA-256 stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`.

## Update 2026-12-06: additive routing fields, not executed

**Implemented.** New live records use `record_schema` `2026-12-06-additive`. Each policy-row call carries `finish_reason`. Each policy summary carries `length_truncated_calls`, `known_cost_lower_bound`, and `unknown_cost_calls`. `total_cost` stays unknown when any call lacks usage. The lower bound sums only calls with recorded usage and is not used as a cost ratio. `savings_percent` stays null. `retries_total` is unchanged. `failed_attempt_retries_total` counts retries inside fully failed calls, and `retries_including_failed` adds that count to `retries_total`. `--length-as-unfinished` scores a final `finish_reason` of `length` as unfinished. It is off by default. `--variant` refuses it. The three frozen dry-run plans stay the same.

**Not executed.** No model request was sent. The 2026-11-28 files, `docs/a18/live/run_2026-12-04/`, `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, and the frozen variant catalog and spec were not edited. Using these options on a live re-run needs a new frozen goal and paid-run authorization. This change does not freeze one.

On this slice, `python3 -m pytest -q --tb=line` : 192 passed in 10.06s. `python3 tools/check_collection_floor.py` printed `collection floor matches 192 tests`. `src/raee_reverse/path_guard.py` SHA-256 stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`.

## Update 2026-12-18: introductions, diagnostics, partial paid run

**Implemented.** Eight introductions of this project, translated from the English `README.md`, are `README.zh-CN.md`, `README.zh-TW.md`, `README.ja.md`, `README.ko.md`, `README.es.md`, `README.fr.md`, `README.de.md`, and `README.pt.md`. The English page stays the source and still has the short section titled 简述. The introductions do not add measurements. `--record-run-diagnostics` is opt-in and off by default. When set, a live record gains wall, monotonic, and boottime elapsed times, and a guard-abort reason is copied onto a row whose final call error contains `aborted before request: ` and whose reason is empty. Finished, correct, and length scoring are not changed. `--variant` refuses the flag. `savings_percent` stays null. `stable_improvement` stays false.

**Executed, partial, not re-run.** A local paid MiniMax run from 2026-12-11 is preserved byte for byte at `docs/a18/live/run_2026-12-11/harness_rerun.json`. SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`. `executed` true. `completed` false. `guard_tripped` `wall-clock deadline reached`. `wall_seconds` 27473.58597946167. Deadline 90 minutes. List-price field 2.20747270 CNY. `unknown_cost_calls` 3. `savings_percent` null. `stable_improvement` false. The label is `docs/a18/live/run_2026-12-11/PARTIAL.md`. This repository did not send that request again and did not rewrite the JSON. The preserved record has no clock diagnostics. The cause of the wall-clock overrun is not proven. A request-id timestamp decode is an inference only.

**Unverified.** Whether that list-price field equals an invoice, and whether the aborted calls were billed. The overrun cause stays unverified.

**Not done.** No savings percentage. Missed goals stay missed. No new paid request was sent. A completed rerun that uses `--record-run-diagnostics` was not run. No programming-language target samples were added.

On this slice, with `PYTHONPATH` set to this checkout's `src`, `python3 -m pytest -q --tb=line` : 200 passed in 10.52s. `python3 tools/check_collection_floor.py` printed `collection floor matches 200 tests`. `src/raee_reverse/path_guard.py` SHA-256 stayed `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`.
