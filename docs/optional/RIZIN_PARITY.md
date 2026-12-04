# Rizin engine parity

This file records one run of the existing backup-engine protocol against rizin. It does not replace `docs/evidence/engine_parity_zlib.json`. That radare2 5.5.0 / r2pipe 2.1.0 record stays `parity_executed` true, `identical` false, and `accepted_pass` false.

The comparison was not retuned after the counts. `savings_percent` is null. It was not computed.

## Implemented

The backup engine in `src/raee_reverse/backup_engine.py` already selects rizin when radare2 is absent and rizin is on `PATH`. r2pipe 2.1.0 opens a binary named `radare2`, so that path symlinks rizin to that name and sends `aa`, `aflj`, and `iej`. `tools/record_engine_parity_rizin.py` runs that path and writes `docs/evidence/engine_parity_rizin.json`. It does not write the closed radare2 file.

`accepted_pass` stays false. A function list is not a behavior proof. `identical` is the existing catalog comparison: normalized names and entry addresses, plus program entries when both were observed. No extra name prefix was stripped after this run.

## Executed

Host: `Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec  3 16:05:40 UTC 2026 x86_64`, Ubuntu 24.04.5, CPython 3.12.3.

Ubuntu 24.04.5 does not ship rizin. Before the install, `apt-cache show rizin` exited 100: `E: No packages found`. After `apt-get update`, the Ubuntu package lists still contain no `Package: rizin`. `https://rizin.re/install/` says to use the OBS instructions when the distribution does not ship rizin, and to select "Add repository and install manually". The OBS HTML page `https://software.opensuse.org/download/package?package=rizin&project=home%3ARizinOrg` returned HTTP 403 from this host. The repository that page names answered HTTP 200:

`http://download.opensuse.org/repositories/home:/RizinOrg/xUbuntu_24.04/`

Commands:

```
curl -fsSL https://download.opensuse.org/repositories/home:/RizinOrg/xUbuntu_24.04/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/home-RizinOrg.gpg
echo 'deb [signed-by=/etc/apt/keyrings/home-RizinOrg.gpg] http://download.opensuse.org/repositories/home:/RizinOrg/xUbuntu_24.04/ /' | sudo tee /etc/apt/sources.list.d/home-RizinOrg.list
sudo apt-get update
sudo apt-get install -y rizin
python3 -m pip install r2pipe==2.1.0
```

`dpkg` reports `rizin 0.8.2-1 install ok installed` and `librizin-common 0.8.2-1 install ok installed`. `rizin -v` printed `rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`. `/usr/bin/rizin` ran. `rizin -qq` exited 0. radare2 was not installed and was not hidden. The existing locator selected rizin. `rizin_via_symlink` is true. angr was not installed and was not selected.

Command: `python3 tools/record_engine_parity_rizin.py`

Ghidra was not executed. Its function list is the committed export in `docs/evidence/zlib_phase2.json`. The rebuilt `minigzip` sha256 is `e5990e7d1b34bcbb8d7f9aff732887ba90d63c0e5d3e92f58a0156f5e7cec636`, the same as the pinned Ghidra binary. `same_binary` is true.

r2pipe sent `?V` on open. rizin wrote `ERROR: core: Error while parsing command: ?V` to stderr. `execution_result` is `passed`. The function list was still returned. Analysis commands: `aa`, `aflj`, `iej`.

| Field | This run |
| --- | --- |
| `parity_executed` | true |
| `identical` | false |
| `accepted_pass` | false |
| `savings_percent` | null |
| only_ghidra | 12 |
| only_backup | 11 |
| entry_disagreements | 157 |
| entry_matches | 0 |
| ghidra program entry | 1054672 |
| rizin program entry | 6096 |
| ELF entry | 6096 |
| backup entry matches ELF | true |
| single-address delta `ghidra_minus_backup` | 1048576 |
| single-address pairs | 127 |
| after that constant, `identical` | false |
| after that constant, entry_matches | 127 |
| after that constant, entry_disagreements | 30 |

Names only in the Ghidra export: `_ITM_deregisterTMCloneTable`, `_ITM_registerTMCloneTable`, `__cxa_finalize`, `__gmon_start__`, `__libc_start_main`, `_start`, `deflateInit2_`, `deflateInit_`, `frame_dummy`, `gzgetc_`, `inflateInit2_`, `inflateInit_`.

Names only in the rizin list: `deflateInit`, `deflateInit2`, `entry.init0`, `entry0`, `fcn.00001210`, `file_compress.cold`, `gz_compress.cold`, `gzgetc_0x3710`, `inflateInit`, `inflateInit2`, `main.cold`.

The raw program entries disagree. After subtracting 1048576, those two program entries agree, and `identical` is still false. The 30 remaining entry disagreements are still disagreements. This is not a pass.

## Unverified

Whether another host, another rizin build, or another r2pipe release would return the same function list. This is one run of rizin 0.8.2 with r2pipe 2.1.0 on this host. Ghidra was not re-run. No savings figure was computed.

## Unfinished

`accepted_pass` is false. The engines do not agree, and the existing protocol does not treat a function list as a behavior proof. The comparison was not edited to force a pass. The closed radare2 record was not relabeled. The closed Lua 5.4.9 `-O3` miss (median ratio 0.9475223614074023), the closed Lua LTO attempt (median ratio 0.9023412865685713), and the closed minigzip misses were not reopened. `src/raee_reverse/path_guard.py` was not edited.
