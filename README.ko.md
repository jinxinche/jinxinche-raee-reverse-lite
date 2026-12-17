# RAEE Reverse Lite (한국어 소개)

이 문서는 영어 [README.md](README.md)를 옮긴 소개입니다. 영어 페이지가 원문입니다. 이 문서는 측정 결과를 더하지 않으며, 끝나지 않은 기록을 완료로 쓰지 않습니다. `README.md`의 「简述」라는 짧은 중국어 절은 그대로 둡니다.

RAEE Reverse Lite는 작은 리버스 엔지니어링 절차를 위한 로컬 증거 장부입니다. 버전 0.1.0은 요구, 산출물, 관찰, 주장, 철회, 작업 상태를 기록합니다. zlib를 다시 구현하지 않습니다. 이 도구를 체크아웃한 것은 대상이 개선되었거나 검증되었다는 증거가 아닙니다. 명령이 끝났다는 것은 검증된 주장이 아닙니다.

방법의 참조는 읽기 전용인 [jinxinche/RAEE](https://github.com/jinxinche/RAEE)입니다. 이 저장소는 그 저장소를 수정하지 않습니다.

이 트리에 있는 것:

- 추가만 하는 장부 위의 Python CLI(`rrl` / `python3 -m raee_reverse`)와 MCP stdio 서버. `accepted_pass`는 파생된 게이트이며 신뢰도가 아닙니다. `ok: true`는 명령이 끝났다는 뜻입니다.
- 세 개의 실제 대상(zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3)에 대한 고정된 측정과 합성 개발 샘플. 한 번의 샘플에서 기준에 닿은 것이 있습니다. 여러 속도 목표와 파스 목표는 미달이며 미달 기록은 미달로 남습니다.
- 기록을 blind 또는 not-blind로 표시하는 수용 검사. 봉인된 enwik8 집합과 이후의 봉인된 넓은 집합이 포함됩니다.
- 다섯 정책 모델 라우팅 하네스. 2026-11-17 기록은 실행되지 않았습니다. 2026-11-28 MiniMax(중국 엔드포인트) 라이브 실행은 실행되었습니다. 두 기록 모두 `savings_percent`는 null입니다. 라이브 실행의 숫자를 인용하기 전에 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`를 읽으십시오. 표시된 세 후속은 나중에 다른 호스트에서 실행되어 `docs/a18/live/run_2026-12-04/`에 기록되었습니다. `savings_percent`는 null입니다. `stable_improvement`는 false로 남습니다. 숫자를 인용하기 전에 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`를 읽으십시오. 더 나중의 로컬 유료 MiniMax 실행은 바이트 그대로 `docs/a18/live/run_2026-12-11/harness_rerun.json`에 보존됩니다. 부분 기록입니다. `executed`는 true, `completed`는 false, `guard_tripped`는 `wall-clock deadline reached`, `wall_seconds`는 27473.58597946167입니다. `savings_percent`는 null입니다. `stable_improvement`는 false입니다. 그 초과 원인은 증명되지 않았습니다. request id를 시각으로 푸는 것은 추론일 뿐입니다. `docs/a18/live/run_2026-12-11/PARTIAL.md`를 읽으십시오. `--record-run-diagnostics`는 구현되어 있고 기본값은 꺼짐입니다. wall, monotonic, boottime 경과를 기록하고, reason이 비어 있는 행에 가드 중단 이유를 복사할 수 있습니다. 다시 채점하지 않습니다. 이 변경은 새 유료 요청을 보내지 않았습니다.
- REA 6.9.0과의 한 샘플 정적 비교는 `docs/a18/REA_COMPARISON.md`에 있습니다. 스위트 점수가 아닙니다.

상태: 0.1.0, 개발 상태는 Alpha입니다. 이 릴리스는 Phase 1 기초이며 전체 파이프라인이 아닙니다. 지원 Python은 3.11 이상, 3.16 미만입니다. 핵심 CI 행렬은 Linux, Windows, macOS의 3.11과 3.15입니다. 런타임 의존성은 없습니다. 구현됨 / 실행됨 / 미검증 / 미완료 구분을 포함한 전달 노트는 `docs/DELIVERY.md`에 있습니다.

## 설치

다음 명령은 이 VM의 CPython 3.12.3에서 실행되었습니다.

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version`은 `raee-reverse-lite 0.1.0`을 출력했습니다.

Python 범위는 3.11 이상, 3.16 미만입니다. 핵심 CI 행렬은 Linux, Windows, macOS의 3.11과 3.15입니다. 호스트된 결과는 커밋별입니다. `docs/ci/12735f05.md`는 실패이고, `docs/ci/0a74bed.md`, `docs/ci/c661219.md`, `docs/ci/746addd.md`, `docs/ci/dce3995.md`는 그 SHA의 성공입니다.

런타임 의존성은 없습니다. `pytest`는 테스트 추가 항목입니다(`pip install ".[dev]"`).

## 확인

호스트된 핵심 절차는 패키지를 설치하고 다음을 실행합니다.

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

`tests/COLLECTED_IDS.txt`에 커밋된 수집 하한은 200개 테스트입니다. 이 문서와 `docs/DELIVERY.md`의 더 이전 노트는 그 오래된 트리에 대해 더 작은 하한을 기록합니다. 164와 더 이전의 57개 테스트 실행이 포함됩니다. 그 개수는 그 트리의 기록으로 남습니다.

## 최소 CLI

`ok: true`는 명령이 끝났다는 뜻입니다. 검증 통과가 아닙니다. `rrl gate`는 그 주장의 `accepted_pass`가 true일 때만 0으로 끝나고, 그렇지 않으면 2입니다.

아래 흐름은 `--root /tmp/rrl-readme`로 실행되었습니다. 새 주장에 지원이 없어 게이트는 2로 끝났습니다.

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction`은 연결된 관찰, 통과하는 게이트, 철회도 실행합니다.

## 결과 한눈에 보기

이 숫자들은 이미 이 저장소에 있습니다. 연결된 기록이 달리 말하지 않는 한, 한 호스트, 한 샘플 또는 한 실행의 결과입니다. 절감 백분율은 주장하지 않습니다. `savings_percent`는 null로 남습니다.

| 범위 | 이 트리의 결과 | 기록 |
| --- | --- | --- |
| zlib LTO / 닫힌 minigzip 벽시계 목표 | 미달. 미달로 남음. | `docs/evidence/zlib_enhancement.json` |
| zlib crc32 PCLMULQDQ 목표 | 한 샘플에서 충족. `stable_improvement`는 false. | `docs/evidence/zlib_crc32_goal.json`, `docs/phase4/GOAL_CRC32.md` |
| minigzip 시도 2와 3(샌드박스 벽시계) | 미달. `stable_improvement`는 false. 그 미달은 미달로 남음. | `docs/phase4/ATTEMPT2_RESULT.md`, `docs/phase4/ATTEMPT3_RESULT.md` |
| minigzip 시도 4(프로세스 안 inflate/deflate) | 미달(압축 해제 중앙값 비 1.1347656764517347). 지표를 바꿔도 더 이전 벽시계 미달이 통과가 되지 않음. `stable_improvement`는 false. | `docs/phase4/ATTEMPT4_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3` 파스 | 미달(중앙값 비 0.9475223614074023, 기준 0.90). `stable_improvement`는 false. | `docs/phase4/LUA_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3 -flto` 파스, 2026-12-04 | 새 호스트에서 미달(중앙값 비 0.9023412865685713, 기준 0.90). 닫힌 `-O3` 미달은 미달로 남음. `stable_improvement`는 false. | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| aklomp/base64 0.5.3 README의 x86 코덱 | 한 샘플에서 0.90 기준을 충족(중앙값 비 0.652379288319424). `bin/base64`는 35568바이트에서 84720바이트로 커짐. `stable_improvement`는 false. | `docs/phase4/BASE64_RESULT.md` |
| 홀드아웃 zlib 입력 | 통과로 기록. blind가 아님. | `targets/zlib/NON_BLIND.md`, `docs/evidence/held_out_check.json` |
| Canterbury 공개 코퍼스 검사 | 통과로 기록. blind가 아님. 기대 gzip 바이트는 저장하지 않음. | `targets/zlib/published_acceptance/` |
| enwik8 수용 | 고정된 바이너리를 실행하기 전에 봉인. `blind`는 true. | `docs/evidence/BLIND_ACCEPTANCE.md` |
| 넓은 blind 집합(SQLite 3.54.1 Linux x64 도구와 NIST STS 2.1.2 데이터) | 그 후보를 실행하기 전에 봉인. enwik8 기록은 그대로. Canterbury는 `blind` false로 남음. | `targets/zlib/blind_broad/` |
| 다섯 정책 라우팅, 2026-11-17 | 실행되지 않음. `executed`는 false. `savings_percent`는 null. | `docs/a18/routing_comparison_2026-11-17.json` |
| 다섯 정책 라우팅, 2026-11-28, MiniMax 중국 엔드포인트 | 실행됨. zlib 작업 20개, 정책마다 한 번, 모델은 M3.1-Flash와 M3, T2 없음. `executed`는 true. `savings_percent`는 null. 숫자를 인용하기 전에 연결된 노트를 읽음. | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| 다섯 정책 라우팅 변형, 2026-12-04 기록 | 다른 호스트의 체크아웃 `3018173`에서 실행. 합산 표시 가격 4.71662032 CNY. `savings_percent`는 null. `stable_improvement`는 false. 숫자를 인용하기 전에 연결된 노트를 읽음. | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/run_2026-12-04/` |
| 다섯 정책 라우팅, 2026-12-11부터 보존된 로컬 유료 MiniMax 실행 | 부분 기록. `executed`는 true. `completed`는 false. `guard_tripped`는 `wall-clock deadline reached`. `wall_seconds`는 27473.58597946167. `savings_percent`는 null. `stable_improvement`는 false. 초과 원인은 증명되지 않음. | `docs/a18/live/run_2026-12-11/harness_rerun.json`, `docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | 구현됨. 기본값은 꺼짐. wall, monotonic, boottime 경과를 기록하고, reason이 비어 있는 행에 가드 중단 이유를 복사함. 다시 채점하지 않음. 새 유료 요청은 보내지 않음. | `src/raee_reverse/live_routing.py`, `tools/run_live_routing.py` |
| REA 6.9.0 | 한 샘플 정적 비교이며 스위트 점수가 아님. 2026-11-17 런타임은 네 쌍을 채점했고 순위가 아님. | `docs/a18/REA_COMPARISON.md`, `docs/a18/REA_RUNTIME_2026-11-17.md` |
| 표준 스트레스 티어 | 더 이전 부하는 실패로 남음. 나중 실행은 선언된 하한을 통과함. | `docs/a19/standard_tier.json`, `docs/a19/standard_tier_v3.json` |
| 확장 스트레스 티어 | `docs/a19/EXTENDED_TIER_BUDGET.md`가 선언한 하한을 통과함. 더 이전 표준 티어 실패는 실패로 남음. | `docs/a19/extended_tier.json` |
| Rizin 함수 목록 대조, 2026-12-04 | 이 호스트에서 실행. 동일하지 않음. `accepted_pass`는 false. `savings_percent`는 null. 닫힌 radare2 미달은 미달로 남음. | `docs/evidence/engine_parity_rizin.json` |

미검증인 것에는 `docs/DELIVERY.md`와 라이브 라우팅 노트에 적힌 다른 항목도 있습니다. 더 큰 출력 상한 변형에서 시간 초과된 요청이 청구되었는지, 키가 플랜 또는 할당량 키일 때 표시 가격 CNY가 실제 청구와 같은지입니다. 세 변형 실행은 `docs/a18/live/run_2026-12-04/`에 기록되어 있습니다. `savings_percent`는 null입니다. 절감 수치는 주장하지 않습니다. T2 모델이 없으므로 작업 유형별 정책은 `explain` 작업을 처리할 수 없습니다. 더 이전 조각에는 `PATH`에 `rizin`이 없었습니다. 2026-12-04 이 호스트는 공식 OBS 저장소에서 rizin 0.8.2를 설치하고 기존 예비 엔진 비교를 실행했습니다. `parity_executed`는 true, `identical`는 false, `accepted_pass`는 false, `savings_percent`는 null입니다. `docs/evidence/engine_parity_rizin.json`.

## 증거가 있는 곳

- 전달과 네 구분: `docs/DELIVERY.md`.
- 증거 모델의 동작: `docs/RAEE_IN_THIS_SYSTEM.md`.
- 대상 핀과 단계 노트: `docs/phase0/`, `docs/phase2/`, `docs/phase4/`.
- 고정된 측정 기록: `docs/evidence/`.
- REA와 라우팅 기록: `docs/a18/`. 라이브 MiniMax는 `docs/a18/live/`.
- 스트레스 티어 기록: `docs/a19/`.
- 기록된 SHA의 호스트된 CI 노트: `docs/ci/`.
- 작업 그래프: `docs/tasks/graph.json`. 그 상태는 한 에이전트가 썼습니다. 스케줄러의 `SUCCEEDED`는 `accepted_pass`가 아닙니다.
- 선택적 격리, 엔진, 컴파일러 검사: `docs/optional/CHECKS.md`.
- 배치: `src/raee_reverse/`(라이브러리와 CLI), `tools/`(측정과 검사 스크립트), `tests/`(핵심 스위트), `targets/`(핀된 트리와 수용 집합), `config/`(모델 프로필과 가격), `generated/`와 `repro/`(기준선).

## 실행된 것

- Phase 0 노트: `docs/phase0/`.
- 장부 변경 뒤 이 VM에서 `python3 -m pip install .`와 `python3 -m pytest -q`: 57 passed in 6.49s.
- 합성 ELF와 헤드리스 Ghidra 12.2: `docs/phase2/DEV_SAMPLE.md`.
- zlib 1.4 샌드박스 빌드와 봉인된 표면: `docs/phase2/ZLIB.md`. 수용은 blind가 아님.
- 호환 기준선: `generated/zlib-baseline/`. 봉인된 표면과 일치함. 복제본: `repro/zlib-baseline/`.
- LTO 후보는 고정된 속도 목표에 미달: `docs/evidence/zlib_enhancement.json`. 그 목표는 미달로 남음.
- 별도의 crc32 목표는 `docs/phase4/GOAL_CRC32.md`. 측정은 `docs/evidence/zlib_crc32_goal.json`.
- minigzip 시도 2는 같은 벽시계 기준에 미달: `docs/phase4/ATTEMPT2_RESULT.md`. `stable_improvement`는 false.
- minigzip 시도 3도 그 기준에 미달: `docs/phase4/ATTEMPT3_RESULT.md`. 압축 해제 중앙값 비 0.9977490944434495. `stable_improvement`는 false.
- 나중의 두 실제 대상은 빌드 전에 핀됨. Lua 5.4.9 `luac -p`와 aklomp/base64 0.5.3. 합성 개발 샘플이 아님. 노트: `docs/phase2/LUA.md`와 `docs/phase2/BASE64.md`.
- Lua `-O3` 파스 목표는 미달. 중앙값 비 0.9475223614074023, 기준 0.90. `docs/phase4/LUA_RESULT.md`. `stable_improvement`는 false.
- Lua 파스 시도 2는 빌드 전에 `ac928b6c79deac755c7cf39422c88ec164752af9`에서 고정되었고 이 호스트에서 미달. 중앙값 비 0.9023412865685713, 기준 0.90. 맞음. `stable_improvement`는 false. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. 닫힌 `-O3` 미달은 미달로 남음.
- base64 x86 코덱 목표는 한 샘플에서 0.90 기준을 충족. 중앙값 비 0.652379288319424. `bin/base64`는 35568바이트에서 84720바이트로 커짐. `docs/phase4/BASE64_RESULT.md`. `stable_improvement`는 false.
- minigzip 시도 4는 샌드박스 벽시계가 아니라 프로세스 안의 inflate와 deflate를 잼. `docs/phase4/ATTEMPT4_RESULT.md`. 압축 해제 중앙값 비 1.1347656764517347. 더 이전 벽시계 미달은 미달로 남음. `stable_improvement`는 false.
- REA 6.9.0 정적 비교: `docs/a18/REA_COMPARISON.md`. 2026-11-15 런타임 시도는 비교가 되지 않음. 2026-11-17 실행은 네 쌍을 채점했고 순위가 아님: `docs/a18/REA_RUNTIME_2026-11-17.md`.
- 다섯 라우팅 정책은 그때 실행되지 않음. `docs/a18/routing_comparison_2026-11-17.json`의 `executed`는 false, `savings_percent`는 null.
- 2026-11-28 갱신: MiniMax(중국 엔드포인트, 모델 M3.1-Flash와 M3, T2 없음)에 대해 zlib 작업 20개, 정책마다 한 번의 라이브 비교를 실행함. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json`의 `executed`는 true, `savings_percent`는 null. 숫자를 인용하기 전에 `docs/a18/live/ROUTING_LIVE_2026-11-28.md`를 읽음. 위의 2026-11-17 기록은 그대로임.
- 2026-12-04 갱신: 표시된 세 MiniMax 후속은 어떤 요청보다 먼저 고정됨. `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`. 나중에 다른 호스트의 체크아웃 `3018173ddc9b03795d40bb255b12d438d53538f5`에서 실행되어 `docs/a18/live/run_2026-12-04/`에 기록됨. 합산 표시 가격 4.71662032 CNY. `savings_percent`는 null. `stable_improvement`는 false. 숫자를 인용하기 전에 `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`를 읽음.
- 2026-12-11 갱신: 로컬 유료 MiniMax 실행은 바이트 그대로 `docs/a18/live/run_2026-12-11/harness_rerun.json`에 보존됨(SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`). 부분 기록. `executed`는 true, `completed`는 false, `guard_tripped`는 `wall-clock deadline reached`, `wall_seconds`는 27473.58597946167, 기한은 90분, 표시 가격 필드는 2.20747270 CNY, `unknown_cost_calls`는 3. `savings_percent`는 null. `stable_improvement`는 false. 초과 원인은 증명되지 않음. request id를 시각으로 푸는 것은 추론일 뿐임. `docs/a18/live/run_2026-12-11/PARTIAL.md`. 이 저장소는 그 요청을 다시 보내지 않음. `--record-run-diagnostics`는 구현되어 있고 기본값은 꺼짐이며, 그 보존된 기록에는 쓰이지 않음. 다시 채점하지 않음.
- 표준 스트레스 티어: 멈춘 부하는 `docs/a19/standard_tier.json`에서 실패로 남음. 나중 실행은 선언된 하한을 통과함: `docs/a19/standard_tier_v3.json`.
- 홀드아웃 zlib 입력은 `targets/zlib/held_out/`. blind가 아님. `targets/zlib/NON_BLIND.md`는 그대로임.
- `targets/zlib/published_acceptance/`의 Canterbury 코퍼스는 별도 검사. blind가 아님. 기대 gzip 바이트는 저장하지 않음.
- `targets/zlib/blind_acceptance/`의 enwik8 검사는 고정된 바이너리를 실행하기 전에 봉인됨. `blind`는 true. 결과: `docs/evidence/BLIND_ACCEPTANCE.md`. MIT 라이선스는 `enwik8.zip`을 다루지 않음.
- 두 번째 blind 집합은 `targets/zlib/blind_broad/`. SQLite 3.54.1 Linux x64 도구와 NIST STS 2.1.2 데이터 파일. 그 후보를 실행하기 전에 봉인됨. enwik8 기록은 그대로. Canterbury는 `blind` false로 남음. MIT 라이선스는 그 zip을 다루지 않음.
- 확장 스트레스 티어는 `docs/a19/EXTENDED_TIER_BUDGET.md`가 선언한 하한을 통과함. 더 이전 표준 티어 실패는 실패로 남음. 결과: `docs/a19/extended_tier.json`.
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json`는 T0에서 `deterministic_tool`을 고름. 그 결과의 `accepted_pass`는 false. 기록 id `d5ead1c546af4d1398f43f7daf259908`.
- 대상 실행의 네트워크 격리는 이 순서로 살핌. `unshare -rn`, 설치되어 있으면 `bwrap --unshare-net`, 그다음 `socket()`이 `AF_UNIX`가 아니면 EPERM을 반환하는 seccomp 필터. 이 호스트에서 `unshare -n`은 여전히 `Operation not permitted`로 끝남. `unshare -rn`은 확인됨. 루프백 연결은 바깥에서는 성공하고 안에서는 errno 101로 실패함. 그 실행의 `network_isolated`는 true, `network_namespace`는 true. 확인 뒤에 `bwrap`와 seccomp는 시도하지 않음. 기록: `docs/evidence/network_isolation.json`.
- 예비 엔진: `r2pipe` 2.1.0이 `radare2` 5.5.0을 구동함. `PATH`에 `rizin`이 없었음. `apt-cache show rizin`은 그 패키지가 없다고 보고함. `angr`는 설치하지 않았고 선택하지도 않음. 다시 빌드한 `minigzip` sha256은 핀된 Ghidra 바이너리와 일치함. 정규화된 함수 목록은 동일하지 않음. Ghidra 내보내기에만 있는 이름 7개, radare2에만 있는 이름 6개, 원시 진입 불일치 162, 원시 진입 일치 0. 단일 주소 불일치 132는 `0x100000`(1048576)이며 Ghidra 주소와 ELF vaddr의 차이임. radare2의 프로그램 진입은 ELF 헤더와 일치함. 그 상수를 빼면 132개 주소가 일치하고 진입 불일치 30개가 남음. `accepted_pass`는 false. `docs/evidence/engine_parity_zlib.json`.
- Rizin, 2026-12-04: Ubuntu 24.04.5에는 `rizin` 패키지가 없음. 공식 OBS 저장소 `home:RizinOrg`의 `xUbuntu_24.04`용 `rizin` 0.8.2-1을 설치하고 실행함(`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`). radare2는 설치되지 않아 기존 위치 찾기가 r2pipe 2.1.0을 통해 rizin을 고름. 다시 빌드한 `minigzip` sha256은 핀된 Ghidra 바이너리와 일치함. 정규화된 함수 목록은 동일하지 않음. Ghidra 내보내기에만 있는 이름 12개, rizin에만 있는 이름 11개, 원시 진입 불일치 157, 원시 진입 일치 0. 단일 주소 불일치 127은 `0x100000`(1048576). rizin의 프로그램 진입은 ELF 헤더와 일치함. 그 상수를 빼면 127개 주소가 일치하고 진입 불일치 30개가 남음. `identical`는 false로 남음. `accepted_pass`는 false. `savings_percent`는 null. radare2 기록의 라벨은 바꾸지 않음. `docs/evidence/engine_parity_rizin.json`.
- gcc 13.3.0과 clang 18.1.3은 요청된 CFLAGS `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN`로 zlib 1.4 `minigzip`를 빌드함. 빈 입력, `abc`, `hello`, 4096바이트 입력의 gzip 표준 출력은 동일함. `identical`는 true. `accepted_pass`는 false. `docs/evidence/compiler_gzip_bytes.json`.
- 세 기록의 요약은 `docs/optional/CHECKS.md`.

작업 상태: `docs/tasks/graph.json`. 그 상태는 한 에이전트가 썼습니다. 스케줄러의 `SUCCEEDED`는 `accepted_pass`가 아닙니다.
