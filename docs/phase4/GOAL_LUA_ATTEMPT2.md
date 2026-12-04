# Frozen Lua parse goal, attempt 2

Written before the attempt-2 candidate was built or measured. This file is the goal. It is not a result. It does not change `docs/phase4/GOAL_LUA.md`, `docs/phase4/GOAL_LUA.json`, `docs/phase4/LUA_RESULT.md`, or `docs/evidence/lua_parse_goal.json`. Those stay the closed miss. It does not change `docs/phase4/GOAL.md` or the other zlib goals. It does not change the base64 goal.

The closed Lua candidate was `make linux MYCFLAGS=-O3` from the pinned Lua 5.4.9 tarball. No `-flto`. The recorded median ratio on that host is 0.9475223614074023 against a required 0.90. Correct. `enhancement_met` false. `stable_improvement` false. `attempt_status` `closed_missed`. That miss stays a miss. This file does not lower the 0.90 bar and does not reuse that host's baseline median.

## Why this candidate is not that build

`make linux` compiles each Lua file with `-O2` and links `luac` without `-flto`. The closed candidate appended `MYCFLAGS=-O3` and left the link line without `-flto`. `make echo` on that candidate contained `-O3` and did not contain `-flto`. Per-file `-O3` does not inline across `llex.c`, `lparser.c`, `lcode.c`, `lstring.c`, and `lobject.c`. `luaL_loadbuffer` of a chunk of short statements calls `luaX_next`, the statement parser, `luaK_storevar`, `luaS_newlstr`, and `luaO_str2num` across those files on every token.

This candidate is `make linux MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto`. `-flto` is on the compile line and on the link line. The closed command `make linux MYCFLAGS=-O3` with `MYLDFLAGS` unset is not this candidate. A re-run of that command is not this attempt. No source edit. The payload, the clock, the run count, and the 0.90 bar stay the closed goal's metric. A lexer special case for this chunk was not chosen. That would change the pinned sources to favor this one payload. Link-time optimization leaves the sources pinned and is the compiler mode the closed goal forbade.

## Why this clock

`luac -p` on a small chunk returns in about the same wall time as a sandboxed `/bin/true`. A clock around `run_sandboxed` would mostly time process start. This goal clocks `luaL_loadbuffer` inside one process. That is the same metric as `docs/phase4/GOAL_LUA.md`. It is already in-process. It is not changed.

## Target

Lua 5.4.9, source URL `https://www.lua.org/ftp/lua-5.4.9.tar.gz`, tarball SHA-256 `2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6`. The pin is not changed. The program under the correctness checks is `luac`. The timed call is `luaL_loadbuffer` on one chunk. The target is not replaced by Lua 5.5.x or by another project.

## Metric

Median time of one `luaL_loadbuffer` call, lower better.

The chunk is the six bytes `x = 1\n` repeated 200,000 times (1,200,000 bytes). It is the same chunk as the closed Lua goal. It is not a sealed final input.

## Acceptance

- Meaningful improvement: candidate median ≤ 90% of the baseline median measured in the same run. The bar is 0.90. It is not lower.
- Correctness first: the timed call returns 0 on that chunk. `luaL_loadbuffer` of `local =\n` does not return 0. `./luac -p` on an empty file, on `return 1\n`, and on `print("abc")\n` still exits 0 with empty stdout and empty stderr and does not create `luac.out`. `./luac -p` on `local =\n` still exits 1 and writes `./luac: chunk.lua:1: <name> expected near '='\n` to stderr.
- If correctness fails, the candidate fails even if the median is lower.
- One thread. The candidate must not create threads.
- No source edit. The baseline tree and the candidate tree are two extracts of the same tarball. `llex.c`, `lparser.c`, `lcode.c`, `lstring.c`, and `lobject.c` must match between those extracts.
- The baseline is `make linux` with `MYCFLAGS` unset and `MYLDFLAGS` unset. Its `make echo` CFLAGS line must contain `-O2`, must not contain `-O3`, and must not contain `-flto`. Its LDFLAGS line must not contain `-flto`. `src/llex.o` must not contain a `.gnu.lto_` section.
- The candidate is `make linux MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto`. Its `make echo` CFLAGS line must contain `-O3` and `-flto`. Its LDFLAGS line must contain `-flto`. `src/llex.o` must contain a `.gnu.lto_` section. That section is how this attempt shows the objects are LTO bitcode rather than the closed per-file `-O3` objects.
- The harness source is `targets/lua/harness/loadbuffer_bench.c` for both trees. It is not edited. It is not the candidate. The baseline harness is compiled with `gcc -O2` and linked to the baseline `liblua.a` without `-flto`. The candidate harness is compiled with `gcc -O2 -flto` and linked to the candidate `liblua.a`. The extra `-flto` is required because those objects are slim LTO objects: without `-flto` on that link, the cross-file optimization does not run. The harness source stays one file.

## Measurement

- One warmup, then 21 measured calls. The median is the 11th sample after sorting. No other summary replaces it.
- The clock is `CLOCK_MONOTONIC` around `luaL_loadbuffer` only. Process start is outside the clock.
- Baseline and candidate are built and timed in one invocation, on one host. This host's baseline is the only baseline for the ratio. The closed miss was measured on `Linux 6.12.113+ #1 SMP PREEMPT_DYNAMIC Wed Nov 25 22:23:42 UTC 2026 x86_64`, gcc 13, 4 CPUs, Intel Xeon. Its baseline median is not this ratio's baseline.
- This goal is written on `Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64`, gcc 13.3.0 (`gcc -dumpversion` reports the major version), CPython 3.12.3, Intel Xeon, 4 CPUs. The result records the host the run actually saw. A mismatch with this string is reported. It does not authorize swapping in the closed miss numbers.
- This is one sample. No stability protocol is declared. `stable_improvement` stays false for this one host and this one pair of builds even if the ratio is at or under 0.90. `docs/phase0/EVALUATION.md` says one measurement is not a stable improvement.
- Command: `python3 tools/measure_lua_parse_attempt2.py /tmp/lua-parse-attempt2 /tmp/lua-parse-attempt2.json`
- The script refuses a bar other than 0.90, a payload other than this chunk, a warmup other than 1, a run count other than 21, a source edit, a candidate whose flags are `MYCFLAGS=-O3` without `-flto` on the compile line and the link line, a goal that supersedes the closed Lua miss, a declared stability protocol, or an uncommitted goal file. It does not read the closed miss medians to decide `enhancement_met`. The machine-readable copy is `docs/phase4/GOAL_LUA_ATTEMPT2.json`.

## Failure rule

If the candidate misses the 10% bar, fails correctness, or the builds do not match the flag checks above, this attempt is closed as missed. The numbers stay. The 0.90 bar is not replaced. The closed Lua miss is not reopened and is not relabeled as passed. Lua 5.5.x is not substituted. `savings_percent` is not this metric and is not invented.
