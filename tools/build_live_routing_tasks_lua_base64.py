"""Build the frozen Lua 5.4.9 and base64 0.5.3 live-routing tasks.

Every expected answer is derived from the pinned tarballs. No model output
is used. Lua 5.5 is not read. This is not a parse-timing measurement.

usage: build_live_routing_tasks_lua_base64.py [OUTPUT.json]
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LUA_TARBALL = REPO / "targets" / "lua" / "dist" / "lua-5.4.9.tar.gz"
BASE64_TARBALL = REPO / "targets" / "base64" / "dist" / "base64-0.5.3.tar.gz"
LUA_SHA256 = "2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6"
BASE64_SHA256 = "74f83a5396660dfe5a09f0339982c03c44ef018e459a8bfcde8b31ca7444aa42"
DEFAULT_OUT = REPO / "docs" / "a18" / "live" / "tasks_lua_base64_2026-12-04.json"

FORMAT = (
    'Respond with only one JSON object: {"answer": "<string>", "evidence_refs": ["<file:line or a short '
    'derivation step>", ...]}. No markdown. evidence_refs must have at least one entry.'
)

TYPE_PROFILE = {
    "locate": dict(
        needs=["locate"],
        signals=dict(architecture_known=True, symbols_available=True, scope_located=True, indirect_or_cross_module=False,
                     evidence_complete=True, evidence_conflict=False, multistep_state=False,
                     verification_available=True, target_calibrated=True),
        error_cost=dict(retrieval_only=True, affects_contract=False, generates_implementation=False,
                        pollutes_downstream=False, decides_acceptance=False, level="low"),
    ),
    "structure": dict(
        needs=["structure"],
        signals=dict(architecture_known=True, symbols_available=True, scope_located=True, indirect_or_cross_module=False,
                     evidence_complete=True, evidence_conflict=False, multistep_state=False,
                     verification_available=True, target_calibrated=True),
        error_cost=dict(retrieval_only=True, affects_contract=False, generates_implementation=False,
                        pollutes_downstream=False, decides_acceptance=False, level="low"),
    ),
    "explain": dict(
        needs=["explain"],
        signals=dict(architecture_known=True, symbols_available=True, scope_located=False, indirect_or_cross_module=False,
                     evidence_complete=True, evidence_conflict=False, multistep_state=False,
                     verification_available=True, target_calibrated=True),
        error_cost=dict(retrieval_only=False, affects_contract=False, generates_implementation=False,
                        pollutes_downstream=False, decides_acceptance=False, level="low"),
    ),
    "conflict": dict(
        needs=["conflict"],
        signals=dict(architecture_known=True, symbols_available=True, scope_located=True, indirect_or_cross_module=False,
                     evidence_complete=True, evidence_conflict=True, multistep_state=False,
                     verification_available=True, target_calibrated=True),
        error_cost=dict(retrieval_only=False, affects_contract=True, generates_implementation=False,
                        pollutes_downstream=True, decides_acceptance=True, level="high"),
    ),
}


def read_pinned(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        raise SystemExit(f"{path.name} sha256 does not match the pin")
    return data


def member_text(data: bytes, suffix: str) -> str:
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for item in tar.getmembers():
            if item.isfile() and item.name.endswith(suffix):
                return tar.extractfile(item).read().decode("utf-8", "replace").replace("\r\n", "\n")
    raise SystemExit(f"member not found: {suffix}")


def lines_of(text: str) -> list[str]:
    return text.split("\n")


def numbered(lines: list[str], first: int = 1, last: int | None = None) -> str:
    last = len(lines) if last is None else last
    return "\n".join(f"{n:5d}| {lines[n - 1]}" for n in range(first, last + 1))


def find(lines: list[str], pattern: str) -> int:
    for number, line in enumerate(lines, 1):
        if re.search(pattern, line):
            return number
    raise SystemExit(f"pattern not found: {pattern}")


def count_members(lines: list[str], open_pattern: str) -> tuple[int, int, int]:
    start = find(lines, open_pattern)
    end = None
    for number in range(start + 1, len(lines) + 1):
        if lines[number - 1].strip() == "};":
            end = number
            break
    if end is None:
        raise SystemExit(f"struct did not close: {open_pattern}")
    count = 0
    for line in lines[start:end - 1]:
        stripped = line.strip()
        if not stripped or stripped.startswith(("/*", "*", "//")):
            continue
        if ";" in stripped:
            count += 1
    return count, start, end


def encode_with_alphabet(data: bytes, alphabet: str) -> str:
    """Plain base64 using the pinned 6-bit alphabet and '=' padding from the finalizer."""
    if len(alphabet) != 64:
        raise SystemExit("alphabet length")
    out: list[str] = []
    index = 0
    while index + 3 <= len(data):
        number = (data[index] << 16) | (data[index + 1] << 8) | data[index + 2]
        out.append(alphabet[(number >> 18) & 63])
        out.append(alphabet[(number >> 12) & 63])
        out.append(alphabet[(number >> 6) & 63])
        out.append(alphabet[number & 63])
        index += 3
    remaining = data[index:]
    if len(remaining) == 1:
        number = remaining[0] << 16
        out.append(alphabet[(number >> 18) & 63])
        out.append(alphabet[(number >> 12) & 63])
        out.append("==")
    elif len(remaining) == 2:
        number = (remaining[0] << 16) | (remaining[1] << 8)
        out.append(alphabet[(number >> 18) & 63])
        out.append(alphabet[(number >> 12) & 63])
        out.append(alphabet[(number >> 6) & 63])
        out.append("=")
    return "".join(out)


def build() -> dict:
    lua_pin = json.loads((REPO / "targets" / "lua" / "PIN.json").read_text(encoding="utf-8"))
    base64_pin = json.loads((REPO / "targets" / "base64" / "PIN.json").read_text(encoding="utf-8"))
    if lua_pin["tag"] != "5.4.9" or "5.5" in str(lua_pin["tag"]):
        raise SystemExit("refusing to build from a Lua pin other than 5.4.9")
    if base64_pin["tag"] != "v0.5.3":
        raise SystemExit("refusing to build from a base64 pin other than v0.5.3")
    lua_blob = read_pinned(LUA_TARBALL, LUA_SHA256)
    base64_blob = read_pinned(BASE64_TARBALL, BASE64_SHA256)
    if hashlib.sha256(lua_blob).hexdigest() != lua_pin["tarball_sha256"]:
        raise SystemExit("lua tarball does not match PIN.json")
    if hashlib.sha256(base64_blob).hexdigest() != base64_pin["tarball_sha256"]:
        raise SystemExit("base64 tarball does not match PIN.json")

    lua_h = lines_of(member_text(lua_blob, "src/lua.h"))
    lib_h = lines_of(member_text(base64_blob, "include/libbase64.h"))
    tables = member_text(base64_blob, "lib/tables/tables.c")
    lib_c = member_text(base64_blob, "lib/lib.c")
    table_lines = lines_of(tables)
    lib_lines = lines_of(lib_c)

    version_num = None
    release_expr = None
    release_string = None
    for line in lua_h:
        stripped = line.strip()
        match = re.match(r"#define\s+LUA_VERSION_NUM\s+(\d+)\s*$", stripped)
        if match:
            version_num = int(match.group(1))
        if stripped.startswith("#define LUA_VERSION_RELEASE_NUM"):
            release_expr = stripped
        match = re.match(r'#define\s+LUA_VERSION_RELEASE\s+"(\d+)"\s*$', stripped)
        if match:
            release_string = match.group(1)
    if version_num != 504 or release_string != "9":
        raise SystemExit("lua version macros are not 5.4.9")
    if release_expr is None or not re.search(r"LUA_VERSION_NUM\s*\*\s*100\s*\+\s*9", release_expr):
        raise SystemExit("LUA_VERSION_RELEASE_NUM expression is not the pinned one")
    release_num = version_num * 100 + 9
    if release_num != 50409:
        raise SystemExit("release num")

    debug_count, debug_start, debug_end = count_members(lua_h, r"^struct lua_Debug \{")
    if debug_count != 17:
        raise SystemExit(f"lua_Debug member count {debug_count}")
    state_count, state_start, state_end = count_members(lib_h, r"^struct base64_state \{")
    if state_count != 4:
        raise SystemExit(f"base64_state member count {state_count}")

    plain = None
    for line in lib_h:
        if re.search(r"#define\s+BASE64_FORCE_PLAIN\s+\(1\s*<<\s*3\)", line):
            plain = 1 << 3
    if plain != 8:
        raise SystemExit("BASE64_FORCE_PLAIN is not (1 << 3)")

    notes = {"A": 504, "B": 509, "C": 504}
    inconsistent = [name for name in ("A", "B", "C") if notes[name] != version_num]
    if inconsistent != ["B"]:
        raise SystemExit("conflict notes do not match the source")

    alphabet_match = re.search(
        r'base64_table_enc_6bit\[\]\s*=\s*"([A-Za-z0-9+/]*)"\s*"([A-Za-z0-9+/]*)"\s*"([A-Za-z0-9+/]*)"\s*"([A-Za-z0-9+/]*)"\s*;',
        tables,
    )
    if alphabet_match is None:
        raise SystemExit("encode alphabet not found")
    alphabet = "".join(alphabet_match.groups())
    expected_alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    if alphabet != expected_alphabet:
        raise SystemExit("pinned alphabet is not the 64-character table in tables.c")
    if "state->bytes == 2" not in lib_c or "*o++ = '=';" not in lib_c:
        raise SystemExit("padding finalizer not found")
    encoded = encode_with_alphabet(b"hi", alphabet)
    if encoded != "aGk=":
        raise SystemExit(f"encoding of hi is {encoded}")

    sources = {
        "lua.h": lua_h,
        "libbase64.h": lib_h,
        "tables.c": table_lines,
        "lib.c": lib_lines,
    }
    tasks = []

    def add(task_id, target, ttype, question, oracle, files, ranges):
        raw_parts = [question]
        for name in files:
            label = "Lua 5.4.9, pinned" if target == "lua" else "aklomp/base64 0.5.3, pinned"
            raw_parts.append(f"=== {name} ({label}) ===\n{numbered(sources[name])}")
        evidence = []
        for name, first, last in ranges:
            evidence.append(f"{name}:{first}-{last}\n{numbered(sources[name], first, last)}")
        profile = TYPE_PROFILE[ttype]
        tasks.append({
            "task_id": task_id,
            "target": target,
            "task_type": ttype,
            "statement": question,
            "raw_prompt": "\n\n".join(raw_parts) + "\n\n" + FORMAT,
            "context": {
                "requirements": [question, FORMAT],
                "evidence_refs": evidence,
                "hypotheses": [],
                "counterexamples": [],
                "environment_limits": ["no tools and no network; answer from the given text only"],
                "open_issues": [],
                "acceptance": ["the answer passes an independent deterministic check"],
                "summary": question,
            },
            "oracle": oracle,
            "raw_files": files,
            "needs": profile["needs"],
            "signals": profile["signals"],
            "error_cost": profile["error_cost"],
            "mode": "balanced",
            "max_attempts": 3,
            "max_upgrades": 1,
            "deterministic_possible": False,
            "evidence_present": True,
            "evidence_required": True,
            "tool_available": True,
            "reasoning_required": True,
            "clearly_hard": ttype == "conflict",
        })

    version_line = find(lua_h, r"#define\s+LUA_VERSION_MAJOR")
    release_line = find(lua_h, r"#define\s+LUA_VERSION_RELEASE_NUM")
    add(
        "lua-locate-version-release-num",
        "lua",
        "locate",
        "In lua.h of the pinned Lua 5.4.9, what integer does the macro LUA_VERSION_RELEASE_NUM evaluate to? Answer with the decimal number.",
        {"kind": "int", "value": release_num, "base": 10},
        ["lua.h"],
        [("lua.h", version_line, release_line)],
    )
    add(
        "lua-structure-debug-members",
        "lua",
        "structure",
        "How many data members does struct lua_Debug declare in lua.h, including the private i_ci member? Answer with a decimal number.",
        {"kind": "int", "value": debug_count, "base": 10},
        ["lua.h"],
        [("lua.h", debug_start, debug_end)],
    )
    add(
        "lua-conflict-version-notes",
        "lua",
        "conflict",
        "Three notes disagree about lua.h. Note A: LUA_VERSION_NUM is 504. Note B: LUA_VERSION_NUM is 509. Note C: LUA_VERSION_RELEASE is the string 9 and LUA_VERSION_NUM is 504. Which notes are inconsistent with the source? Answer with the note letters, comma separated in ascending order.",
        {"kind": "set", "value": inconsistent},
        ["lua.h"],
        [("lua.h", version_line, release_line)],
    )
    plain_line = find(lib_h, r"#define\s+BASE64_FORCE_PLAIN")
    add(
        "base64-locate-force-plain",
        "base64",
        "locate",
        "In libbase64.h of the pinned aklomp/base64 0.5.3, what integer does the macro BASE64_FORCE_PLAIN evaluate to? Answer with the decimal number.",
        {"kind": "int", "value": plain, "base": 10},
        ["libbase64.h"],
        [("libbase64.h", max(1, plain_line - 2), plain_line + 1)],
    )
    add(
        "base64-structure-state-members",
        "base64",
        "structure",
        "How many data members does struct base64_state declare in libbase64.h? Answer with a decimal number.",
        {"kind": "int", "value": state_count, "base": 10},
        ["libbase64.h"],
        [("libbase64.h", state_start, state_end)],
    )
    alpha_line = find(table_lines, r"base64_table_enc_6bit")
    final_line = find(lib_lines, r"base64_stream_encode_final")
    final_end = find(lib_lines[final_line:], r"^\}") + final_line
    add(
        "base64-explain-encode-hi",
        "base64",
        "explain",
        "Using the plain alphabet in base64_table_enc_6bit and the '=' padding written by base64_stream_encode_final, what is the encoding of the two ASCII bytes h and i (0x68 0x69)? Answer with the encoded characters only.",
        {"kind": "text", "value": encoded},
        ["tables.c", "lib.c"],
        [("tables.c", alpha_line, alpha_line + 5), ("lib.c", final_line, final_end)],
    )
    if len(tasks) != 6:
        raise SystemExit("task count")
    targets = {task["target"] for task in tasks}
    if targets != {"lua", "base64"}:
        raise SystemExit("both targets are required")
    return {
        "spec": "docs/a18/live/SPEC_VARIANTS_2026-12-04.md",
        "variant_id": "lua-base64-tasks",
        "not_a_parse_timing_rerun": True,
        "lua_5_5_substituted": False,
        "sources": [
            {
                "target": "lua",
                "tarball": "targets/lua/dist/lua-5.4.9.tar.gz",
                "sha256": LUA_SHA256,
                "version": "5.4.9",
            },
            {
                "target": "base64",
                "tarball": "targets/base64/dist/base64-0.5.3.tar.gz",
                "sha256": BASE64_SHA256,
                "version": "0.5.3",
            },
        ],
        "answer_format": FORMAT,
        "tasks": tasks,
    }


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(build(), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    out.write_text(text, encoding="utf-8", newline="\n")
    print(hashlib.sha256(text.encode()).hexdigest(), len(json.loads(text)["tasks"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
