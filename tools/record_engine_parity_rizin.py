"""Compare rizin function lists with the committed Ghidra export of minigzip.

This is the existing backup-engine protocol in tools/record_engine_parity.py.
locate_backend selects rizin only when radare2 is absent and rizin is on PATH.
r2pipe 2.1 opens a binary named radare2, so the engine symlinks rizin to that
name. This script writes docs/evidence/engine_parity_rizin.json. It does not
write docs/evidence/engine_parity_zlib.json.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from raee_reverse.backup_engine import analyze_backup, locate_backend  # noqa: E402
from raee_reverse.compiler_gzip import REQUESTED_CFLAGS, build_minigzip  # noqa: E402
from raee_reverse.engine_parity import compare_catalogs, parse_ghidra_export, program_entry_from_name  # noqa: E402

TARBALL = ROOT / "targets" / "zlib" / "dist" / "zlib-1.4.tar.gz"
PIN = ROOT / "targets" / "zlib" / "PIN.json"
GHIDRA = ROOT / "docs" / "evidence" / "zlib_phase2.json"
OUT = ROOT / "docs" / "evidence" / "engine_parity_rizin.json"
CLOSED = "docs/evidence/engine_parity_zlib.json"

INSTALL_ATTEMPT = {
    "ubuntu_noble_ships_rizin": False,
    "apt_cache_show_before_this_install": "apt-cache show rizin exited 100: E: No packages found",
    "official_page": "https://rizin.re/install/",
    "official_page_instruction": "If the distribution does not ship rizin, use the OBS instructions linked from that page and select Add repository and install manually.",
    "obs_instructions_page": "https://software.opensuse.org/download/package?package=rizin&project=home%3ARizinOrg",
    "obs_instructions_page_http_status_from_this_host": 403,
    "repository": "http://download.opensuse.org/repositories/home:/RizinOrg/xUbuntu_24.04/",
    "repository_named_by_the_official_page": "home:RizinOrg",
    "distribution_suite": "xUbuntu_24.04",
    "commands": [
        "curl -fsSL https://download.opensuse.org/repositories/home:/RizinOrg/xUbuntu_24.04/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/home-RizinOrg.gpg",
        "echo 'deb [signed-by=/etc/apt/keyrings/home-RizinOrg.gpg] http://download.opensuse.org/repositories/home:/RizinOrg/xUbuntu_24.04/ /' | sudo tee /etc/apt/sources.list.d/home-RizinOrg.list",
        "sudo apt-get update",
        "sudo apt-get install -y rizin",
    ],
    "r2pipe_command": "python3 -m pip install r2pipe==2.1.0",
    "radare2_installed_for_this_run": False,
    "selection": "locate_backend selects rizin when radare2 is absent and rizin is on PATH. radare2 was not installed, so it was not hidden.",
}


def elf_entry(path: Path) -> int | None:
    data = path.read_bytes()
    if len(data) < 32 or data[:4] != b"\x7fELF":
        return None
    endian = "<" if data[5] == 1 else ">"
    if data[4] == 2:
        return struct.unpack_from(endian + "Q", data, 24)[0]
    if data[4] == 1:
        return struct.unpack_from(endian + "I", data, 24)[0]
    return None


def _apt(package: str) -> str:
    if shutil.which("apt-cache") is None:
        return "apt-cache is not installed"
    try:
        policy = subprocess.run(
            ["apt-cache", "policy", package],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        shown = subprocess.run(
            ["apt-cache", "show", package],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable: {exc}"
    text = (policy.stdout or "").strip()
    if not text:
        err = (shown.stderr or shown.stdout or policy.stderr or "").strip()
        text = f"apt-cache policy {package} exited {policy.returncode} with empty output; apt-cache show exited {shown.returncode}: {err or 'no text'}"
    return text[:2000]


def _dpkg(package: str) -> str:
    if shutil.which("dpkg-query") is None:
        return "dpkg-query is not installed"
    try:
        completed = subprocess.run(
            ["dpkg-query", "-W", "-f", "${Package} ${Version} ${Status}\n", package],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable: {exc}"
    text = (completed.stdout or completed.stderr or "").strip()
    return text or f"dpkg-query {package} exited {completed.returncode}"


def _ubuntu_archive_has_rizin() -> bool | None:
    root = Path("/var/lib/apt/lists")
    if not root.is_dir():
        return None
    saw_ubuntu = False
    for path in sorted(root.iterdir()):
        name = path.name.lower()
        if "rizinorg" in name or "opensuse" in name:
            continue
        if "ubuntu" not in name or "packages" not in name or not path.is_file():
            continue
        saw_ubuntu = True
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line == "Package: rizin":
                return True
    if not saw_ubuntu:
        return None
    return False


def _capture_stderr(function):
    saved = os.dup(2)
    handle = tempfile.TemporaryFile()
    os.dup2(handle.fileno(), 2)
    try:
        value = function()
    finally:
        os.dup2(saved, 2)
        os.close(saved)
        handle.seek(0)
        raw = handle.read()
        handle.close()
    text = raw.decode("utf-8", errors="replace").strip()
    return value, text[:2000]


def _write(record: dict) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(OUT)


def main() -> int:
    pin = json.loads(PIN.read_text(encoding="utf-8"))
    evidence = json.loads(GHIDRA.read_text(encoding="utf-8"))
    export = evidence["ghidra"]["export_text"]
    ghidra_functions = parse_ghidra_export(export)
    ghidra_entry = program_entry_from_name(ghidra_functions, "_start")
    located = locate_backend()
    rizin_path = shutil.which("rizin")
    record = {
        "kind": "zlib-1.4-engine-parity-rizin",
        "accepted_pass": False,
        "savings_percent": None,
        "replaces_closed_radare2_record": False,
        "closed_radare2_record": CLOSED,
        "host": {"system": platform.platform(), "machine": platform.machine(), "python": platform.python_version()},
        "install": {
            **INSTALL_ATTEMPT,
            "ubuntu_archive_lists_contain_package_rizin": _ubuntu_archive_has_rizin(),
            "rizin_on_path": bool(rizin_path),
            "rizin_path": rizin_path,
            "rizin_version_line": _binary_version(rizin_path) if rizin_path else None,
            "rizin_runnable": bool(rizin_path) and _runs(rizin_path),
            "dpkg_rizin": _dpkg("rizin"),
            "dpkg_librizin_common": _dpkg("librizin-common"),
        },
        "ghidra": {
            "executed_this_run": False,
            "source": "docs/evidence/zlib_phase2.json",
            "export_sha256": hashlib.sha256(export.encode("utf-8")).hexdigest(),
            "binary_sha256": pin["minigzip_sha256"],
            "functions": ghidra_functions,
            "program_entry": ghidra_entry,
            "program_entry_name": "_start",
        },
        "backup": {
            "installed": located["installed"],
            "locate": located,
            "rizin_apt_policy": _apt("rizin"),
            "radare2_apt_policy": _apt("radare2"),
            "angr_installed": importlib.util.find_spec("angr") is not None,
            "angr_selected": False,
            "angr_note": "angr was not selected; r2pipe is the lighter interface and angr was not imported",
        },
        "same_binary": False,
        "parity_executed": False,
        "identical": None,
        "disagreements": None,
        "limitations": [
            "Ghidra was not executed in this run; its function list is the committed export",
            "accepted_pass stays false; a disagreement list is not a behavior proof",
            "this file does not replace docs/evidence/engine_parity_zlib.json",
        ],
    }
    if located.get("binary") != "rizin" or not located["installed"]:
        record["limitations"].append(
            "the existing locator did not select rizin, so this run did not compare function lists: " + json.dumps(located)
        )
        _write(record)
        return 1
    if not record["install"]["rizin_runnable"]:
        record["limitations"].append("rizin was on PATH but `rizin -v` and `rizin -qq` did not both exit 0")
        _write(record)
        return 1
    if shutil.which("gcc") is None or shutil.which("make") is None:
        record["limitations"].append("gcc or make was not on PATH, so minigzip was not rebuilt for this comparison")
        _write(record)
        return 1
    digest = hashlib.sha256(TARBALL.read_bytes()).hexdigest()
    if digest != pin["tarball_sha256"]:
        raise SystemExit("tarball sha256 does not match PIN.json")
    with tempfile.TemporaryDirectory(prefix="rrl-engine-parity-rizin-") as temporary:
        built = build_minigzip(Path(temporary), "gcc", TARBALL, cflags=REQUESTED_CFLAGS)
        record["build"] = {key: value for key, value in built.items() if key not in {"configure_stderr_tail", "make_stderr_tail"}}
        record["build"]["configure_exit"] = built["configure_exit"]
        record["build"]["make_exit"] = built["make_exit"]
        if built["make_exit"] != 0 or not built["binary"]:
            record["build"]["make_stderr_tail"] = built["make_stderr_tail"]
            record["limitations"].append("minigzip did not build, so rizin was not run on it")
            _write(record)
            return 1
        binary = Path(built["binary"])

        def _run():
            return analyze_backup(binary, budget={"timeout": 180})

        analysis, stderr = _capture_stderr(_run)
        record["backup"]["stderr_tail"] = stderr
        record["backup"]["analysis"] = {key: value for key, value in analysis.items() if key != "functions"}
        record["backup"]["functions"] = analysis.get("functions") or []
        record["backup"]["binary_sha256"] = built["binary_sha256"]
        record["backup"]["elf_entry"] = elf_entry(binary)
        record["same_binary"] = built["binary_sha256"] == pin["minigzip_sha256"]
        if stderr:
            record["limitations"].append("rizin wrote stderr during the existing r2pipe session; the tail is backup.stderr_tail")
        if analysis.get("execution_result") != "passed":
            record["limitations"].append("the backup engine did not return a function list")
            _write(record)
            return 1
        disagreements = compare_catalogs(
            ghidra_functions,
            record["backup"]["functions"],
            ghidra_entry=ghidra_entry,
            backup_entry=analysis.get("program_entry"),
        )
        record["disagreements"] = disagreements
        record["identical"] = disagreements["identical"]
        record["parity_executed"] = True
        record["accepted_pass"] = False
        if not record["same_binary"]:
            record["limitations"].append(
                "the rebuilt minigzip sha256 differs from the pinned Ghidra binary, so entry points are still listed and are not the same image"
            )
        backup_entry = analysis.get("program_entry")
        elf = record["backup"]["elf_entry"]
        record["backup_entry_matches_elf"] = backup_entry == elf if backup_entry is not None and elf is not None else None
    _write(record)
    print(
        "parity_executed",
        record["parity_executed"],
        "identical",
        record["identical"],
        "accepted_pass",
        record["accepted_pass"],
        "same_binary",
        record["same_binary"],
        "counts",
        record["disagreements"]["counts"],
    )
    return 0


def _binary_version(path: str) -> str:
    try:
        completed = subprocess.run([path, "-v"], capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable: {exc}"
    text = (completed.stdout or completed.stderr or "").strip()
    return text.splitlines()[0] if text else f"exit {completed.returncode}"


def _runs(path: str) -> bool:
    try:
        version = subprocess.run([path, "-v"], capture_output=True, text=True, timeout=10, check=False)
        quiet = subprocess.run([path, "-qq"], capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return version.returncode == 0 and quiet.returncode == 0 and bool((version.stdout or version.stderr or "").strip())


if __name__ == "__main__":
    raise SystemExit(main())
