# AGENTS.md

Instructions for coding agents working in this checkout. Human project introduction: `README.md`. Delivery status: `docs/DELIVERY.md`.

## What this repository is

RAEE Reverse Lite is a local evidence ledger and compatibility-analysis tool. Version 0.1.0 records requirements, artifacts, observations, claims, retractions, and task state. It also ships frozen measurements, sandbox execution, and a five-policy live routing comparison.

A finished command is not a verified claim. `ok: true` means the command finished. `accepted_pass` is a derived gate, not a confidence score. `rrl gate` exits 0 only when that claim's `accepted_pass` is true, and exits 2 otherwise.

The method reference is [jinxinche/RAEE](https://github.com/jinxinche/RAEE). This repository does not modify that one.

The eight files `README.zh-CN.md`, `README.zh-TW.md`, `README.ja.md`, `README.ko.md`, `README.es.md`, `README.fr.md`, `README.de.md`, and `README.pt.md` are natural-language introductions translated from `README.md`. They are not programming-language targets. Do not add programming-language targets.

## Layout

- `src/raee_reverse/` — library, CLI (`python3 -m raee_reverse` / `rrl`), MCP stdio server
- `tools/` — measurement, check, and runner scripts
- `tests/` — core suite; committed ids in `tests/COLLECTED_IDS.txt`
- `targets/` — pinned trees and acceptance sets (zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3)
- `config/` — model profiles and prices; live MiniMax files under `config/live/`
- `generated/` and `repro/` — baselines
- `docs/` — delivery, evidence, goals, CI notes, routing records
- `samples/dev/` — synthetic development sample

Supported Python: `>=3.11,<3.16`. No runtime dependencies. `pytest` is the `dev` extra. `r2pipe` is the `engines` extra.

## Install, test, and run

Work from the repository root. Always set `PYTHONPATH=src` so the package under `src/raee_reverse` is the one imported.

```bash
python3 -m pip install ".[dev]"
PYTHONPATH=src python3 -m raee_reverse --version
PYTHONPATH=src python3 -m pytest -q --tb=line
PYTHONPATH=src python3 tools/check_collection_floor.py
```

`python3 -m raee_reverse --version` prints `raee-reverse-lite 0.1.0`. The collection floor check must print `collection floor matches N tests` for the current tree. If you add tests, append only the new ids to `tests/COLLECTED_IDS.txt`. Do not remove existing ids.

Minimal CLI (use a throwaway `--root`):

```bash
PYTHONPATH=src python3 -m raee_reverse --root /tmp/rrl-work init
PYTHONPATH=src python3 -m raee_reverse --root /tmp/rrl-work status
PYTHONPATH=src python3 -m raee_reverse --help
```

MCP stdio server:

```bash
PYTHONPATH=src python3 -m raee_reverse.mcp_server --root /tmp/rrl-work
```

Offline routing (no model request):

```bash
PYTHONPATH=src python3 -m raee_reverse --root /tmp/rrl-route route \
  --task-json /tmp/route-task.json \
  --profiles config/model_profiles.json \
  --prices config/prices.json
```

Live five-policy runner help and a dry run (no model request):

```bash
PYTHONPATH=src python3 tools/run_live_routing.py --help
PYTHONPATH=src python3 tools/run_live_routing.py /tmp/live-dry-run.json --dry-run
```

Do not start a paid live model run unless the user explicitly authorizes that paid run. A live run reads the API key only from the environment variable named by `--key-env` (default `MINIMAX_API_KEY`). Never write, print, commit, or log any API key. Do not read secret files.

Do not wire Codex, OpenAI, or any new model into the live runner unless the user explicitly asks for that routing change.

## Honesty rules

- Work must be runnable and verifiable.
- Report implemented, executed, unverified, and unfinished separately.
- Never lower gates, delete or loosen failing tests, hide counterexamples, invent results or savings, rewrite closed miss records, or swap targets for an easy win.
- Report synthetic and real results separately.
- `savings_percent` stays null unless a real justified savings claim exists.
- `stable_improvement` stays false.
- Closed misses stay missed. Do not reopen them by changing the metric or the target.

## Files that must not change

Do not edit `src/raee_reverse/path_guard.py`. It must stay byte-identical. SHA-256: `ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64`. Extra path denials, if ever needed, belong in `src/raee_reverse/path_guard_targets.py`.

Do not rewrite these frozen goal files or the paid partial result:

- `docs/a18/live/GOAL_HARNESS_RERUN_2026-12-11.md`
- `docs/a18/live/goal_harness_rerun_2026-12-11.json`
- `docs/a18/live/run_2026-12-11/harness_rerun.json` (SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`)

That paid run is partial: `completed` false, `guard_tripped` `wall-clock deadline reached`. Do not rewrite it as complete. Read `docs/a18/live/run_2026-12-11/PARTIAL.md` before quoting it.

Other frozen goals, seals, and closed records under `docs/phase4/`, `docs/evidence/`, `docs/a18/`, `docs/a19/`, and `targets/` are hashed by tests. Do not edit them to force a pass.

Hashed or compared text files must stay LF. `.gitattributes` already marks those paths `text eol=lf`. If you add a text file whose bytes are hashed or compared, keep LF and add the matching `.gitattributes` line.

## Change rules

- Prefer the smallest change that matches the request.
- Do not change runtime behavior unless a real defect blocks the documented commands.
- If you change behavior, add or update tests and keep the collection floor in sync.
- Keep `README.md` and the eight introductions consistent if you edit introductions. `tests/test_introductions.py` requires the recorded honesty markers. Do not rewrite those introductions unless the task asks for it.
- After code or test changes, run the install, pytest, and collection-floor commands above and report the exact commands and results.
