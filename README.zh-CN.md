# RAEE Reverse Lite（简体中文介绍）

本文件译自英文 [README.md](README.md)。英文页是来源。本文件不增加测量结果，也不把未完成的记录写成完成。`README.md` 里标题为「简述」的短段仍然保留。

RAEE Reverse Lite 是一个本地证据账本，用来记录小型逆向工程流程里的需求、产物、观察、主张、撤回和任务状态。版本 0.1.0 记录这些内容。它不重新实现 zlib。检出本工具并不能证明某个目标已被改进或已验证。命令跑完不是已验证的主张。

方法参考是只读的 [jinxinche/RAEE](https://github.com/jinxinche/RAEE)。本仓库不修改那个仓库。

本树包含：

- Python 命令行（`rrl` / `python3 -m raee_reverse`）和基于只追加账本的 MCP stdio 服务。`accepted_pass` 是派生门禁，不是置信度。`ok: true` 只表示命令结束。
- 三个真实目标上的冻结测量（zlib 1.4、Lua 5.4.9、aklomp/base64 0.5.3）以及一个合成开发样本。有的一次性样本达标。若干速度和解析目标未达标，未达标的记录保持未达标。
- 验收检查会把记录标成 blind 或 not-blind，包括一份封存的 enwik8 集合和后来一份封存的更广集合。
- 五策略模型路由框架。2026-11-17 的记录未执行。2026-11-28 对 MiniMax（中国节点）的实跑已执行。两份记录的 `savings_percent` 都是 null。引用实跑中的任何数字前，先读 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`。三个标注过的后续变体后来在另一台机器上执行，记录在 `docs/a18/live/run_2026-12-04/`。`savings_percent` 为 null。`stable_improvement` 保持 false。引用其中任何数字前，先读 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`。更晚的一次本地付费 MiniMax 运行按原字节保存在 `docs/a18/live/run_2026-12-11/harness_rerun.json`。它是部分记录：`executed` 为 true，`completed` 为 false，`guard_tripped` 为 `wall-clock deadline reached`，`wall_seconds` 为 27473.58597946167。`savings_percent` 为 null。`stable_improvement` 为 false。超时原因并未被证明。把 request id 解成时间戳只是推断。请读 `docs/a18/live/run_2026-12-11/PARTIAL.md`。`--record-run-diagnostics` 已实现且默认关闭。它记录 wall、monotonic 和 boottime 的经过时间，并可以把守卫中止原因抄到 reason 为空的行上。它不重新计分。这次改动没有发出新的付费请求。
- 与 REA 6.9.0 的一次性静态比较，见 `docs/a18/REA_COMPARISON.md`。那不是套件分数。

状态：0.1.0，开发状态 Alpha。这一版是 Phase 1 基础，不是完整流水线。支持的 Python 是 3.11 起，到 3.16 但不包括 3.16。核心 CI 矩阵是 Linux、Windows 和 macOS 上的 3.11 与 3.15。没有运行时依赖。交付说明，包括已实现 / 已执行 / 未验证 / 未完成的区分，在 `docs/DELIVERY.md`。

## 安装

这些命令曾在本虚拟机的 CPython 3.12.3 上运行：

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` 打印了 `raee-reverse-lite 0.1.0`。

Python 范围：3.11 起，到 3.16 但不包括 3.16。核心 CI 矩阵是 Linux、Windows 和 macOS 上的 3.11 与 3.15。托管结果按提交记录：`docs/ci/12735f05.md` 是失败，`docs/ci/0a74bed.md`、`docs/ci/c661219.md`、`docs/ci/746addd.md` 和 `docs/ci/dce3995.md` 是那些 SHA 的成功记录。

没有运行时依赖。`pytest` 是测试附加项（`pip install ".[dev]"`）。

## 核对

托管的核心流程会安装包并运行：

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

`tests/COLLECTED_IDS.txt` 里提交的收集下限是 200 项测试。本文件和 `docs/DELIVERY.md` 里更早的说明记录了那些较旧树上更小的下限，包括 164 和更早的一次 57 项测试。那些计数仍是那些树的记录。

## 最小命令行

`ok: true` 表示命令结束。它不是验证通过。`rrl gate` 只在该主张的 `accepted_pass` 为 true 时以 0 退出，否则以 2 退出。

下面的流程曾用 `--root /tmp/rrl-readme` 运行。门禁以 2 退出，因为新主张没有支持：

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` 还会跑一条关联观察、一次通过的门禁和一次撤回。

## 结果一览

这些数字已经在本仓库里。除非所链记录另有说明，它们是单机、单样本或单次运行的结果。没有声称节省百分比。`savings_percent` 保持 null。

| 范围 | 本树中的结果 | 记录 |
| --- | --- | --- |
| zlib LTO / 已关闭的 minigzip 墙上时间目标 | 未达标。保持未达标。 | `docs/evidence/zlib_enhancement.json` |
| zlib crc32 PCLMULQDQ 目标 | 一次性样本达标。`stable_improvement` 为 false。 | `docs/evidence/zlib_crc32_goal.json`，`docs/phase4/GOAL_CRC32.md` |
| minigzip 第 2、3 次尝试（沙箱墙上时间） | 未达标。`stable_improvement` 为 false。这些未达标保持未达标。 | `docs/phase4/ATTEMPT2_RESULT.md`，`docs/phase4/ATTEMPT3_RESULT.md` |
| minigzip 第 4 次尝试（进程内 inflate/deflate） | 未达标（解压中位比 1.1347656764517347）。更换指标并没有把更早的墙上时间未达标变成通过。`stable_improvement` 为 false。 | `docs/phase4/ATTEMPT4_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3` 解析 | 未达标（中位比 0.9475223614074023，对照 0.90）。`stable_improvement` 为 false。 | `docs/phase4/LUA_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3 -flto` 解析，2026-12-04 | 在新主机上未达标（中位比 0.9023412865685713，对照 0.90）。已关闭的 `-O3` 未达标保持未达标。`stable_improvement` 为 false。 | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| aklomp/base64 0.5.3 README 的 x86 编解码 | 一次性样本达到 0.90 门槛（中位比 0.652379288319424）。`bin/base64` 从 35568 字节增至 84720 字节。`stable_improvement` 为 false。 | `docs/phase4/BASE64_RESULT.md` |
| 留出的 zlib 输入 | 记录为通过。不是 blind。 | `targets/zlib/NON_BLIND.md`，`docs/evidence/held_out_check.json` |
| Canterbury 已发表语料检查 | 记录为通过。不是 blind。不保存期望的 gzip 字节。 | `targets/zlib/published_acceptance/` |
| enwik8 验收 | 在运行冻结二进制之前封存。`blind` 为 true。 | `docs/evidence/BLIND_ACCEPTANCE.md` |
| 更广的 blind 集合（SQLite 3.54.1 Linux x64 工具和 NIST STS 2.1.2 数据） | 在运行那些候选之前封存。enwik8 记录未改。Canterbury 保持 `blind` false。 | `targets/zlib/blind_broad/` |
| 五策略路由，2026-11-17 | 未执行。`executed` 为 false。`savings_percent` 为 null。 | `docs/a18/routing_comparison_2026-11-17.json` |
| 五策略路由，2026-11-28，MiniMax 中国节点 | 已执行：20 个 zlib 任务，每个策略一次，模型为 M3.1-Flash 和 M3，没有 T2。`executed` 为 true。`savings_percent` 为 null。引用任何数字前先读所链说明。 | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`，`docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| 五策略路由变体，记录于 2026-12-04 | 在另一台主机、检出 `3018173` 上执行。合计标价 4.71662032 CNY。`savings_percent` 为 null。`stable_improvement` 为 false。引用任何数字前先读所链说明。 | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`，`docs/a18/live/run_2026-12-04/` |
| 五策略路由，2026-12-11 起保存的本地付费 MiniMax 运行 | 部分记录。`executed` 为 true。`completed` 为 false。`guard_tripped` 为 `wall-clock deadline reached`。`wall_seconds` 为 27473.58597946167。`savings_percent` 为 null。`stable_improvement` 为 false。超时原因并未被证明。 | `docs/a18/live/run_2026-12-11/harness_rerun.json`，`docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | 已实现。默认关闭。记录 wall、monotonic 和 boottime 的经过时间，并把守卫中止原因抄到 reason 为空的行上。不重新计分。没有发出新的付费请求。 | `src/raee_reverse/live_routing.py`，`tools/run_live_routing.py` |
| REA 6.9.0 | 一次性静态比较，不是套件分数。2026-11-17 的运行时跑了四个配对，不是排名。 | `docs/a18/REA_COMPARISON.md`，`docs/a18/REA_RUNTIME_2026-11-17.md` |
| 标准压力层 | 更早的一次加载仍是失败。后来一次运行通过了它自己声明的下限。 | `docs/a19/standard_tier.json`，`docs/a19/standard_tier_v3.json` |
| 扩展压力层 | 通过了 `docs/a19/EXTENDED_TIER_BUDGET.md` 声明的下限。更早的标准层失败保持失败。 | `docs/a19/extended_tier.json` |
| Rizin 函数列表对照，2026-12-04 | 在本主机上执行。不相同。`accepted_pass` 为 false。`savings_percent` 为 null。已关闭的 radare2 未达标保持未达标。 | `docs/evidence/engine_parity_rizin.json` |

未验证的事项还包括 `docs/DELIVERY.md` 和实跑路由说明里列出的其他项：更大输出上限变体里超时的请求是否被计费，以及如果密钥是套餐或配额密钥，标价 CNY 是否等于实际账单。三次变体运行记录在 `docs/a18/live/run_2026-12-04/`。`savings_percent` 为 null。没有声称节省数字。没有 T2 模型，所以按任务类型的策略不能服务 `explain` 任务。更早的一片环境的 `PATH` 上没有 `rizin`。2026-12-04 本主机从官方 OBS 仓库安装了 rizin 0.8.2，并跑了已有的备用引擎比较：`parity_executed` 为 true，`identical` 为 false，`accepted_pass` 为 false，`savings_percent` 为 null。`docs/evidence/engine_parity_rizin.json`。

## 证据放在哪里

- 交付和四类状态：`docs/DELIVERY.md`。
- 证据模型如何工作：`docs/RAEE_IN_THIS_SYSTEM.md`。
- 目标钉扎和阶段说明：`docs/phase0/`、`docs/phase2/`、`docs/phase4/`。
- 冻结测量记录：`docs/evidence/`。
- REA 和路由记录：`docs/a18/`，实跑 MiniMax 在 `docs/a18/live/`。
- 压力层记录：`docs/a19/`。
- 已记录 SHA 的托管 CI 说明：`docs/ci/`。
- 任务图：`docs/tasks/graph.json`。那些状态由一个代理写下。调度器的 `SUCCEEDED` 不是 `accepted_pass`。
- 可选的隔离、引擎和编译器检查：`docs/optional/CHECKS.md`。
- 布局：`src/raee_reverse/`（库和命令行），`tools/`（测量和检查脚本），`tests/`（核心套件），`targets/`（钉扎的树和验收集），`config/`（模型配置和价格），`generated/` 与 `repro/`（基线）。

## 已经执行过的内容

- Phase 0 说明：`docs/phase0/`。
- 账本改动之后，本虚拟机上的 `python3 -m pip install .` 和 `python3 -m pytest -q`：57 passed in 6.49s。
- 合成 ELF 加上无界面 Ghidra 12.2：`docs/phase2/DEV_SAMPLE.md`。
- zlib 1.4 的沙箱构建和封存表面：`docs/phase2/ZLIB.md`。验收不是 blind。
- 兼容基线：`generated/zlib-baseline/`。它与封存表面一致。复制品：`repro/zlib-baseline/`。
- LTO 候选未达到冻结的速度目标：`docs/evidence/zlib_enhancement.json`。该目标保持未达标。
- 另一项 crc32 目标在 `docs/phase4/GOAL_CRC32.md`。测量是 `docs/evidence/zlib_crc32_goal.json`。
- minigzip 第 2 次尝试未达到同一墙上时间门槛：`docs/phase4/ATTEMPT2_RESULT.md`。`stable_improvement` 为 false。
- minigzip 第 3 次尝试再次未达到该门槛：`docs/phase4/ATTEMPT3_RESULT.md`。解压中位比 0.9977490944434495。`stable_improvement` 为 false。
- 后来两个真实目标在构建前钉扎：Lua 5.4.9 `luac -p` 和 aklomp/base64 0.5.3。它们不是合成开发样本。说明：`docs/phase2/LUA.md` 和 `docs/phase2/BASE64.md`。
- Lua `-O3` 解析目标未达标：中位比 0.9475223614074023，对照 0.90。`docs/phase4/LUA_RESULT.md`。`stable_improvement` 为 false。
- Lua 解析第 2 次尝试在构建前冻结于 `ac928b6c79deac755c7cf39422c88ec164752af9`，在本主机上未达标：中位比 0.9023412865685713，对照 0.90。结果正确。`stable_improvement` 为 false。`docs/phase4/LUA_ATTEMPT2_RESULT.md`。已关闭的 `-O3` 未达标保持未达标。
- base64 的 x86 编解码目标在一次性样本上达到 0.90 门槛：中位比 0.652379288319424。`bin/base64` 从 35568 字节增至 84720 字节。`docs/phase4/BASE64_RESULT.md`。`stable_improvement` 为 false。
- minigzip 第 4 次尝试计的是进程内 inflate 和 deflate，不是沙箱墙上时间：`docs/phase4/ATTEMPT4_RESULT.md`。解压中位比 1.1347656764517347。更早的墙上时间未达标保持未达标。`stable_improvement` 为 false。
- REA 6.9.0 静态比较：`docs/a18/REA_COMPARISON.md`。2026-11-15 的运行时尝试没有成为比较。2026-11-17 的运行给四个配对打了分，不是排名：`docs/a18/REA_RUNTIME_2026-11-17.md`。
- 五项路由策略当时没有执行。`docs/a18/routing_comparison_2026-11-17.json` 的 `executed` 为 false，`savings_percent` 为 null。
- 2026-11-28 更新：对 MiniMax（中国节点，模型 M3.1-Flash 和 M3，没有 T2）跑了一次实况五策略比较，20 个 zlib 任务，每个策略一次。`docs/a18/live/routing_live_minimax_cn_2026-11-28.json` 的 `executed` 为 true，`savings_percent` 为 null。引用任何数字前先读 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`。上面的 2026-11-17 记录未改。
- 2026-12-04 更新：三个标注过的 MiniMax 后续变体在任何请求之前冻结。`docs/a18/live/SPEC_VARIANTS_2026-12-04.md`。它们后来在另一台主机、检出 `3018173ddc9b03795d40bb255b12d438d53538f5` 上执行，记录在 `docs/a18/live/run_2026-12-04/`。合计标价 4.71662032 CNY。`savings_percent` 为 null。`stable_improvement` 为 false。引用任何数字前先读 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`。
- 2026-12-11 更新：一次本地付费 MiniMax 运行按原字节保存在 `docs/a18/live/run_2026-12-11/harness_rerun.json`（SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`）。部分记录：`executed` 为 true，`completed` 为 false，`guard_tripped` 为 `wall-clock deadline reached`，`wall_seconds` 为 27473.58597946167，期限 90 分钟，标价字段 2.20747270 CNY，`unknown_cost_calls` 为 3。`savings_percent` 为 null。`stable_improvement` 为 false。超时原因并未被证明。把 request id 解成时间戳只是推断。`docs/a18/live/run_2026-12-11/PARTIAL.md`。本仓库没有再次发送那次请求。`--record-run-diagnostics` 已实现、默认关闭，而且没有用在那份保存的记录上。它不重新计分。
- 标准压力层：停住的加载在 `docs/a19/standard_tier.json` 里仍是失败。后来一次运行通过了声明的下限：`docs/a19/standard_tier_v3.json`。
- 留出的 zlib 输入在 `targets/zlib/held_out/`。它们不是 blind。`targets/zlib/NON_BLIND.md` 未改。
- `targets/zlib/published_acceptance/` 下的 Canterbury 语料是另一次检查。它不是 blind。不保存期望的 gzip 字节。
- `targets/zlib/blind_acceptance/` 下的 enwik8 检查在运行冻结二进制之前封存。`blind` 为 true。结果：`docs/evidence/BLIND_ACCEPTANCE.md`。MIT 许可证不覆盖 `enwik8.zip`。
- 第二份 blind 集合在 `targets/zlib/blind_broad/`：SQLite 3.54.1 Linux x64 工具和 NIST STS 2.1.2 数据文件。它在那些候选运行之前封存。enwik8 记录未改。Canterbury 集合保持 `blind` false。MIT 许可证不覆盖那些 zip。
- 扩展压力层通过了 `docs/a19/EXTENDED_TIER_BUDGET.md` 声明的下限。更早的标准层失败保持失败。结果：`docs/a19/extended_tier.json`。
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` 在 T0 选择了 `deterministic_tool`。该结果里的 `accepted_pass` 为 false。记录 id `d5ead1c546af4d1398f43f7daf259908`。
- 目标运行的网络隔离按这个顺序探测：`unshare -rn`，已安装时的 `bwrap --unshare-net`，然后一个 seccomp 过滤器，它对 `socket()` 返回 EPERM，除非域是 `AF_UNIX`。在这台主机上 `unshare -n` 仍然以 `Operation not permitted` 退出。`unshare -rn` 已确认：回环连接在其外成功，在其内以 errno 101 失败。那次运行的 `network_isolated` 为 true，`network_namespace` 为 true。确认之后没有再试 `bwrap` 和 seccomp。记录：`docs/evidence/network_isolation.json`。
- 备用引擎：`r2pipe` 2.1.0 驱动 `radare2` 5.5.0。`PATH` 上没有 `rizin`。`apt-cache show rizin` 报告没有该包。没有安装 `angr`，也没有选用它。重建的 `minigzip` sha256 与钉扎的 Ghidra 二进制一致。规范化函数列表不相同：7 个名字只在 Ghidra 导出里，6 个只在 radare2 里，162 条原始入口不一致，0 条原始入口一致。132 条单地址不一致是 `0x100000`（1048576），这是 Ghidra 地址和 ELF vaddr 之间的差。radare2 的程序入口与 ELF 头一致。减去该常数后，132 个地址一致，仍有 30 条入口不一致。`accepted_pass` 为 false。`docs/evidence/engine_parity_zlib.json`。
- Rizin，2026-12-04：Ubuntu 24.04.5 没有 `rizin` 包。来自官方 OBS 仓库 `home:RizinOrg`、面向 `xUbuntu_24.04` 的 `rizin` 0.8.2-1 已安装并运行（`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`）。没有安装 radare2，所以已有定位器通过 r2pipe 2.1.0 选了 rizin。重建的 `minigzip` sha256 与钉扎的 Ghidra 二进制一致。规范化函数列表不相同：12 个名字只在 Ghidra 导出里，11 个只在 rizin 里，157 条原始入口不一致，0 条原始入口一致。127 条单地址不一致是 `0x100000`（1048576）。rizin 的程序入口与 ELF 头一致。减去该常数后，127 个地址一致，仍有 30 条入口不一致。`identical` 保持 false。`accepted_pass` 为 false。`savings_percent` 为 null。radare2 记录没有被改标。`docs/evidence/engine_parity_rizin.json`。
- gcc 13.3.0 和 clang 18.1.3 用请求的 CFLAGS `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN` 构建了 zlib 1.4 `minigzip`。空输入、`abc`、`hello` 和 4096 字节输入的 gzip 标准输出相同。`identical` 为 true。`accepted_pass` 为 false。`docs/evidence/compiler_gzip_bytes.json`。
- 这三份记录汇总在 `docs/optional/CHECKS.md`。

任务状态：`docs/tasks/graph.json`。那些状态由一个代理写下。调度器的 `SUCCEEDED` 不是 `accepted_pass`。
