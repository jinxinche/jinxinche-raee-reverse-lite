# RAEE Reverse Lite（日本語の紹介）

この文書は英語の [README.md](README.md) からの翻訳です。英語版が原典です。この文書は測定結果を加えず、未完了の記録を完了とは書きません。`README.md` の「简述」と題した短い中国語の節はそのまま残しています。

RAEE Reverse Lite は、小さなリバースエンジニアリング手順のためのローカルな証拠台帳です。バージョン 0.1.0 は、要件、成果物、観察、主張、撤回、タスク状態を記録します。zlib を再実装しません。このツールをチェックアウトしたことは、対象が改善されたことや検証されたことの証明ではありません。コマンドが終わったことは、検証済みの主張ではありません。

方法の参照先は読み取り専用の [jinxinche/RAEE](https://github.com/jinxinche/RAEE) です。このリポジトリはあのリポジトリを変更しません。

このツリーにあるもの:

- 追記のみの台帳の上の Python CLI（`rrl` / `python3 -m raee_reverse`）と MCP stdio サーバ。`accepted_pass` は導出されたゲートであり、信頼度ではありません。`ok: true` はコマンドが終わったことを意味します。
- 三つの実対象（zlib 1.4、Lua 5.4.9、aklomp/base64 0.5.3）の凍結した測定と、合成の開発サンプル。一回のサンプルで基準に達したものがあります。いくつかの速度目標と解析目標は未達のままで、未達の記録は未達のままです。
- 記録を blind または not-blind とラベルする受理検査。封印された enwik8 集合と、その後の封印された広い集合を含みます。
- 五方針のモデルルーティングハーネス。2026-11-17 の記録は未実行です。2026-11-28 の MiniMax（中国エンドポイント）へのライブ実行は実行済みです。両方の記録で `savings_percent` は null です。ライブ実行の数値を引用する前に `docs/a18/live/ROUTING_LIVE_2026-11-28.md` を読んでください。ラベル付きの三つの後続は、別のホストで後から実行され、`docs/a18/live/run_2026-12-04/` に記録されています。`savings_percent` は null です。`stable_improvement` は false のままです。数値を引用する前に `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` を読んでください。さらに後のローカルな有料 MiniMax 実行は、バイト列のまま `docs/a18/live/run_2026-12-11/harness_rerun.json` に保存されています。部分記録です。`executed` は true、`completed` は false、`guard_tripped` は `wall-clock deadline reached`、`wall_seconds` は 27473.58597946167 です。`savings_percent` は null です。`stable_improvement` は false です。その超過の原因は証明されていません。request id を時刻として読むのは推論にすぎません。`docs/a18/live/run_2026-12-11/PARTIAL.md` を読んでください。`--record-run-diagnostics` は実装済みで、既定ではオフです。wall、monotonic、boottime の経過を記録し、reason が空の行へガード中断の理由を写せます。再採点はしません。この変更は新しい有料リクエストを送っていません。
- REA 6.9.0 との一サンプルの静的比較は `docs/a18/REA_COMPARISON.md` にあります。スイートの得点ではありません。

状態: 0.1.0、開発状態は Alpha。このリリースは Phase 1 の基礎であり、パイプライン全体ではありません。対応する Python は 3.11 以上、3.16 未満です。中核の CI 行列は Linux、Windows、macOS 上の 3.11 と 3.15 です。実行時の依存はありません。実装済み / 実行済み / 未検証 / 未完了の区別を含む引き渡しメモは `docs/DELIVERY.md` にあります。

## インストール

次のコマンドは、この VM の CPython 3.12.3 で実行されました。

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` は `raee-reverse-lite 0.1.0` を表示しました。

Python の範囲は 3.11 以上、3.16 未満です。中核の CI 行列は Linux、Windows、macOS 上の 3.11 と 3.15 です。ホストされた結果はコミットごとです。`docs/ci/12735f05.md` は失敗で、`docs/ci/0a74bed.md`、`docs/ci/c661219.md`、`docs/ci/746addd.md`、`docs/ci/dce3995.md` はそれらの SHA の成功です。

実行時の依存はありません。`pytest` はテスト用の追加です（`pip install ".[dev]"`）。

## 確認

ホストされた中核の手順はパッケージを入れ、次を実行します。

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

`tests/COLLECTED_IDS.txt` にコミットされた収集の下限は 200 件です。この文書と `docs/DELIVERY.md` のより前の記述は、それらの古いツリーについてより小さい下限を記録しています。164 と、さらに前の 57 件の実行を含みます。それらの件数は、それらのツリーの記録のままです。

## 最小の CLI

`ok: true` はコマンドが終わったことを意味します。検証の合格ではありません。`rrl gate` は、その主張の `accepted_pass` が true のときだけ終了コード 0 で、それ以外は 2 です。

次の流れは `--root /tmp/rrl-readme` で実行されました。新しい主張に支持がなかったため、ゲートは 2 で終了しました。

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` は、結び付いた観察、合格するゲート、撤回も実行します。

## 結果の一覧

これらの数値はすでにこのリポジトリにあります。リンク先の記録が別に言わない限り、一台、一サンプル、または一回の実行の結果です。節約の百分率は主張していません。`savings_percent` は null のままです。

| 範囲 | このツリーでの結果 | 記録 |
| --- | --- | --- |
| zlib LTO / 閉じた minigzip の壁時計目標 | 未達。未達のまま。 | `docs/evidence/zlib_enhancement.json` |
| zlib crc32 PCLMULQDQ 目標 | 一サンプルで達した。`stable_improvement` は false。 | `docs/evidence/zlib_crc32_goal.json`、`docs/phase4/GOAL_CRC32.md` |
| minigzip の試行 2 と 3（サンドボックスの壁時計） | 未達。`stable_improvement` は false。それらの未達は未達のまま。 | `docs/phase4/ATTEMPT2_RESULT.md`、`docs/phase4/ATTEMPT3_RESULT.md` |
| minigzip の試行 4（プロセス内の inflate/deflate） | 未達（伸長の中央値比 1.1347656764517347）。指標を変えても、より前の壁時計の未達は合格にならない。`stable_improvement` は false。 | `docs/phase4/ATTEMPT4_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3` の解析 | 未達（中央値比 0.9475223614074023、基準 0.90）。`stable_improvement` は false。 | `docs/phase4/LUA_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3 -flto` の解析、2026-12-04 | 新しいホストで未達（中央値比 0.9023412865685713、基準 0.90）。閉じた `-O3` の未達は未達のまま。`stable_improvement` は false。 | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| aklomp/base64 0.5.3 の README にある x86 コーデック | 一サンプルで 0.90 の基準に達した（中央値比 0.652379288319424）。`bin/base64` は 35568 バイトから 84720 バイトに増えた。`stable_improvement` は false。 | `docs/phase4/BASE64_RESULT.md` |
| ホールドアウトの zlib 入力 | 合格として記録。blind ではない。 | `targets/zlib/NON_BLIND.md`、`docs/evidence/held_out_check.json` |
| Canterbury の公開コーパス検査 | 合格として記録。blind ではない。期待する gzip バイトは保存していない。 | `targets/zlib/published_acceptance/` |
| enwik8 の受理 | 凍結したバイナリを実行する前に封印。`blind` は true。 | `docs/evidence/BLIND_ACCEPTANCE.md` |
| 広い blind 集合（SQLite 3.54.1 Linux x64 ツールと NIST STS 2.1.2 のデータ） | それらの候補を実行する前に封印。enwik8 の記録は不変。Canterbury は `blind` false のまま。 | `targets/zlib/blind_broad/` |
| 五方針ルーティング、2026-11-17 | 未実行。`executed` は false。`savings_percent` は null。 | `docs/a18/routing_comparison_2026-11-17.json` |
| 五方針ルーティング、2026-11-28、MiniMax 中国エンドポイント | 実行済み。zlib のタスク 20、方針ごとに一回、モデルは M3.1-Flash と M3、T2 はない。`executed` は true。`savings_percent` は null。数値を引用する前にリンク先を読む。 | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`、`docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| 五方針ルーティングの変種、2026-12-04 に記録 | 別ホストのチェックアウト `3018173` で実行。合計の表示価格 4.71662032 CNY。`savings_percent` は null。`stable_improvement` は false。数値を引用する前にリンク先を読む。 | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`、`docs/a18/live/run_2026-12-04/` |
| 五方針ルーティング、2026-12-11 から保存したローカルな有料 MiniMax 実行 | 部分記録。`executed` は true。`completed` は false。`guard_tripped` は `wall-clock deadline reached`。`wall_seconds` は 27473.58597946167。`savings_percent` は null。`stable_improvement` は false。超過の原因は証明されていない。 | `docs/a18/live/run_2026-12-11/harness_rerun.json`、`docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | 実装済み。既定ではオフ。wall、monotonic、boottime の経過を記録し、reason が空の行へガード中断の理由を写す。再採点はしない。新しい有料リクエストは送っていない。 | `src/raee_reverse/live_routing.py`、`tools/run_live_routing.py` |
| REA 6.9.0 | 一サンプルの静的比較であり、スイートの得点ではない。2026-11-17 の実行時は四組を採点し、順位付けではない。 | `docs/a18/REA_COMPARISON.md`、`docs/a18/REA_RUNTIME_2026-11-17.md` |
| 標準ストレステア | より前の負荷は失敗のまま。後の実行は宣言された下限を通過した。 | `docs/a19/standard_tier.json`、`docs/a19/standard_tier_v3.json` |
| 拡張ストレステア | `docs/a19/EXTENDED_TIER_BUDGET.md` が宣言した下限を通過した。より前の標準テアの失敗は失敗のまま。 | `docs/a19/extended_tier.json` |
| Rizin の関数一覧の一致、2026-12-04 | このホストで実行。同一ではない。`accepted_pass` は false。`savings_percent` は null。閉じた radare2 の未達は未達のまま。 | `docs/evidence/engine_parity_rizin.json` |

未検証の事項には、`docs/DELIVERY.md` とライブルーティングのメモに挙がる他の項目もあります。より大きい出力上限の変種でタイムアウトしたリクエストが課金されたか、鍵がプランまたはクォータの鍵であるとき表示価格の CNY が実際の請求と等しいか、です。三つの変種の実行は `docs/a18/live/run_2026-12-04/` に記録されています。`savings_percent` は null です。節約の数値は主張していません。T2 のモデルはないので、タスク種別ごとの方針は `explain` タスクを扱えません。より前の切片では `PATH` に `rizin` がありませんでした。2026-12-04、このホストは公式 OBS リポジトリから rizin 0.8.2 を入れ、既存の予備エンジン比較を実行しました。`parity_executed` は true、`identical` は false、`accepted_pass` は false、`savings_percent` は null です。`docs/evidence/engine_parity_rizin.json`。

## 証拠の場所

- 引き渡しと四区分: `docs/DELIVERY.md`。
- 証拠モデルの働き: `docs/RAEE_IN_THIS_SYSTEM.md`。
- 対象のピンと段階メモ: `docs/phase0/`、`docs/phase2/`、`docs/phase4/`。
- 凍結した測定記録: `docs/evidence/`。
- REA とルーティングの記録: `docs/a18/`。ライブの MiniMax は `docs/a18/live/`。
- ストレステアの記録: `docs/a19/`。
- 記録された SHA のホストされた CI メモ: `docs/ci/`。
- タスクグラフ: `docs/tasks/graph.json`。それらの状態は一人のエージェントが書きました。スケジューラの `SUCCEEDED` は `accepted_pass` ではありません。
- 任意の隔離、エンジン、コンパイラ検査: `docs/optional/CHECKS.md`。
- 配置: `src/raee_reverse/`（ライブラリと CLI）、`tools/`（測定と検査のスクリプト）、`tests/`（中核スイート）、`targets/`（ピンしたツリーと受理集合）、`config/`（モデルプロファイルと価格）、`generated/` と `repro/`（ベースライン）。

## 実行されたこと

- Phase 0 のメモ: `docs/phase0/`。
- 台帳の変更の後、この VM での `python3 -m pip install .` と `python3 -m pytest -q`: 57 passed in 6.49s。
- 合成 ELF とヘッドレスの Ghidra 12.2: `docs/phase2/DEV_SAMPLE.md`。
- zlib 1.4 のサンドボックスビルドと封印された面: `docs/phase2/ZLIB.md`。受理は blind ではない。
- 互換ベースライン: `generated/zlib-baseline/`。封印された面と一致した。複製: `repro/zlib-baseline/`。
- LTO 候補は凍結した速度目標に未達: `docs/evidence/zlib_enhancement.json`。その目標は未達のまま。
- 別の crc32 目標は `docs/phase4/GOAL_CRC32.md`。測定は `docs/evidence/zlib_crc32_goal.json`。
- minigzip の試行 2 は同じ壁時計の基準に未達: `docs/phase4/ATTEMPT2_RESULT.md`。`stable_improvement` は false。
- minigzip の試行 3 もその基準に未達: `docs/phase4/ATTEMPT3_RESULT.md`。伸長の中央値比 0.9977490944434495。`stable_improvement` は false。
- 後の二つの実対象は、ビルドの前にピンされた。Lua 5.4.9 `luac -p` と aklomp/base64 0.5.3。合成の開発サンプルではない。メモ: `docs/phase2/LUA.md` と `docs/phase2/BASE64.md`。
- Lua の `-O3` 解析目標は未達。中央値比 0.9475223614074023、基準 0.90。`docs/phase4/LUA_RESULT.md`。`stable_improvement` は false。
- Lua 解析の試行 2 はビルドの前に `ac928b6c79deac755c7cf39422c88ec164752af9` で凍結され、このホストで未達。中央値比 0.9023412865685713、基準 0.90。正しい。`stable_improvement` は false。`docs/phase4/LUA_ATTEMPT2_RESULT.md`。閉じた `-O3` の未達は未達のまま。
- base64 の x86 コーデック目標は一サンプルで 0.90 の基準に達した。中央値比 0.652379288319424。`bin/base64` は 35568 バイトから 84720 バイトに増えた。`docs/phase4/BASE64_RESULT.md`。`stable_improvement` は false。
- minigzip の試行 4 はサンドボックスの壁時計ではなく、プロセス内の inflate と deflate を計る。`docs/phase4/ATTEMPT4_RESULT.md`。伸長の中央値比 1.1347656764517347。より前の壁時計の未達は未達のまま。`stable_improvement` は false。
- REA 6.9.0 の静的比較: `docs/a18/REA_COMPARISON.md`。2026-11-15 の実行時の試みは比較にならなかった。2026-11-17 の実行は四組を採点し、順位付けではない: `docs/a18/REA_RUNTIME_2026-11-17.md`。
- 五つのルーティング方針は、その時点では実行されていない。`docs/a18/routing_comparison_2026-11-17.json` の `executed` は false、`savings_percent` は null。
- 2026-11-28 の更新: MiniMax（中国エンドポイント、モデル M3.1-Flash と M3、T2 なし）に対し、zlib のタスク 20、方針ごとに一回のライブ比較を実行した。`docs/a18/live/routing_live_minimax_cn_2026-11-28.json` の `executed` は true、`savings_percent` は null。数値を引用する前に `docs/a18/live/ROUTING_LIVE_2026-11-28.md` を読む。上の 2026-11-17 の記録は不変。
- 2026-12-04 の更新: ラベル付きの三つの MiniMax 後続は、リクエストの前に凍結された。`docs/a18/live/SPEC_VARIANTS_2026-12-04.md`。それらは後から別ホストのチェックアウト `3018173ddc9b03795d40bb255b12d438d53538f5` で実行され、`docs/a18/live/run_2026-12-04/` に記録された。合計の表示価格 4.71662032 CNY。`savings_percent` は null。`stable_improvement` は false。数値を引用する前に `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` を読む。
- 2026-12-11 の更新: ローカルな有料 MiniMax 実行は、バイト列のまま `docs/a18/live/run_2026-12-11/harness_rerun.json` に保存されている（SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`）。部分記録。`executed` は true、`completed` は false、`guard_tripped` は `wall-clock deadline reached`、`wall_seconds` は 27473.58597946167、期限は 90 分、表示価格の欄は 2.20747270 CNY、`unknown_cost_calls` は 3。`savings_percent` は null。`stable_improvement` は false。超過の原因は証明されていない。request id を時刻として読むのは推論にすぎない。`docs/a18/live/run_2026-12-11/PARTIAL.md`。このリポジトリはそのリクエストを再送していない。`--record-run-diagnostics` は実装済みで既定オフであり、その保存された記録では使われていない。再採点はしない。
- 標準ストレステア: 止まった負荷は `docs/a19/standard_tier.json` で失敗のまま。後の実行は宣言された下限を通過した: `docs/a19/standard_tier_v3.json`。
- ホールドアウトの zlib 入力は `targets/zlib/held_out/`。blind ではない。`targets/zlib/NON_BLIND.md` は不変。
- `targets/zlib/published_acceptance/` の Canterbury コーパスは別の検査。blind ではない。期待する gzip バイトは保存していない。
- `targets/zlib/blind_acceptance/` の enwik8 検査は、凍結したバイナリを実行する前に封印された。`blind` は true。結果: `docs/evidence/BLIND_ACCEPTANCE.md`。MIT ライセンスは `enwik8.zip` を覆わない。
- 二つ目の blind 集合は `targets/zlib/blind_broad/`。SQLite 3.54.1 Linux x64 ツールと NIST STS 2.1.2 のデータファイル。それらの候補を実行する前に封印された。enwik8 の記録は不変。Canterbury は `blind` false のまま。MIT ライセンスはそれらの zip を覆わない。
- 拡張ストレステアは `docs/a19/EXTENDED_TIER_BUDGET.md` が宣言した下限を通過した。より前の標準テアの失敗は失敗のまま。結果: `docs/a19/extended_tier.json`。
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` は T0 で `deterministic_tool` を選んだ。その結果の `accepted_pass` は false。記録 id `d5ead1c546af4d1398f43f7daf259908`。
- 対象実行のネットワーク隔離は、この順で探る。`unshare -rn`、入っていれば `bwrap --unshare-net`、次に `socket()` が `AF_UNIX` 以外なら EPERM を返す seccomp フィルタ。このホストでは `unshare -n` はなお `Operation not permitted` で終了する。`unshare -rn` は確認された。ループバック接続は外側では成功し、内側では errno 101 で失敗した。その実行の `network_isolated` は true、`network_namespace` は true。確認の後、`bwrap` と seccomp は試していない。記録: `docs/evidence/network_isolation.json`。
- 予備エンジン: `r2pipe` 2.1.0 が `radare2` 5.5.0 を駆動する。`PATH` に `rizin` はなかった。`apt-cache show rizin` はそのパッケージがないと報告した。`angr` は入れず、選んでもいない。再ビルドした `minigzip` の sha256 はピンした Ghidra バイナリと一致する。正規化した関数一覧は同一ではない。Ghidra の書き出しにだけある名前が 7、radare2 にだけある名前が 6、生の入口の不一致が 162、生の入口の一致が 0。単一アドレスの不一致 132 は `0x100000`（1048576）で、Ghidra のアドレスと ELF の vaddr の差である。radare2 のプログラム入口は ELF ヘッダと一致する。その定数を引くと 132 アドレスが一致し、入口の不一致は 30 残る。`accepted_pass` は false。`docs/evidence/engine_parity_zlib.json`。
- Rizin、2026-12-04: Ubuntu 24.04.5 に `rizin` パッケージはない。公式 OBS リポジトリ `home:RizinOrg` の `xUbuntu_24.04` 向け `rizin` 0.8.2-1 を入れ、実行した（`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`）。radare2 は入っていないので、既存の位置決めが r2pipe 2.1.0 経由で rizin を選んだ。再ビルドした `minigzip` の sha256 はピンした Ghidra バイナリと一致する。正規化した関数一覧は同一ではない。Ghidra の書き出しにだけある名前が 12、rizin にだけある名前が 11、生の入口の不一致が 157、生の入口の一致が 0。単一アドレスの不一致 127 は `0x100000`（1048576）。rizin のプログラム入口は ELF ヘッダと一致する。その定数を引くと 127 アドレスが一致し、入口の不一致は 30 残る。`identical` は false のまま。`accepted_pass` は false。`savings_percent` は null。radare2 の記録はラベルを変えていない。`docs/evidence/engine_parity_rizin.json`。
- gcc 13.3.0 と clang 18.1.3 は、要求された CFLAGS `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN` で zlib 1.4 の `minigzip` をビルドした。空、`abc`、`hello`、4096 バイト入力の gzip 標準出力は同一だった。`identical` は true。`accepted_pass` は false。`docs/evidence/compiler_gzip_bytes.json`。
- 三つの記録の要約は `docs/optional/CHECKS.md`。

タスク状態: `docs/tasks/graph.json`。それらの状態は一人のエージェントが書きました。スケジューラの `SUCCEEDED` は `accepted_pass` ではありません。
