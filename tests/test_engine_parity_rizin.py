"""The rizin parity record is this run, and the closed radare2 miss stays a miss."""

import hashlib
import json
from pathlib import Path

from raee_reverse.engine_parity import compare_catalogs, parse_ghidra_export

REPO = Path(__file__).resolve().parents[1]
RECORD = REPO / "docs" / "evidence" / "engine_parity_rizin.json"
CLOSED = REPO / "docs" / "evidence" / "engine_parity_zlib.json"
RESULT = REPO / "docs" / "optional" / "RIZIN_PARITY.md"
CHECKS = REPO / "docs" / "optional" / "CHECKS.md"
GHIDRA = REPO / "docs" / "evidence" / "zlib_phase2.json"
GUARD = REPO / "src" / "raee_reverse" / "path_guard.py"

RECORD_SHA = "ead6048a6645f1a4ebc948af5bbf5151987f0a52864cc9cf834d4e9bf15059ee"
CLOSED_SHA = "9c9727fe765426fa2482ec0dbf8a0642e5072a283c0b4d993b0a1f1d4de3b374"
RESULT_SHA = "1b40751b3f144e9831d9339baa37c7e87193447981c7b332f859fc6a61908cca"
GUARD_SHA = "ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64"


def _logical(data: bytes) -> bytes:
    if b"\0" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def test_rizin_record_is_a_disagreement_and_not_a_pass():
    raw = RECORD.read_bytes()
    assert hashlib.sha256(_logical(raw)).hexdigest() == RECORD_SHA
    record = json.loads(raw)
    assert record["kind"] == "zlib-1.4-engine-parity-rizin"
    assert record["parity_executed"] is True
    assert record["identical"] is False
    assert record["accepted_pass"] is False
    assert record["savings_percent"] is None
    assert record["replaces_closed_radare2_record"] is False
    assert record["closed_radare2_record"] == "docs/evidence/engine_parity_zlib.json"
    assert record["same_binary"] is True
    assert record["backup_entry_matches_elf"] is True
    assert record["install"]["rizin_runnable"] is True
    assert record["install"]["ubuntu_archive_lists_contain_package_rizin"] is False
    assert record["install"]["radare2_installed_for_this_run"] is False
    assert record["install"]["rizin_version_line"] == "rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)"
    assert record["install"]["dpkg_rizin"] == "rizin 0.8.2-1 install ok installed"
    locate = record["backup"]["locate"]
    assert locate["binary"] == "rizin"
    assert locate["r2pipe_version"] == "2.1.0"
    assert locate["rizin_on_path"] is True
    assert locate["radare2_on_path"] is False
    assert locate["angr_selected"] is False
    analysis = record["backup"]["analysis"]
    assert analysis["execution_result"] == "passed"
    assert analysis["accepted_pass"] is False
    assert analysis["rizin_via_symlink"] is True
    assert analysis["analysis_commands"] == ["aa", "aflj", "iej"]
    assert analysis["binary_version"] == "rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)"
    assert "?V" in record["backup"]["stderr_tail"]
    assert record["ghidra"]["executed_this_run"] is False
    evidence = json.loads(GHIDRA.read_text(encoding="utf-8"))
    parsed = parse_ghidra_export(evidence["ghidra"]["export_text"])
    assert parsed == record["ghidra"]["functions"]
    again = compare_catalogs(
        parsed,
        record["backup"]["functions"],
        ghidra_entry=record["ghidra"]["program_entry"],
        backup_entry=analysis["program_entry"],
    )
    assert again == record["disagreements"]
    assert again["identical"] is False
    counts = again["counts"]
    assert counts["only_ghidra"] == 12
    assert counts["only_backup"] == 11
    assert counts["entry_disagreements"] == 157
    assert counts["entry_matches"] == 0
    base = again["address_base"]
    assert base["ghidra_minus_backup"] == 1048576
    assert base["single_address_pairs"] == 127
    assert base["after"]["identical"] is False
    assert base["after"]["entry_matches"] == 127
    assert base["after"]["counts"]["entry_disagreements"] == 30
    assert record["ghidra"]["program_entry"] == 1054672
    assert analysis["program_entry"] == record["backup"]["elf_entry"] == 6096
    script = (REPO / "tools" / "record_engine_parity_rizin.py").read_text(encoding="utf-8")
    assert 'OUT = ROOT / "docs" / "evidence" / "engine_parity_rizin.json"' in script
    assert 'CLOSED = "docs/evidence/engine_parity_zlib.json"' in script
    old = (REPO / "tools" / "record_engine_parity.py").read_text(encoding="utf-8")
    assert 'OUT = ROOT / "docs" / "evidence" / "engine_parity_zlib.json"' in old


def test_closed_radare2_parity_bytes_stay_a_miss():
    raw = CLOSED.read_bytes()
    assert hashlib.sha256(_logical(raw)).hexdigest() == CLOSED_SHA
    closed = json.loads(raw)
    assert closed["parity_executed"] is True
    assert closed["identical"] is False
    assert closed["accepted_pass"] is False
    assert closed["backup"]["locate"]["binary"] == "radare2"
    assert closed["backup"]["locate"]["r2pipe_version"] == "2.1.0"
    assert closed["backup"]["locate"]["rizin_on_path"] is False
    assert closed["backup"]["analysis"]["binary_version"] == "radare2 5.5.0 0 @ linux-x86-64 git.5.5.0"
    assert closed["disagreements"]["counts"]["only_ghidra"] == 7
    assert closed["disagreements"]["counts"]["only_backup"] == 6
    assert closed["disagreements"]["counts"]["entry_disagreements"] == 162
    assert closed["disagreements"]["counts"]["entry_matches"] == 0
    lua = json.loads((REPO / "docs" / "evidence" / "lua_parse_goal.json").read_text(encoding="utf-8"))
    assert lua["ratio_candidate_over_baseline"] == 0.9475223614074023
    assert lua["attempt_status"] == "closed_missed"
    assert lua["enhancement_met"] is False
    attempt2 = json.loads((REPO / "docs" / "evidence" / "lua_parse_attempt2.json").read_text(encoding="utf-8"))
    assert attempt2["ratio_candidate_over_baseline"] == 0.9023412865685713
    assert attempt2["attempt_status"] == "closed_missed"
    assert attempt2["enhancement_met"] is False
    for name in (
        "zlib_enhancement.json",
        "zlib_minigzip_attempt2.json",
        "zlib_minigzip_attempt3.json",
        "zlib_minigzip_attempt4.json",
    ):
        row = json.loads((REPO / "docs" / "evidence" / name).read_text(encoding="utf-8"))
        assert row["enhancement_met"] is False
    attempt4 = json.loads((REPO / "docs" / "evidence" / "zlib_minigzip_attempt4.json").read_text(encoding="utf-8"))
    assert attempt4["attempt_status"] == "closed_missed"
    assert attempt4["decompress_ratio_candidate_over_baseline"] == 1.1347656764517347
    wall = json.loads((REPO / "docs" / "evidence" / "zlib_enhancement.json").read_text(encoding="utf-8"))
    assert wall["decompress_ratio_candidate_over_baseline"] == 0.9956544893408726


def test_path_guard_bytes_stay_sealed():
    # .gitattributes keeps this file LF. Hash the LF bytes so a CRLF checkout is not a rewrite.
    assert hashlib.sha256(_logical(GUARD.read_bytes())).hexdigest() == GUARD_SHA


def test_rizin_result_and_checks_quote_this_run():
    result = RESULT.read_bytes()
    assert hashlib.sha256(_logical(result)).hexdigest() == RESULT_SHA
    text = result.decode("utf-8")
    assert "## Implemented" in text
    assert "## Executed" in text
    assert "## Unverified" in text
    assert "## Unfinished" in text
    assert "`identical` | false" in text
    assert "`accepted_pass` | false" in text
    assert "`savings_percent` | null" in text
    assert "0.9475223614074023" in text
    assert "0.9023412865685713" in text
    checks = CHECKS.read_text(encoding="utf-8")
    assert "rizin on PATH: false." in checks
    assert "Selected binary: `radare2`." in checks
    assert "only_ghidra=7" in checks
    assert "## Rizin backup engine" in checks
    assert "Selected binary: `rizin`." in checks
    assert "rizin on PATH: true." in checks
    assert "only_ghidra=12" in checks
    assert "only_backup=11" in checks
    assert "entry_disagreements=157" in checks
    assert "entry_matches=0" in checks
    assert "`savings_percent` is null." in checks
    assert "The radare2 record above was not rewritten." in checks
