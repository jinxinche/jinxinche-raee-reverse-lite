# Lua parse attempt 2 result

The goal in `docs/phase4/GOAL_LUA_ATTEMPT2.md` was committed in `ac928b6c79deac755c7cf39422c88ec164752af9` before this measurement. That file and `docs/phase4/GOAL_LUA_ATTEMPT2.json` were not edited after the numbers below. This is a new-host, new-goal attempt. It does not replace the closed miss in `docs/phase4/LUA_RESULT.md` and `docs/evidence/lua_parse_goal.json`. That miss stays a miss: median ratio 0.9475223614074023 against 0.90, correct, `stable_improvement` false. Its baseline median was not used here.

## Implemented

- Frozen goal: `docs/phase4/GOAL_LUA_ATTEMPT2.md` and `docs/phase4/GOAL_LUA_ATTEMPT2.json`, commit `ac928b6c79deac755c7cf39422c88ec164752af9`, before the candidate build.
- The metric is the closed Lua metric: median in-process time of one `luaL_loadbuffer` of 200,000 copies of `x = 1\n` (1,200,000 bytes), lower better. The bar stays 0.90. The clock is `CLOCK_MONOTONIC` around `luaL_loadbuffer` only. Process start is outside the clock.
- `tools/measure_lua_parse_attempt2.py` builds two Lua 5.4.9 trees from the pinned tarball. The baseline is `make linux` with `MYCFLAGS` and `MYLDFLAGS` unset. The candidate is `make linux MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto`. No source edit. The harness `targets/lua/harness/loadbuffer_bench.c` is the same source for both trees. The baseline harness is compiled with `gcc -O2`. The candidate harness is compiled with `gcc -O2 -flto`, because the candidate objects are slim LTO objects and the cross-file optimization does not run without `-flto` on that link.

The closed candidate was `make linux MYCFLAGS=-O3` with no `-flto`. Per-file `-O3` does not inline `luaX_next`, the statement parser, `luaK_storevar`, `luaS_newlstr`, and `luaO_str2num` across `llex.c`, `lparser.c`, `lcode.c`, `lstring.c`, and `lobject.c`. This attempt turns on that link. It is not a re-run of the closed command.

## Executed

Command: `python3 tools/measure_lua_parse_attempt2.py /tmp/lua-parse-attempt2 /tmp/lua-parse-attempt2.json`

The JSON copy is `docs/evidence/lua_parse_attempt2.json`.

Host: Linux 6.12.115+ x86_64, `uname` `Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64`, gcc 13 (`gcc -dumpversion`) and `gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0`, CPython 3.12.3, Intel Xeon, 4 CPUs. `environment_matches_goal_host` is true. This is not the closed-miss host (`Linux 6.12.113+ #1 SMP PREEMPT_DYNAMIC Wed Nov 25 22:23:42 UTC 2026 x86_64`). One host. One pair of clean builds in one invocation. Baseline and candidate medians below are from this run only.

`make echo` on the baseline was `CFLAGS= -O2 -Wall -Wextra -DLUA_COMPAT_5_3  ` and `LDFLAGS=  `. That CFLAGS line does not contain `-O3` or `-flto`. That LDFLAGS line does not contain `-flto`. `src/llex.o` did not contain a `.gnu.lto_` section.

`make echo` on the candidate was `CFLAGS= -O2 -Wall -Wextra -DLUA_COMPAT_5_3  -O3 -flto` and `LDFLAGS=  -flto`. The CFLAGS line contains `-O3` and `-flto`. The LDFLAGS line contains `-flto`. `src/llex.o` contained a `.gnu.lto_` section. `llex.c`, `lparser.c`, `lcode.c`, `lstring.c`, and `lobject.c` hashed the same in both extracts. rlimits were applied. The sandbox reported `network_namespace` true on both builds.

Correctness passed. The timed call returned 0 on 200,000 copies of `x = 1\n` (1,200,000 bytes) for both builds. `luaL_loadbuffer` of `local =\n` returned non-zero for both. `./luac -p` on empty, `return 1\n`, and `print("abc")\n` exited 0 with empty stdout and empty stderr and did not create `luac.out`. `./luac -p` on `local =\n` exited 1 with `./luac: chunk.lua:1: <name> expected near '='\n`.

| Median of 21 runs after one warmup | Nanoseconds |
| --- | --- |
| Baseline `make linux` | 15723748 |
| Candidate `MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto` | 14188187 |
| Ratio, candidate / baseline | 0.9023412865685713 |

The bar is 0.90. The ratio is above it, so the bar was missed. `enhancement_met` is false. `stable_improvement` is false. No stability protocol was declared or run. `attempt_status` is `closed_missed`. `compares_against_closed_miss_baseline` is false.

Cost, reported and not a second bar: `luac` grew from 225888 bytes to 274888 bytes. `liblua.a` grew from 525710 bytes to 1751350 bytes. The archive growth is the LTO bitcode in the `.a`, not a bar. `binary_size_is_a_bar` is false. `savings_percent` was not computed.

This is one sample on this host. It is not a stable improvement. The closed goal was not reopened. Lua 5.5.x was not substituted. The 0.90 bar was not lowered.

## Unverified

- Whether another host would produce the same ratio.
- `stable_improvement` on more than one host. This attempt did not declare that protocol and did not run it.

## Not done

- No second sample and no retune of the flags, the payload, the clock, or the bar after this ratio.
- No parser or lexer source edit. This attempt did not try one after the miss.
- The closed `-O3` record was not rewritten. Its ratio stays 0.9475223614074023.
- Ghidra was not installed and was not run. That remains not done, not a pass.
- The sealed final surfaces were not opened by the measurement process.
- Nothing was merged.
