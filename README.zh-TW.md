# RAEE Reverse Lite（繁體中文介紹）

本檔譯自英文 [README.md](README.md)。英文頁是來源。本檔不增加測量結果，也不把未完成的紀錄寫成完成。`README.md` 裡標題為「簡述」的短段仍然保留。

RAEE Reverse Lite 是一個本地證據帳本，用來記錄小型逆向工程流程裡的需求、產物、觀察、主張、撤回和任務狀態。版本 0.1.0 記錄這些內容。它不重新實作 zlib。取出本工具並不能證明某個目標已被改進或已驗證。命令跑完不是已驗證的主張。

方法參考是唯讀的 [jinxinche/RAEE](https://github.com/jinxinche/RAEE)。本儲存庫不修改那個儲存庫。

本樹包含：

- Python 命令列（`rrl` / `python3 -m raee_reverse`）和基於只追加帳本的 MCP stdio 服務。`accepted_pass` 是衍生門檻，不是置信度。`ok: true` 只表示命令結束。
- 三個真實目標上的凍結測量（zlib 1.4、Lua 5.4.9、aklomp/base64 0.5.3）以及一個合成開發樣本。有的一次性樣本達標。若干速度和解析目標未達標，未達標的紀錄保持未達標。
- 驗收檢查會把紀錄標成 blind 或 not-blind，包括一份封存的 enwik8 集合和後來一份封存的更廣集合。
- 五策略模型路由框架。2026-11-17 的紀錄未執行。2026-11-28 對 MiniMax（中國節點）的實跑已執行。兩份紀錄的 `savings_percent` 都是 null。引用實跑中的任何數字前，先讀 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`。三個標註過的後續變體後來在另一台機器上執行，記錄在 `docs/a18/live/run_2026-12-04/`。`savings_percent` 為 null。`stable_improvement` 保持 false。引用其中任何數字前，先讀 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`。更晚的一次本地付費 MiniMax 運行按原位元組保存在 `docs/a18/live/run_2026-12-11/harness_rerun.json`。它是部分紀錄：`executed` 為 true，`completed` 為 false，`guard_tripped` 為 `wall-clock deadline reached`，`wall_seconds` 為 27473.58597946167。`savings_percent` 為 null。`stable_improvement` 為 false。逾時原因並未被證明。把 request id 解成時間戳只是推斷。請讀 `docs/a18/live/run_2026-12-11/PARTIAL.md`。`--record-run-diagnostics` 已實作且預設關閉。它記錄 wall、monotonic 和 boottime 的經過時間，並可以把守衛中止原因抄到 reason 為空的列上。它不重新計分。這次改動沒有發出新的付費請求。
- 與 REA 6.9.0 的一次性靜態比較，見 `docs/a18/REA_COMPARISON.md`。那不是套件分數。

狀態：0.1.0，開發狀態 Alpha。這一版是 Phase 1 基礎，不是完整流水線。支援的 Python 是 3.11 起，到 3.16 但不包括 3.16。核心 CI 矩陣是 Linux、Windows 和 macOS 上的 3.11 與 3.15。沒有執行期依賴。交付說明，包括已實作 / 已執行 / 未驗證 / 未完成的區分，在 `docs/DELIVERY.md`。

## 安裝

這些命令曾在本虛擬機器的 CPython 3.12.3 上運行：

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` 印出了 `raee-reverse-lite 0.1.0`。

Python 範圍：3.11 起，到 3.16 但不包括 3.16。核心 CI 矩陣是 Linux、Windows 和 macOS 上的 3.11 與 3.15。託管結果按提交記錄：`docs/ci/12735f05.md` 是失敗，`docs/ci/0a74bed.md`、`docs/ci/c661219.md`、`docs/ci/746addd.md` 和 `docs/ci/dce3995.md` 是那些 SHA 的成功紀錄。

沒有執行期依賴。`pytest` 是測試附加項（`pip install ".[dev]"`）。

## 核對

託管的核心流程會安裝套件並運行：

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

`tests/COLLECTED_IDS.txt` 裡提交的收集下限是 200 項測試。本檔和 `docs/DELIVERY.md` 裡更早的說明記錄了那些較舊樹上更小的下限，包括 164 和更早的一次 57 項測試。那些計數仍是那些樹的紀錄。

## 最小命令列

`ok: true` 表示命令結束。它不是驗證通過。`rrl gate` 只在該主張的 `accepted_pass` 為 true 時以 0 結束，否則以 2 結束。

下面的流程曾用 `--root /tmp/rrl-readme` 運行。門檻以 2 結束，因為新主張沒有支持：

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` 還會跑一條關聯觀察、一次通過的門檻和一次撤回。

## 結果一覽

這些數字已經在本儲存庫裡。除非所連結紀錄另有說明，它們是單機、單樣本或單次運行的結果。沒有聲稱節省百分比。`savings_percent` 保持 null。

| 範圍 | 本樹中的結果 | 紀錄 |
| --- | --- | --- |
| zlib LTO / 已關閉的 minigzip 牆上時間目標 | 未達標。保持未達標。 | `docs/evidence/zlib_enhancement.json` |
| zlib crc32 PCLMULQDQ 目標 | 一次性樣本達標。`stable_improvement` 為 false。 | `docs/evidence/zlib_crc32_goal.json`，`docs/phase4/GOAL_CRC32.md` |
| minigzip 第 2、3 次嘗試（沙箱牆上時間） | 未達標。`stable_improvement` 為 false。這些未達標保持未達標。 | `docs/phase4/ATTEMPT2_RESULT.md`，`docs/phase4/ATTEMPT3_RESULT.md` |
| minigzip 第 4 次嘗試（行程內 inflate/deflate） | 未達標（解壓中位比 1.1347656764517347）。更換指標並沒有把更早的牆上時間未達標變成通過。`stable_improvement` 為 false。 | `docs/phase4/ATTEMPT4_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3` 解析 | 未達標（中位比 0.9475223614074023，對照 0.90）。`stable_improvement` 為 false。 | `docs/phase4/LUA_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3 -flto` 解析，2026-12-04 | 在新主機上未達標（中位比 0.9023412865685713，對照 0.90）。已關閉的 `-O3` 未達標保持未達標。`stable_improvement` 為 false。 | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| aklomp/base64 0.5.3 README 的 x86 編解碼 | 一次性樣本達到 0.90 門檻（中位比 0.652379288319424）。`bin/base64` 從 35568 位元組增至 84720 位元組。`stable_improvement` 為 false。 | `docs/phase4/BASE64_RESULT.md` |
| 留出的 zlib 輸入 | 紀錄為通過。不是 blind。 | `targets/zlib/NON_BLIND.md`，`docs/evidence/held_out_check.json` |
| Canterbury 已發表語料檢查 | 紀錄為通過。不是 blind。不保存期望的 gzip 位元組。 | `targets/zlib/published_acceptance/` |
| enwik8 驗收 | 在運行凍結二進位之前封存。`blind` 為 true。 | `docs/evidence/BLIND_ACCEPTANCE.md` |
| 更廣的 blind 集合（SQLite 3.54.1 Linux x64 工具和 NIST STS 2.1.2 資料） | 在運行那些候選之前封存。enwik8 紀錄未改。Canterbury 保持 `blind` false。 | `targets/zlib/blind_broad/` |
| 五策略路由，2026-11-17 | 未執行。`executed` 為 false。`savings_percent` 為 null。 | `docs/a18/routing_comparison_2026-11-17.json` |
| 五策略路由，2026-11-28，MiniMax 中國節點 | 已執行：20 個 zlib 任務，每個策略一次，模型為 M3.1-Flash 和 M3，沒有 T2。`executed` 為 true。`savings_percent` 為 null。引用任何數字前先讀所連結說明。 | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`，`docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| 五策略路由變體，記錄於 2026-12-04 | 在另一台主機、取出 `3018173` 上執行。合計標價 4.71662032 CNY。`savings_percent` 為 null。`stable_improvement` 為 false。引用任何數字前先讀所連結說明。 | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`，`docs/a18/live/run_2026-12-04/` |
| 五策略路由，自 2026-12-11 保存的本地付費 MiniMax 運行 | 部分紀錄。`executed` 為 true。`completed` 為 false。`guard_tripped` 為 `wall-clock deadline reached`。`wall_seconds` 為 27473.58597946167。`savings_percent` 為 null。`stable_improvement` 為 false。逾時原因並未被證明。 | `docs/a18/live/run_2026-12-11/harness_rerun.json`，`docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | 已實作。預設關閉。記錄 wall、monotonic 和 boottime 的經過時間，並把守衛中止原因抄到 reason 為空的列上。不重新計分。沒有發出新的付費請求。 | `src/raee_reverse/live_routing.py`，`tools/run_live_routing.py` |
| REA 6.9.0 | 一次性靜態比較，不是套件分數。2026-11-17 的執行期跑了四個配對，不是排名。 | `docs/a18/REA_COMPARISON.md`，`docs/a18/REA_RUNTIME_2026-11-17.md` |
| 標準壓力層 | 更早的一次載入仍是失敗。後來一次運行通過了它自己聲明的下限。 | `docs/a19/standard_tier.json`，`docs/a19/standard_tier_v3.json` |
| 擴充壓力層 | 通過了 `docs/a19/EXTENDED_TIER_BUDGET.md` 聲明的下限。更早的標準層失敗保持失敗。 | `docs/a19/extended_tier.json` |
| Rizin 函式清單對照，2026-12-04 | 在本主機上執行。不相同。`accepted_pass` 為 false。`savings_percent` 為 null。已關閉的 radare2 未達標保持未達標。 | `docs/evidence/engine_parity_rizin.json` |

未驗證的事項還包括 `docs/DELIVERY.md` 和實跑路由說明裡列出的其他項：更大輸出上限變體裡逾時的請求是否被計費，以及如果金鑰是方案或配額金鑰，標價 CNY 是否等於實際帳單。三次變體運行記錄在 `docs/a18/live/run_2026-12-04/`。`savings_percent` 為 null。沒有聲稱節省數字。沒有 T2 模型，所以按任務類型的策略不能服務 `explain` 任務。更早的一片環境的 `PATH` 上沒有 `rizin`。2026-12-04 本主機從官方 OBS 儲存庫安裝了 rizin 0.8.2，並跑了既有的備用引擎比較：`parity_executed` 為 true，`identical` 為 false，`accepted_pass` 為 false，`savings_percent` 為 null。`docs/evidence/engine_parity_rizin.json`。

## 證據放在哪裡

- 交付和四類狀態：`docs/DELIVERY.md`。
- 證據模型如何工作：`docs/RAEE_IN_THIS_SYSTEM.md`。
- 目標釘選和階段說明：`docs/phase0/`、`docs/phase2/`、`docs/phase4/`。
- 凍結測量紀錄：`docs/evidence/`。
- REA 和路由紀錄：`docs/a18/`，實跑 MiniMax 在 `docs/a18/live/`。
- 壓力層紀錄：`docs/a19/`。
- 已記錄 SHA 的託管 CI 說明：`docs/ci/`。
- 任務圖：`docs/tasks/graph.json`。那些狀態由一個代理寫下。排程器的 `SUCCEEDED` 不是 `accepted_pass`。
- 可選的隔離、引擎和編譯器檢查：`docs/optional/CHECKS.md`。
- 佈局：`src/raee_reverse/`（函式庫和命令列），`tools/`（測量和檢查指令碼），`tests/`（核心套件），`targets/`（釘選的樹和驗收集），`config/`（模型設定和價格），`generated/` 與 `repro/`（基線）。

## 已經執行過的內容

- Phase 0 說明：`docs/phase0/`。
- 帳本改動之後，本虛擬機器上的 `python3 -m pip install .` 和 `python3 -m pytest -q`：57 passed in 6.49s。
- 合成 ELF 加上無介面 Ghidra 12.2：`docs/phase2/DEV_SAMPLE.md`。
- zlib 1.4 的沙箱建置和封存表面：`docs/phase2/ZLIB.md`。驗收不是 blind。
- 相容基線：`generated/zlib-baseline/`。它與封存表面一致。複本：`repro/zlib-baseline/`。
- LTO 候選未達到凍結的速度目標：`docs/evidence/zlib_enhancement.json`。該目標保持未達標。
- 另一項 crc32 目標在 `docs/phase4/GOAL_CRC32.md`。測量是 `docs/evidence/zlib_crc32_goal.json`。
- minigzip 第 2 次嘗試未達到同一牆上時間門檻：`docs/phase4/ATTEMPT2_RESULT.md`。`stable_improvement` 為 false。
- minigzip 第 3 次嘗試再次未達到該門檻：`docs/phase4/ATTEMPT3_RESULT.md`。解壓中位比 0.9977490944434495。`stable_improvement` 為 false。
- 後來兩個真實目標在建置前釘選：Lua 5.4.9 `luac -p` 和 aklomp/base64 0.5.3。它們不是合成開發樣本。說明：`docs/phase2/LUA.md` 和 `docs/phase2/BASE64.md`。
- Lua `-O3` 解析目標未達標：中位比 0.9475223614074023，對照 0.90。`docs/phase4/LUA_RESULT.md`。`stable_improvement` 為 false。
- Lua 解析第 2 次嘗試在建置前凍結於 `ac928b6c79deac755c7cf39422c88ec164752af9`，在本主機上未達標：中位比 0.9023412865685713，對照 0.90。結果正確。`stable_improvement` 為 false。`docs/phase4/LUA_ATTEMPT2_RESULT.md`。已關閉的 `-O3` 未達標保持未達標。
- base64 的 x86 編解碼目標在一次性樣本上達到 0.90 門檻：中位比 0.652379288319424。`bin/base64` 從 35568 位元組增至 84720 位元組。`docs/phase4/BASE64_RESULT.md`。`stable_improvement` 為 false。
- minigzip 第 4 次嘗試計的是行程內 inflate 和 deflate，不是沙箱牆上時間：`docs/phase4/ATTEMPT4_RESULT.md`。解壓中位比 1.1347656764517347。更早的牆上時間未達標保持未達標。`stable_improvement` 為 false。
- REA 6.9.0 靜態比較：`docs/a18/REA_COMPARISON.md`。2026-11-15 的執行期嘗試沒有成為比較。2026-11-17 的運行給四個配對打了分，不是排名：`docs/a18/REA_RUNTIME_2026-11-17.md`。
- 五項路由策略當時沒有執行。`docs/a18/routing_comparison_2026-11-17.json` 的 `executed` 為 false，`savings_percent` 為 null。
- 2026-11-28 更新：對 MiniMax（中國節點，模型 M3.1-Flash 和 M3，沒有 T2）跑了一次實況五策略比較，20 個 zlib 任務，每個策略一次。`docs/a18/live/routing_live_minimax_cn_2026-11-28.json` 的 `executed` 為 true，`savings_percent` 為 null。引用任何數字前先讀 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`。上面的 2026-11-17 紀錄未改。
- 2026-12-04 更新：三個標註過的 MiniMax 後續變體在任何請求之前凍結。`docs/a18/live/SPEC_VARIANTS_2026-12-04.md`。它們後來在另一台主機、取出 `3018173ddc9b03795d40bb255b12d438d53538f5` 上執行，記錄在 `docs/a18/live/run_2026-12-04/`。合計標價 4.71662032 CNY。`savings_percent` 為 null。`stable_improvement` 為 false。引用任何數字前先讀 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`。
- 2026-12-11 更新：一次本地付費 MiniMax 運行按原位元組保存在 `docs/a18/live/run_2026-12-11/harness_rerun.json`（SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`）。部分紀錄：`executed` 為 true，`completed` 為 false，`guard_tripped` 為 `wall-clock deadline reached`，`wall_seconds` 為 27473.58597946167，期限 90 分鐘，標價欄位 2.20747270 CNY，`unknown_cost_calls` 為 3。`savings_percent` 為 null。`stable_improvement` 為 false。逾時原因並未被證明。把 request id 解成時間戳只是推斷。`docs/a18/live/run_2026-12-11/PARTIAL.md`。本儲存庫沒有再次傳送那次請求。`--record-run-diagnostics` 已實作、預設關閉，而且沒有用在那份保存的紀錄上。它不重新計分。
- 標準壓力層：停住的載入在 `docs/a19/standard_tier.json` 裡仍是失敗。後來一次運行通過了聲明的下限：`docs/a19/standard_tier_v3.json`。
- 留出的 zlib 輸入在 `targets/zlib/held_out/`。它們不是 blind。`targets/zlib/NON_BLIND.md` 未改。
- `targets/zlib/published_acceptance/` 下的 Canterbury 語料是另一次檢查。它不是 blind。不保存期望的 gzip 位元組。
- `targets/zlib/blind_acceptance/` 下的 enwik8 檢查在運行凍結二進位之前封存。`blind` 為 true。結果：`docs/evidence/BLIND_ACCEPTANCE.md`。MIT 授權不覆蓋 `enwik8.zip`。
- 第二份 blind 集合在 `targets/zlib/blind_broad/`：SQLite 3.54.1 Linux x64 工具和 NIST STS 2.1.2 資料檔。它在那些候選運行之前封存。enwik8 紀錄未改。Canterbury 集合保持 `blind` false。MIT 授權不覆蓋那些 zip。
- 擴充壓力層通過了 `docs/a19/EXTENDED_TIER_BUDGET.md` 聲明的下限。更早的標準層失敗保持失敗。結果：`docs/a19/extended_tier.json`。
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` 在 T0 選擇了 `deterministic_tool`。該結果裡的 `accepted_pass` 為 false。紀錄 id `d5ead1c546af4d1398f43f7daf259908`。
- 目標運行的網路隔離按這個順序探測：`unshare -rn`，已安裝時的 `bwrap --unshare-net`，然後一個 seccomp 過濾器，它對 `socket()` 傳回 EPERM，除非網域是 `AF_UNIX`。在這台主機上 `unshare -n` 仍然以 `Operation not permitted` 結束。`unshare -rn` 已確認：迴路連線在其外成功，在其內以 errno 101 失敗。那次運行的 `network_isolated` 為 true，`network_namespace` 為 true。確認之後沒有再試 `bwrap` 和 seccomp。紀錄：`docs/evidence/network_isolation.json`。
- 備用引擎：`r2pipe` 2.1.0 驅動 `radare2` 5.5.0。`PATH` 上沒有 `rizin`。`apt-cache show rizin` 報告沒有該套件。沒有安裝 `angr`，也沒有選用它。重建的 `minigzip` sha256 與釘選的 Ghidra 二進位一致。正規化函式清單不相同：7 個名字只在 Ghidra 匯出裡，6 個只在 radare2 裡，162 條原始入口不一致，0 條原始入口一致。132 條單一位址不一致是 `0x100000`（1048576），這是 Ghidra 位址和 ELF vaddr 之間的差。radare2 的程式入口與 ELF 標頭一致。減去該常數後，132 個位址一致，仍有 30 條入口不一致。`accepted_pass` 為 false。`docs/evidence/engine_parity_zlib.json`。
- Rizin，2026-12-04：Ubuntu 24.04.5 沒有 `rizin` 套件。來自官方 OBS 儲存庫 `home:RizinOrg`、面向 `xUbuntu_24.04` 的 `rizin` 0.8.2-1 已安裝並運行（`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`）。沒有安裝 radare2，所以既有定位器透過 r2pipe 2.1.0 選了 rizin。重建的 `minigzip` sha256 與釘選的 Ghidra 二進位一致。正規化函式清單不相同：12 個名字只在 Ghidra 匯出裡，11 個只在 rizin 裡，157 條原始入口不一致，0 條原始入口一致。127 條單一位址不一致是 `0x100000`（1048576）。rizin 的程式入口與 ELF 標頭一致。減去該常數後，127 個位址一致，仍有 30 條入口不一致。`identical` 保持 false。`accepted_pass` 為 false。`savings_percent` 為 null。radare2 紀錄沒有被改標。`docs/evidence/engine_parity_rizin.json`。
- gcc 13.3.0 和 clang 18.1.3 用請求的 CFLAGS `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN` 建置了 zlib 1.4 `minigzip`。空輸入、`abc`、`hello` 和 4096 位元組輸入的 gzip 標準輸出相同。`identical` 為 true。`accepted_pass` 為 false。`docs/evidence/compiler_gzip_bytes.json`。
- 這三份紀錄彙總在 `docs/optional/CHECKS.md`。

任務狀態：`docs/tasks/graph.json`。那些狀態由一個代理寫下。排程器的 `SUCCEEDED` 不是 `accepted_pass`。
