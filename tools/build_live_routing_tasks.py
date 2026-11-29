"""Build the frozen live routing task set from the pinned zlib 1.4 tarball.

Every expected answer is derived from the pinned source text or from the
Python standard library zlib/crc32 functions. No model output is used. The
output file is hashed in docs/a18/live/SPEC.md before any model call.

usage: build_live_routing_tasks.py [OUTPUT.json]
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import tarfile
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TARBALL = REPO / "targets" / "zlib" / "dist" / "zlib-1.4.tar.gz"
TARBALL_SHA256 = "02dd159783677a749c04adbdd02b55b8a2bcc7e054f51b76b549199a916ad584"
DEFAULT_OUT = REPO / "docs" / "a18" / "live" / "tasks_2026-11-28.json"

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
    "counterexample": dict(
        needs=["counterexample"],
        signals=dict(architecture_known=True, symbols_available=True, scope_located=True, indirect_or_cross_module=False,
                     evidence_complete=True, evidence_conflict=False, multistep_state=True,
                     verification_available=True, target_calibrated=True),
        error_cost=dict(retrieval_only=False, affects_contract=True, generates_implementation=False,
                        pollutes_downstream=True, decides_acceptance=True, level="high"),
    ),
}


def load_sources() -> dict[str, list[str]]:
    data = TARBALL.read_bytes()
    if hashlib.sha256(data).hexdigest() != TARBALL_SHA256:
        raise SystemExit("zlib tarball sha256 does not match the pin")
    out = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.count("/") == 1:
                name = member.name.split("/", 1)[1]
                if name in {"adler32.c", "crc32.c", "deflate.h", "zutil.h", "zlib.h"}:
                    text = tar.extractfile(member).read().decode("utf-8", "replace")
                    out[name] = text.replace("\r\n", "\n").split("\n")
    return out


def numbered(lines: list[str], first: int = 1, last: int | None = None) -> str:
    last = len(lines) if last is None else last
    return "\n".join(f"{n:5d}| {lines[n - 1]}" for n in range(first, last + 1))


def find(lines: list[str], pattern: str) -> int:
    for number, line in enumerate(lines, 1):
        if re.search(pattern, line):
            return number
    raise SystemExit(f"pattern not found: {pattern}")


def build() -> dict:
    src = load_sources()
    adler, crc, dh, zu, zh = (src[k] for k in ("adler32.c", "crc32.c", "deflate.h", "zutil.h", "zlib.h"))
    tasks = []

    def add(task_id, ttype, question, expected_oracle, files, ranges, extra_context="", family=""):
        """files: list of file names given whole in the raw prompt.
        ranges: list of (file, first, last) given in the compressed evidence."""
        raw_parts = [f"{question}\n{extra_context}".strip()]
        for name in files:
            raw_parts.append(f"=== {name} (zlib 1.4, pinned) ===\n{numbered(src[name])}")
        evidence = []
        for name, first, last in ranges:
            evidence.append(f"{name}:{first}-{last}\n{numbered(src[name], first, last)}")
        profile = TYPE_PROFILE[ttype]
        tasks.append({
            "task_id": task_id,
            "task_type": ttype,
            "statement": question,
            "raw_prompt": "\n\n".join(raw_parts) + "\n\n" + FORMAT,
            "context": {
                "requirements": [f"{question}\n{extra_context}".strip(), FORMAT],
                "evidence_refs": evidence,
                "hypotheses": [],
                "counterexamples": [],
                "environment_limits": ["no tools and no network; answer from the given text only"],
                "open_issues": [],
                "acceptance": ["the answer passes an independent deterministic check"],
                "summary": question,
            },
            "oracle": expected_oracle,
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
            "clearly_hard": ttype in {"conflict", "counterexample"},
        })

    def rng(name, lines, pattern, before=1, after=3):
        n = find(lines, pattern)
        return (name, max(1, n - before), min(len(lines), n + after))

    # locate
    add("locate-adler-base", "locate", "In adler32.c, what integer is the macro BASE defined as? Answer with the decimal number.",
        {"kind": "int", "value": 65521, "base": 10}, ["adler32.c"], [rng("adler32.c", adler, r"#define BASE")])
    add("locate-adler-nmax", "locate", "In adler32.c, what integer is the macro NMAX defined as? Answer with the decimal number.",
        {"kind": "int", "value": 5552, "base": 10}, ["adler32.c"], [rng("adler32.c", adler, r"#define NMAX")])
    add("locate-zutil-max-match", "locate", "In zutil.h, what integer is the macro MAX_MATCH defined as? Answer with the decimal number.",
        {"kind": "int", "value": 258, "base": 10}, ["zutil.h"], [rng("zutil.h", zu, r"#define MIN_MATCH", 0, 3)])
    add("locate-crc-poly", "locate", "In crc32.c, what is the value of the macro POLY? Answer in hexadecimal.",
        {"kind": "int", "value": 0xEDB88320, "base": 16}, ["crc32.c"], [rng("crc32.c", crc, r"#define POLY")])
    # structure
    members = 0
    start = find(zh, r"^typedef struct z_stream_s")
    end = find(zh, r"^\} z_stream;")
    for line in zh[start:end - 1]:
        if re.search(r";\s*(/\*.*)?$", line) and not line.strip().startswith("/*") and "*/" not in line.split(";")[0]:
            members += 1
    assert members == 14, members
    add("structure-zstream-members", "structure", "How many data members does the struct z_stream_s declare in zlib.h? Answer with a decimal number.",
        {"kind": "int", "value": members, "base": 10}, ["zlib.h"], [("zlib.h", start, end)])
    add("structure-l-codes", "structure", "In deflate.h, what integer value does the macro L_CODES evaluate to? Answer with the decimal number.",
        {"kind": "int", "value": 256 + 1 + 29, "base": 10}, ["deflate.h"], [("deflate.h", find(dh, r"#define LENGTH_CODES") - 1, find(dh, r"#define D_CODES") + 1)])
    add("structure-heap-size", "structure", "In deflate.h, what integer value does the macro HEAP_SIZE evaluate to? Answer with the decimal number.",
        {"kind": "int", "value": 2 * 286 + 1, "base": 10}, ["deflate.h"], [("deflate.h", find(dh, r"#define LENGTH_CODES") - 1, find(dh, r"#define MAX_BITS") + 1)])
    negatives = [n for n in zh if re.match(r"#define Z_[A-Z_]+\s+\(-\d+\)", n)]
    # Z_DEFAULT_COMPRESSION is (-1) but is not a return code
    return_codes = [n for n in negatives if "COMPRESSION" not in n]
    assert len(return_codes) == 6
    first_rc = find(zh, r"#define Z_ERRNO")
    add("structure-negative-return-codes", "structure",
        "In zlib.h, how many distinct return codes are defined with a negative value (the Z_ERRNO to Z_VERSION_ERROR group, not Z_DEFAULT_COMPRESSION)? Answer with a decimal number.",
        {"kind": "int", "value": 6, "base": 10}, ["zlib.h"], [("zlib.h", first_rc - 4, first_rc + 8)])
    # explain (computation)
    add("explain-adler-wikipedia", "explain", "What is the Adler-32 checksum, as zlib computes it with the default initial value 1, of the ASCII string Wikipedia (9 bytes)? Answer as 8 hex digits.",
        {"kind": "int", "value": zlib.adler32(b"Wikipedia"), "base": 16}, ["adler32.c"], [("adler32.c", find(adler, r"uLong ZEXPORT adler32_z"), find(adler, r"return adler \| \(sum2 << 16\);"))])
    add("explain-crc-check", "explain", "What is the CRC-32 checksum, as zlib computes it with the default initial value, of the ASCII string 123456789 (9 bytes)? Answer as 8 hex digits.",
        {"kind": "int", "value": zlib.crc32(b"123456789"), "base": 16}, ["crc32.c"], [rng("crc32.c", crc, r"#define POLY", 1, 3)])
    n = 5553
    add("explain-adler-ff-5553", "explain", "What is the Adler-32 checksum, with the default initial value 1, of a byte string consisting of 5553 bytes that are all 0xFF? Answer as 8 hex digits. Note the code path crossing NMAX must give the same value as the mathematical definition.",
        {"kind": "int", "value": zlib.adler32(b"\xff" * n), "base": 16}, ["adler32.c"], [("adler32.c", find(adler, r"do length NMAX blocks"), find(adler, r"return adler \| \(sum2 << 16\);"))])
    init, buf = 0xFFF0FFF0, b"\xff"
    add("explain-adler-len1-path", "explain",
        "Trace adler32_z(adler=0xFFF0FFF0, buf={0xFF}, len=1) through the len == 1 fast path in adler32.c. What does it return? Answer as 8 hex digits.",
        {"kind": "int", "value": zlib.adler32(buf, init), "base": 16}, ["adler32.c"], [("adler32.c", find(adler, r"uLong ZEXPORT adler32_z"), find(adler, r"in case short lengths"))])
    # conflict
    nmax_ok = lambda m: 255 * m * (m + 1) // 2 + (m + 1) * 65520 <= 2**32 - 1
    assert nmax_ok(5552) and not nmax_ok(5553)
    add("conflict-nmax-notes", "conflict",
        "Three analyst notes disagree about adler32.c. Note 1: NMAX is 5552, the largest n with 255n(n+1)/2 + (n+1)(BASE-1) <= 2^32-1. Note 2: NMAX is 5553, the largest n satisfying that same inequality. Note 3: NMAX is 5552 and the inequality has no relation to overflow. Which notes are inconsistent with the source comment and the arithmetic? Answer with the note numbers, comma separated in ascending order.",
        {"kind": "set", "value": ["2", "3"]}, ["adler32.c"], [rng("adler32.c", adler, r"#define BASE", 0, 3)])
    add("conflict-crc-poly-notes", "conflict",
        "Three notes disagree about crc32.c. Note A: the code builds its table from the non-reflected polynomial 0x04c11db7. Note B: the code uses POLY 0xedb88320, the reflected form of the CRC-32 polynomial. Note C: the code uses 0x82f63b78 (CRC-32C). Which note is consistent with the source? Answer with exactly one letter.",
        {"kind": "set", "value": ["B"]}, ["crc32.c"], [rng("crc32.c", crc, r"#define POLY")])
    add("conflict-heap-notes", "conflict",
        "Three notes disagree about deflate.h. Note A: L_CODES is 288. Note B: L_CODES is 286 (LITERALS+1+LENGTH_CODES). Note C: HEAP_SIZE is 572. Which notes are inconsistent with the source? Answer with the letters, comma separated in ascending order.",
        {"kind": "set", "value": ["A", "C"]}, ["deflate.h"], [("deflate.h", find(dh, r"#define LENGTH_CODES") - 1, find(dh, r"#define MAX_BITS") + 1)])
    add("conflict-return-code-notes", "conflict",
        "Four notes disagree about zlib.h. Note A: Z_BUF_ERROR is -4. Note B: Z_MEM_ERROR is -4. Note C: Z_DATA_ERROR is -3. Note D: Z_STREAM_ERROR is -1. Which notes are inconsistent with the source? Answer with the letters, comma separated in ascending order.",
        {"kind": "set", "value": ["A", "D"]}, ["zlib.h"], [("zlib.h", first_rc - 4, first_rc + 8)])
    # counterexample (checked by running the claim)
    add("counter-adler-halves", "counterexample",
        "Claim: for every non-empty byte string, the high 16 bits of its Adler-32 (sum2) are greater than or equal to its low 16 bits (sum1). Give a byte string, as lowercase hex, that falsifies the claim. Answer with the hex string only.",
        {"kind": "adler_high_lt_low"}, ["adler32.c"], [("adler32.c", find(adler, r"uLong ZEXPORT adler32_z"), find(adler, r"return adler \| \(sum2 << 16\);"))])
    add("counter-adler-collision", "counterexample",
        "Claim: two different byte strings of the same length 3 never have the same Adler-32. Give two different 3-byte strings as lowercase hex, comma separated (for example 010203,040506), that have the same Adler-32 and falsify the claim.",
        {"kind": "adler_collision3"}, ["adler32.c"], [("adler32.c", find(adler, r"#define DO1"), find(adler, r"#define DO16"))])
    add("counter-adler-sum1-zero", "counterexample",
        "Claim: no byte string has an Adler-32 whose low 16 bits (sum1) are exactly 0 when started from the default initial value 1. Give a byte string, as lowercase hex, of at most 300 bytes that falsifies the claim. Answer with the hex string only.",
        {"kind": "adler_sum1_zero", "max_bytes": 300}, ["adler32.c"], [("adler32.c", find(adler, r"uLong ZEXPORT adler32_z"), find(adler, r"return adler \| \(sum2 << 16\);"))])
    add("counter-crc-linearity", "counterexample",
        "Claim: for any two byte strings a and b of equal length, crc32(a XOR b) == crc32(a) XOR crc32(b), using zlib's crc32 with the default initial value. Give two equal-length non-empty strings as lowercase hex, comma separated, that falsify the claim.",
        {"kind": "crc_nonlinear"}, ["crc32.c"], [rng("crc32.c", crc, r"#define POLY", 1, 3)])
    return {
        "spec": "docs/a18/live/SPEC.md",
        "source": {"tarball": "targets/zlib/dist/zlib-1.4.tar.gz", "sha256": TARBALL_SHA256},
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
