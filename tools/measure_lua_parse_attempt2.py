"""Measure the frozen Lua loadbuffer attempt-2 goal.

The candidate is make linux MYCFLAGS="-O3 -flto" MYLDFLAGS=-flto.
The closed candidate was MYCFLAGS=-O3 with no -flto. This script refuses
that candidate, a bar other than 0.90, a source edit, and an uncommitted
goal. One sample does not set stable_improvement. The closed miss medians
are not this run's baseline.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from raee_reverse.path_guard_targets import install, restore  # noqa: E402
from raee_reverse.sandbox import run_sandboxed  # noqa: E402

REPO = ROOT
TARBALL = REPO / "targets" / "lua" / "dist" / "lua-5.4.9.tar.gz"
TARBALL_SHA256 = "2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6"
HARNESS = REPO / "targets" / "lua" / "harness" / "loadbuffer_bench.c"
GOAL = REPO / "docs" / "phase4" / "GOAL_LUA_ATTEMPT2.json"
GOAL_MD = REPO / "docs" / "phase4" / "GOAL_LUA_ATTEMPT2.md"
REPETITIONS = 200000
PAYLOAD_BYTES = 1200000
PAYLOAD_LINE = "x = 1\n"
BAR = 0.90
WARMUP = 1
RUNS = 21
SYNTAX_STDERR = b"./luac: chunk.lua:1: <name> expected near '='\n"
SOURCE_FILES = ("llex.c", "lparser.c", "lcode.c", "lstring.c", "lobject.c")
BASELINE_ARGV = ["make", "linux"]
CANDIDATE_ARGV = ["make", "linux", "MYCFLAGS=-O3 -flto", "MYLDFLAGS=-flto"]
WRITTEN_UNAME = "Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _refuse_goal(goal: dict) -> None:
    if goal.get("ratio_max") != 0.9 or goal.get("flto") is not True:
        raise SystemExit("refusing a bar other than 0.90 or a candidate without -flto")
    if goal.get("source_edit") is not False or goal.get("harness_source_edited") is not False:
        raise SystemExit("refusing a source edit")
    if goal.get("supersedes_closed_lua_goal") is not False or goal.get("supersedes_closed_goal") is not False:
        raise SystemExit("refusing a goal that supersedes the closed Lua miss")
    if goal.get("stability_protocol_declared") is not False:
        raise SystemExit("refusing a declared stability protocol this attempt did not freeze as false")
    if goal.get("stable_improvement_allowed_for_one_sample") is not False:
        raise SystemExit("refusing a one-sample stable improvement")
    if goal.get("candidate_is_o3_without_flto") is not False:
        raise SystemExit("refusing the closed MYCFLAGS=-O3 candidate")
    if goal.get("baseline_argv") != BASELINE_ARGV or goal.get("candidate_argv") != CANDIDATE_ARGV:
        raise SystemExit("refusing a candidate other than MYCFLAGS=-O3 -flto and MYLDFLAGS=-flto")
    if goal.get("payload_repetitions") != REPETITIONS or goal.get("payload_bytes") != PAYLOAD_BYTES:
        raise SystemExit("refusing a payload other than the frozen chunk")
    if goal.get("payload_line") != PAYLOAD_LINE:
        raise SystemExit("refusing a payload other than the frozen chunk")
    if goal.get("runs") != RUNS or goal.get("warmup_excluded") != WARMUP or goal.get("threads") != 1:
        raise SystemExit("refusing a sample size other than one warmup and 21 runs on one thread")
    if goal.get("tarball_sha256") != TARBALL_SHA256:
        raise SystemExit("refusing a tarball pin other than the frozen Lua 5.4.9 pin")
    if goal.get("closed_lua_ratio_is_not_this_baseline") is not True:
        raise SystemExit("refusing a comparison against the closed miss baseline")
    if "MYCFLAGS=-O3" in str(goal.get("candidate_argv")) and "-flto" not in "".join(goal.get("candidate_argv", [])):
        raise SystemExit("refusing the closed MYCFLAGS=-O3 candidate")


def _goal_commit() -> str:
    status = subprocess.run(
        ["git", "status", "--porcelain", "--", "docs/phase4/GOAL_LUA_ATTEMPT2.md", "docs/phase4/GOAL_LUA_ATTEMPT2.json"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    if status.stdout.strip():
        raise SystemExit("refusing to measure: the frozen Lua attempt-2 goal has uncommitted changes")
    log = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", "docs/phase4/GOAL_LUA_ATTEMPT2.md"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    sha = log.stdout.strip()
    if len(sha) != 40:
        raise SystemExit("refusing to measure: the frozen Lua attempt-2 goal is not committed")
    return sha


def _extract(dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    blob = TARBALL.read_bytes()
    if _sha(blob) != TARBALL_SHA256:
        raise SystemExit("tarball sha256 does not match the frozen pin")
    root = dest.resolve()
    with tarfile.open(TARBALL, "r:gz") as archive:
        for member in archive.getmembers():
            target = (root / member.name).resolve()
            if target != root and root not in target.parents:
                raise SystemExit(f"tarball path escapes the work directory: {member.name}")
            archive.extract(member, root)
    return root / "lua-5.4.9"


def _echo_flags(text: str) -> dict:
    cflags = ""
    ldflags = ""
    for line in text.splitlines():
        if line.startswith("CFLAGS=") and not cflags:
            cflags = line
        elif line.startswith("LDFLAGS=") and not ldflags:
            ldflags = line
    return {
        "cflags_line": cflags,
        "ldflags_line": ldflags,
        "cflags_has_o2": "-O2" in cflags,
        "cflags_has_o3": "-O3" in cflags,
        "cflags_has_flto": "-flto" in cflags,
        "ldflags_has_flto": "-flto" in ldflags,
    }


def _source_hashes(source: Path) -> dict:
    hashes = {}
    for name in SOURCE_FILES:
        hashes[name] = _sha((source / "src" / name).read_bytes())
    return hashes


def _build(source: Path, argv: list[str]) -> dict:
    result = run_sandboxed(
        argv,
        work_dir=source,
        timeout=300,
        cpu_seconds=240,
        fsize_bytes=200_000_000,
        max_output_bytes=8_000_000,
    )
    echo_argv = ["make", "echo", *argv[2:]]
    echo = run_sandboxed(
        echo_argv,
        work_dir=source,
        timeout=30,
        cpu_seconds=10,
        fsize_bytes=1_000_000,
        max_output_bytes=100_000,
    )
    luac = source / "src" / "luac"
    lib = source / "src" / "liblua.a"
    llex = source / "src" / "llex.o"
    text = echo["stdout"].decode("utf-8", "replace")
    flags = _echo_flags(text)
    lto = llex.is_file() and b".gnu.lto_" in llex.read_bytes()
    stderr_tail = None
    if result["returncode"] != 0 or result["truncated"]:
        stderr_tail = result["stderr"][-2000:].decode("utf-8", "replace")
    return {
        "make_exit": result["returncode"],
        "truncated": result["truncated"],
        "rlimits_applied": result["rlimits_applied"],
        "network_namespace": result["network_namespace"],
        "luac_exists": luac.is_file(),
        "luac_bytes": luac.stat().st_size if luac.is_file() else None,
        "liblua_bytes": lib.stat().st_size if lib.is_file() else None,
        "llex_has_lto_section": lto,
        "make_stderr_tail": stderr_tail,
        **flags,
    }


def _compile(source: Path, dest: Path, flto: bool) -> bool:
    argv = ["gcc", "-O2"]
    if flto:
        argv.append("-flto")
    argv.extend(
        [
            "-I",
            str(source / "src"),
            "-o",
            str(dest),
            str(HARNESS),
            str(source / "src" / "liblua.a"),
            "-lm",
            "-ldl",
        ]
    )
    result = run_sandboxed(
        argv,
        work_dir=source,
        timeout=120,
        cpu_seconds=90,
        fsize_bytes=80_000_000,
        max_output_bytes=1_000_000,
    )
    return result["returncode"] == 0 and not result["truncated"] and dest.is_file()


def _parse_line(stdout: bytes) -> tuple[int, int, int] | None:
    text = stdout.decode("ascii", "replace").strip()
    if not text.startswith("rc="):
        return None
    parts = {}
    for item in text.split():
        key, value = item.split("=", 1)
        parts[key] = int(value)
    return parts["rc"], parts["ns"], parts["len"]


def _bench(binary: Path, work: Path, mode: str) -> dict:
    result = run_sandboxed(
        [str(binary), str(REPETITIONS), mode],
        work_dir=work,
        timeout=30,
        cpu_seconds=20,
        fsize_bytes=5_000_000,
        max_output_bytes=10_000,
    )
    parsed = _parse_line(result["stdout"]) if not result["truncated"] and result["returncode"] == 0 else None
    return {"parsed": parsed, "returncode": result["returncode"], "truncated": result["truncated"]}


def _cli(luac: Path, parent: Path, name: str, data: bytes | None, args: list[str]) -> dict:
    work = parent / name
    work.mkdir(parents=True, exist_ok=True)
    copy = work / "luac"
    copy.write_bytes(luac.read_bytes())
    copy.chmod(0o755)
    if data is not None:
        (work / "chunk.lua").write_bytes(data)
    result = run_sandboxed(
        ["./luac", *args],
        work_dir=work,
        stdin=b"",
        timeout=20,
        cpu_seconds=10,
        fsize_bytes=5_000_000,
        max_output_bytes=1_000_000,
    )
    return {
        "exit_code": result["returncode"],
        "stdout": result["stdout"],
        "stderr": result["stderr"],
        "truncated": result["truncated"],
        "output_exists": (work / "luac.out").exists(),
    }


def _cli_ok(luac: Path, parent: Path) -> bool:
    specs = [
        ("empty", b"", ["-p", "chunk.lua"], 0, b"", b""),
        ("return1", b"return 1\n", ["-p", "chunk.lua"], 0, b"", b""),
        ("print_abc", b'print("abc")\n', ["-p", "chunk.lua"], 0, b"", b""),
        ("syntax", b"local =\n", ["-p", "chunk.lua"], 1, b"", SYNTAX_STDERR),
    ]
    ok = True
    for name, data, args, exit_code, stdout, stderr in specs:
        row = _cli(luac, parent, name, data, args)
        ok = ok and (
            not row["truncated"]
            and row["exit_code"] == exit_code
            and row["stdout"] == stdout
            and row["stderr"] == stderr
            and row["output_exists"] is False
        )
    return ok


def _environment() -> dict:
    cpu = ""
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        cpu = ""
    uname = subprocess.run(["uname", "-srvm"], capture_output=True, text=True, check=False)
    gcc = subprocess.run(["gcc", "-dumpversion"], capture_output=True, text=True, check=False)
    full = subprocess.run(["gcc", "--version"], capture_output=True, text=True, check=False)
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "uname": uname.stdout.strip(),
        "gcc": gcc.stdout.strip(),
        "gcc_version_line": full.stdout.splitlines()[0].strip() if full.stdout else "",
        "cpu": cpu,
        "nproc": os.cpu_count(),
    }


def main() -> int:
    if not GOAL.is_file() or not GOAL_MD.is_file():
        raise SystemExit("refusing to measure: the frozen Lua attempt-2 goal is missing")
    goal = json.loads(GOAL.read_text(encoding="utf-8"))
    _refuse_goal(goal)
    if len(sys.argv) != 3:
        raise SystemExit("usage: measure_lua_parse_attempt2.py WORK OUT")
    goal_commit = _goal_commit()
    work = Path(sys.argv[1])
    out = Path(sys.argv[2])
    work.mkdir(parents=True, exist_ok=True)
    original = install(REPO)
    environment = _environment()
    report: dict = {
        "goal": "docs/phase4/GOAL_LUA_ATTEMPT2.json",
        "goal_commit": goal_commit,
        "attempt_kind": "new_host_new_goal",
        "synthetic": False,
        "bar": BAR,
        "threads": 1,
        "environment": environment,
        "environment_matches_goal_host": environment.get("uname") == WRITTEN_UNAME,
        "compares_against_closed_miss_baseline": False,
        "closed_lua_goal_remains": "missed",
        "closed_lua_ratio_not_used": goal.get("closed_lua_ratio"),
        "enhancement_met": False,
        "stable_improvement": False,
        "stability_protocol_declared": False,
        "attempt_status": "not_done",
    }
    try:
        baseline_src = _extract(work / "baseline")
        candidate_src = _extract(work / "candidate")
        base_hashes = _source_hashes(baseline_src)
        cand_hashes = _source_hashes(candidate_src)
        report["source_hashes_match"] = base_hashes == cand_hashes
        report["baseline_source_sha256"] = base_hashes
        base_build = _build(baseline_src, BASELINE_ARGV)
        cand_build = _build(candidate_src, CANDIDATE_ARGV)
        report["baseline_build"] = base_build
        report["candidate_build"] = cand_build
        base_flags_ok = (
            base_build["cflags_has_o2"]
            and not base_build["cflags_has_o3"]
            and not base_build["cflags_has_flto"]
            and not base_build["ldflags_has_flto"]
            and not base_build["llex_has_lto_section"]
        )
        cand_flags_ok = (
            base_build["make_exit"] == 0
            and cand_build["make_exit"] == 0
            and not base_build["truncated"]
            and not cand_build["truncated"]
            and base_build["luac_exists"]
            and cand_build["luac_exists"]
            and cand_build["cflags_has_o3"]
            and cand_build["cflags_has_flto"]
            and cand_build["ldflags_has_flto"]
            and cand_build["llex_has_lto_section"]
            and report["source_hashes_match"]
            and base_flags_ok
        )
        base_bin = work / "baseline-bench"
        cand_bin = work / "candidate-bench"
        if not cand_flags_ok:
            report["attempt_status"] = "closed_missed"
            report["delivery"] = "baseline or candidate build did not match the frozen flags; enhancement not met"
        elif not (_compile(baseline_src, base_bin, False) and _compile(candidate_src, cand_bin, True)):
            report["attempt_status"] = "closed_missed"
            report["delivery"] = "harness link failed; enhancement not met"
        else:
            base_bad = _bench(base_bin, work / "base-bad", "bad")
            cand_bad = _bench(cand_bin, work / "cand-bad", "bad")
            base_samples = []
            cand_samples = []
            base_ok = True
            cand_ok = True
            for index in range(WARMUP + RUNS):
                base_row = _bench(base_bin, work / f"base-speed-{index}", "speed")
                cand_row = _bench(cand_bin, work / f"cand-speed-{index}", "speed")
                if base_row["parsed"] is None or base_row["parsed"][0] != 0 or base_row["parsed"][2] != PAYLOAD_BYTES:
                    base_ok = False
                else:
                    base_samples.append(base_row["parsed"][1])
                if cand_row["parsed"] is None or cand_row["parsed"][0] != 0 or cand_row["parsed"][2] != PAYLOAD_BYTES:
                    cand_ok = False
                else:
                    cand_samples.append(cand_row["parsed"][1])
            base_measured = base_samples[WARMUP:] if len(base_samples) >= WARMUP else []
            cand_measured = cand_samples[WARMUP:] if len(cand_samples) >= WARMUP else []
            cli_ok = _cli_ok(baseline_src / "src" / "luac", work / "cli-base") and _cli_ok(
                candidate_src / "src" / "luac", work / "cli-cand"
            )
            bad_ok = (
                base_bad["parsed"] is not None
                and cand_bad["parsed"] is not None
                and base_bad["parsed"][0] != 0
                and cand_bad["parsed"][0] != 0
            )
            correct = (
                base_ok
                and cand_ok
                and len(base_measured) == RUNS
                and len(cand_measured) == RUNS
                and cli_ok
                and bad_ok
            )
            base_median = statistics.median(base_measured) if len(base_measured) == RUNS else None
            cand_median = statistics.median(cand_measured) if len(cand_measured) == RUNS else None
            ratio = None
            if base_median and cand_median is not None and base_median > 0:
                ratio = cand_median / base_median
            met = bool(correct and ratio is not None and ratio <= BAR)
            report.update(
                {
                    "correct": correct,
                    "cli_ok": cli_ok,
                    "bad_chunk_rejected": bad_ok,
                    "baseline_samples_ns": base_measured,
                    "candidate_samples_ns": cand_measured,
                    "baseline_median_ns": base_median,
                    "candidate_median_ns": cand_median,
                    "ratio_candidate_over_baseline": ratio,
                    "baseline_luac_bytes": base_build["luac_bytes"],
                    "candidate_luac_bytes": cand_build["luac_bytes"],
                    "baseline_liblua_bytes": base_build["liblua_bytes"],
                    "candidate_liblua_bytes": cand_build["liblua_bytes"],
                    "binary_size_is_a_bar": False,
                    "enhancement_met": met,
                    "stable_improvement": False,
                    "attempt_status": "closed_met" if met else "closed_missed",
                    "sample_size": RUNS,
                    "warmup_excluded": WARMUP,
                    "delivery": (
                        "enhancement met on this single sample; stable_improvement is false"
                        if met
                        else "lua parse attempt 2 not met"
                    ),
                }
            )
    except Exception as exc:
        report["attempt_status"] = "closed_missed"
        report["enhancement_met"] = False
        report["stable_improvement"] = False
        report["error"] = f"{type(exc).__name__}: {exc}"
        report["delivery"] = "measurement failed; enhancement not met"
    finally:
        restore(original)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "enhancement_met": report.get("enhancement_met"),
                "ratio": report.get("ratio_candidate_over_baseline"),
                "correct": report.get("correct"),
                "attempt_status": report.get("attempt_status"),
                "stable_improvement": report.get("stable_improvement"),
                "baseline_median_ns": report.get("baseline_median_ns"),
                "candidate_median_ns": report.get("candidate_median_ns"),
                "environment_matches_goal_host": report.get("environment_matches_goal_host"),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
