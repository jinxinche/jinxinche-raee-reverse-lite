# RAEE Reverse Lite (introdução em português)

Este ficheiro é uma tradução da página em inglês [README.md](README.md). A página em inglês é a fonte. Este ficheiro não acrescenta resultados e não transforma um registo incompleto num registo concluído. A secção curta em chinês intitulada «简述» permanece em `README.md`.

RAEE Reverse Lite é um livro local de evidência para um fluxo pequeno de engenharia inversa. A versão 0.1.0 regista requisitos, artefactos, observações, afirmações, retractações e o estado das tarefas. Não reimplementa o zlib. Um checkout desta ferramenta não prova que um alvo foi melhorado ou verificado. Um comando terminado não é uma afirmação verificada.

A referência do método é [jinxinche/RAEE](https://github.com/jinxinche/RAEE), só de leitura. Este repositório não modifica aquele.

Esta árvore contém:

- Uma CLI Python (`rrl` / `python3 -m raee_reverse`) e um servidor MCP stdio sobre um livro só de acréscimo. `accepted_pass` é uma porta derivada, não uma pontuação de confiança. `ok: true` significa que o comando terminou.
- Medições congeladas em três alvos reais (zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3) e uma amostra sintética de desenvolvimento. Algumas barras de uma só amostra foram atingidas. Vários objetivos de velocidade e de análise falharam e continuam falhados.
- Verificações de aceitação que rotulam os registos como blind ou not-blind, incluindo um conjunto enwik8 selado e um conjunto largo selado mais tarde.
- Um arnês de encaminhamento de modelos com cinco políticas. O registo de 2026-11-17 não foi executado. Uma execução ao vivo de 2026-11-28 contra o MiniMax (ponto da China) foi executada. `savings_percent` é null em ambos os registos. Leia `docs/a18/live/ROUTING_LIVE_2026-11-28.md` antes de citar qualquer número dessa execução. Três seguimentos rotulados foram depois executados noutro anfitrião e registados em `docs/a18/live/run_2026-12-04/`. `savings_percent` é null. `stable_improvement` permanece false. Leia `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` antes de citar qualquer número. Uma execução local paga posterior do MiniMax está preservada byte a byte em `docs/a18/live/run_2026-12-11/harness_rerun.json`. É parcial: `executed` é true, `completed` é false, `guard_tripped` é `wall-clock deadline reached`, `wall_seconds` é 27473.58597946167. `savings_percent` é null. `stable_improvement` é false. A causa desse excesso não está demonstrada. Decodificar um request id como marca temporal é apenas uma inferência. Leia `docs/a18/live/run_2026-12-11/PARTIAL.md`. `--record-run-diagnostics` está implementado e desligado por omissão. Regista o tempo decorrido de wall, monotonic e boottime e pode copiar um motivo de aborto do guarda para uma linha cujo reason está vazio. Não volta a pontuar. Esta alteração não enviou um pedido pago novo.
- Uma comparação estática de uma amostra com o REA 6.9.0 em `docs/a18/REA_COMPARISON.md`. Essa comparação não é uma pontuação de suite.

Estado: 0.1.0, estado de desenvolvimento Alpha. Esta entrega é a base da Fase 1, não o fluxo completo. Python suportado: de 3.11 até, sem incluir, 3.16. A matriz central de CI é Linux, Windows e macOS em 3.11 e 3.15. Não há dependências de execução. As notas de entrega, com as distinções implementado / executado / não verificado / não feito, estão em `docs/DELIVERY.md`.

## Instalação

Estes comandos correram nesta VM com CPython 3.12.3:

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` imprimiu `raee-reverse-lite 0.1.0`.

Intervalo de Python: de 3.11 até, sem incluir, 3.16. A matriz central de CI é Linux, Windows e macOS em 3.11 e 3.15. Os resultados alojados são por commit: `docs/ci/12735f05.md` é uma falha, e `docs/ci/0a74bed.md`, `docs/ci/c661219.md`, `docs/ci/746addd.md` e `docs/ci/dce3995.md` são sucessos desses SHA.

Não há dependências de execução. `pytest` é um extra de testes (`pip install ".[dev]"`).

## Verificação

O fluxo central alojado instala o pacote e executa:

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

O piso de recolha cometido em `tests/COLLECTED_IDS.txt` é de 200 testes. Notas anteriores neste ficheiro e em `docs/DELIVERY.md` registam pisos menores dessas árvores mais antigas, incluindo 164 e uma execução anterior de 57 testes. Essas contagens continuam a ser registos dessas árvores.

## CLI mínima

`ok: true` significa que o comando terminou. Não é uma verificação aprovada. `rrl gate` sai com 0 só quando o `accepted_pass` dessa afirmação é true, e sai com 2 caso contrário.

Este fluxo correu com `--root /tmp/rrl-readme`. A porta saiu com 2 porque a afirmação nova não tinha apoio:

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` também corre uma observação ligada, uma porta que passa e uma retractação.

## Resultados num relance

Estes números já estão neste repositório. São resultados de um anfitrião, de uma amostra ou de uma execução, salvo se o registo ligado disser outra coisa. Não se afirma uma percentagem de poupança. `savings_percent` permanece null.

| Área | Resultado nesta árvore | Registo |
| --- | --- | --- |
| zlib LTO / objetivo fechado de tempo de parede do minigzip | Falhado. Continua falhado. | `docs/evidence/zlib_enhancement.json` |
| objetivo crc32 PCLMULQDQ do zlib | Atingido numa amostra. `stable_improvement` é false. | `docs/evidence/zlib_crc32_goal.json`, `docs/phase4/GOAL_CRC32.md` |
| tentativas 2 e 3 do minigzip (tempo de parede em sandbox) | Falhadas. `stable_improvement` é false. Essas falhas continuam falhas. | `docs/phase4/ATTEMPT2_RESULT.md`, `docs/phase4/ATTEMPT3_RESULT.md` |
| tentativa 4 do minigzip (inflate/deflate no processo) | Falhada (razão mediana de descompressão 1.1347656764517347). Mudar a métrica não transformou as falhas anteriores de tempo de parede em aprovações. `stable_improvement` é false. | `docs/phase4/ATTEMPT4_RESULT.md` |
| análise Lua 5.4.9 `luac -p` / `-O3` | Falhada (razão mediana 0.9475223614074023 contra 0.90). `stable_improvement` é false. | `docs/phase4/LUA_RESULT.md` |
| análise Lua 5.4.9 `luac -p` / `-O3 -flto`, 2026-12-04 | Falhada num anfitrião novo (razão mediana 0.9023412865685713 contra 0.90). A falha fechada de `-O3` continua falhada. `stable_improvement` é false. | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| codecs x86 do README do aklomp/base64 0.5.3 | Atingiu a barra de 0.90 numa amostra (razão mediana 0.652379288319424). `bin/base64` cresceu de 35568 para 84720 bytes. `stable_improvement` é false. | `docs/phase4/BASE64_RESULT.md` |
| entradas zlib retidas | Registado como aprovação. Não é blind. | `targets/zlib/NON_BLIND.md`, `docs/evidence/held_out_check.json` |
| verificação do corpus publicado de Canterbury | Registado como aprovação. Não é blind. Os bytes gzip esperados não são guardados. | `targets/zlib/published_acceptance/` |
| aceitação enwik8 | Selado antes de correr os binários congelados. `blind` é true. | `docs/evidence/BLIND_ACCEPTANCE.md` |
| conjunto blind largo (ferramentas SQLite 3.54.1 Linux x64 e dados NIST STS 2.1.2) | Selado antes de correr esses candidatos. Os registos enwik8 não mudam. Canterbury permanece `blind` false. | `targets/zlib/blind_broad/` |
| encaminhamento de cinco políticas, 2026-11-17 | Não executado. `executed` false. `savings_percent` null. | `docs/a18/routing_comparison_2026-11-17.json` |
| encaminhamento de cinco políticas, 2026-11-28, ponto MiniMax da China | Executado: 20 tarefas zlib, uma execução por política, modelos M3.1-Flash e M3, sem T2. `executed` true. `savings_percent` null. Leia a nota ligada antes de citar um número. | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| variantes de encaminhamento de cinco políticas, registadas em 2026-12-04 | Executadas noutro anfitrião no checkout `3018173`. Preço de tabela combinado 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Leia a nota ligada antes de citar um número. | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/run_2026-12-04/` |
| encaminhamento de cinco políticas, execução MiniMax local paga preservada desde 2026-12-11 | Parcial. `executed` true. `completed` false. `guard_tripped` é `wall-clock deadline reached`. `wall_seconds` é 27473.58597946167. `savings_percent` null. `stable_improvement` false. A causa do excesso não está demonstrada. | `docs/a18/live/run_2026-12-11/harness_rerun.json`, `docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | Implementado. Desligado por omissão. Regista o tempo de wall, monotonic e boottime e copia um motivo de aborto do guarda para uma linha com reason vazio. Não volta a pontuar. Não foi enviado um pedido pago novo. | `src/raee_reverse/live_routing.py`, `tools/run_live_routing.py` |
| REA 6.9.0 | Comparação estática de uma amostra, não uma pontuação de suite. Uma execução de 2026-11-17 pontuou quatro pares e não é um ranking. | `docs/a18/REA_COMPARISON.md`, `docs/a18/REA_RUNTIME_2026-11-17.md` |
| nível de esforço padrão | Uma carga anterior continua a ser uma falha. Uma execução posterior passou os pisos declarados. | `docs/a19/standard_tier.json`, `docs/a19/standard_tier_v3.json` |
| nível de esforço alargado | Passou os pisos declarados em `docs/a19/EXTENDED_TIER_BUDGET.md`. As falhas anteriores do nível padrão continuam falhas. | `docs/a19/extended_tier.json` |
| paridade da lista de funções do Rizin, 2026-12-04 | Executado neste anfitrião. Não idêntico. `accepted_pass` é false. `savings_percent` é null. A falha fechada do radare2 continua falhada. | `docs/evidence/engine_parity_rizin.json` |

Não verificado, entre outros pontos listados em `docs/DELIVERY.md` e nas notas de encaminhamento ao vivo: se os pedidos que esgotaram o tempo na variante de teto maior foram faturados, e se o CNY de preço de tabela iguala a fatura real quando a chave é de plano ou de quota. As três execuções de variantes estão em `docs/a18/live/run_2026-12-04/`. `savings_percent` é null. Não se afirma um número de poupança. Não há modelo T2, por isso a política por tipo de tarefa não pôde servir as tarefas `explain`. Um corte anterior não tinha `rizin` no `PATH`. Em 2026-12-04 este anfitrião instalou o rizin 0.8.2 a partir do repositório oficial OBS e correu a comparação de motor de reserva já existente: `parity_executed` true, `identical` false, `accepted_pass` false, `savings_percent` null. `docs/evidence/engine_parity_rizin.json`.

## Onde está a evidência

- Entrega e estado em quatro vias: `docs/DELIVERY.md`.
- Como funciona o modelo de evidência: `docs/RAEE_IN_THIS_SYSTEM.md`.
- Pinos de alvos e notas de fase: `docs/phase0/`, `docs/phase2/`, `docs/phase4/`.
- Registos de medição congelados: `docs/evidence/`.
- Registos de REA e de encaminhamento: `docs/a18/`, com a execução MiniMax ao vivo em `docs/a18/live/`.
- Registos dos níveis de esforço: `docs/a19/`.
- Notas de CI alojada dos SHA registados: `docs/ci/`.
- Grafo de tarefas: `docs/tasks/graph.json`. Um agente escreveu esses estados. Um `SUCCEEDED` do escalonador não é `accepted_pass`.
- Verificações opcionais de isolamento, motor e compilador: `docs/optional/CHECKS.md`.
- Disposição: `src/raee_reverse/` (biblioteca e CLI), `tools/` (scripts de medição e de verificação), `tests/` (suite central), `targets/` (árvores pinadas e conjuntos de aceitação), `config/` (perfis de modelo e preços), `generated/` e `repro/` (linhas de base).

## O que foi executado

- Notas da Fase 0: `docs/phase0/`.
- `python3 -m pip install .` e `python3 -m pytest -q` nesta VM depois da alteração do livro: 57 passed in 6.49s.
- ELF sintético mais Ghidra 12.2 sem interface: `docs/phase2/DEV_SAMPLE.md`.
- Construção em sandbox do zlib 1.4 e superfícies seladas: `docs/phase2/ZLIB.md`. A aceitação não é blind.
- Linha de base compatível: `generated/zlib-baseline/`. Correspondeu às superfícies seladas. Cópia de reprodução: `repro/zlib-baseline/`.
- O candidato LTO falhou o objetivo de velocidade congelado: `docs/evidence/zlib_enhancement.json`. Esse objetivo continua falhado.
- Um objetivo crc32 distinto está em `docs/phase4/GOAL_CRC32.md`. A medição é `docs/evidence/zlib_crc32_goal.json`.
- A tentativa 2 do minigzip falhou a mesma barra de tempo de parede: `docs/phase4/ATTEMPT2_RESULT.md`. `stable_improvement` é false.
- A tentativa 3 do minigzip falhou-a outra vez: `docs/phase4/ATTEMPT3_RESULT.md`. Razão mediana de descompressão 0.9977490944434495. `stable_improvement` é false.
- Dois alvos reais posteriores, pinados antes de serem construídos: Lua 5.4.9 `luac -p` e aklomp/base64 0.5.3. Não são a amostra sintética de desenvolvimento. Notas: `docs/phase2/LUA.md` e `docs/phase2/BASE64.md`.
- O objetivo de análise Lua `-O3` falhou: razão mediana 0.9475223614074023 contra 0.90. `docs/phase4/LUA_RESULT.md`. `stable_improvement` é false.
- A tentativa 2 de análise Lua, congelada em `ac928b6c79deac755c7cf39422c88ec164752af9` antes da construção, falhou neste anfitrião: razão mediana 0.9023412865685713 contra 0.90. Correta. `stable_improvement` é false. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. A falha fechada de `-O3` continua falhada.
- O objetivo de codec x86 do base64 atingiu a barra de 0.90 numa amostra: razão mediana 0.652379288319424. `bin/base64` cresceu de 35568 para 84720 bytes. `docs/phase4/BASE64_RESULT.md`. `stable_improvement` é false.
- A tentativa 4 do minigzip mede inflate e deflate no processo, não o tempo de parede em sandbox: `docs/phase4/ATTEMPT4_RESULT.md`. Razão mediana de descompressão 1.1347656764517347. As falhas anteriores de tempo de parede continuam falhadas. `stable_improvement` é false.
- Comparação estática do REA 6.9.0: `docs/a18/REA_COMPARISON.md`. A tentativa de execução de 2026-11-15 não se tornou uma comparação. Uma execução de 2026-11-17 pontuou quatro pares e não é um ranking: `docs/a18/REA_RUNTIME_2026-11-17.md`.
- As cinco políticas de encaminhamento não foram executadas então. `docs/a18/routing_comparison_2026-11-17.json` tem `executed` false e `savings_percent` null.
- Atualização 2026-11-28: correu uma comparação ao vivo de cinco políticas contra o MiniMax (ponto da China, modelos M3.1-Flash e M3, sem T2) sobre 20 tarefas zlib, uma execução por política. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` tem `executed` true e `savings_percent` null. Leia `docs/a18/live/ROUTING_LIVE_2026-11-28.md` antes de citar um número. O registo de 2026-11-17 acima não muda.
- Atualização 2026-12-04: três seguimentos MiniMax rotulados foram congelados antes de qualquer pedido. `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`. Foram depois executados noutro anfitrião no checkout `3018173ddc9b03795d40bb255b12d438d53538f5` e registados em `docs/a18/live/run_2026-12-04/`. Preço de tabela combinado 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Leia `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` antes de citar um número.
- Atualização 2026-12-11: uma execução MiniMax local paga está preservada byte a byte em `docs/a18/live/run_2026-12-11/harness_rerun.json` (SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`). Parcial: `executed` true, `completed` false, `guard_tripped` `wall-clock deadline reached`, `wall_seconds` 27473.58597946167, prazo de 90 minutos, campo de preço de tabela 2.20747270 CNY, `unknown_cost_calls` 3. `savings_percent` null. `stable_improvement` false. A causa do excesso não está demonstrada. Decodificar um request id como marca temporal é apenas uma inferência. `docs/a18/live/run_2026-12-11/PARTIAL.md`. Este repositório não reenviou esse pedido. `--record-run-diagnostics` está implementado, desligado por omissão, e não foi usado nesse registo preservado. Não volta a pontuar.
- Nível de esforço padrão: a carga parada continua a ser uma falha em `docs/a19/standard_tier.json`. Uma execução posterior passou os pisos declarados: `docs/a19/standard_tier_v3.json`.
- As entradas zlib retidas estão em `targets/zlib/held_out/`. Não são blind. `targets/zlib/NON_BLIND.md` não muda.
- O corpus Canterbury em `targets/zlib/published_acceptance/` é uma verificação distinta. Não é blind. Os bytes gzip esperados não são guardados.
- A verificação enwik8 em `targets/zlib/blind_acceptance/` foi selada antes de correr os binários congelados. `blind` é true. Resultado: `docs/evidence/BLIND_ACCEPTANCE.md`. A licença MIT não cobre `enwik8.zip`.
- Um segundo conjunto blind está em `targets/zlib/blind_broad/`: as ferramentas SQLite 3.54.1 Linux x64 e os ficheiros de dados NIST STS 2.1.2. Foi selado antes de correr esses candidatos. Os registos enwik8 não mudam. O conjunto Canterbury permanece `blind` false. A licença MIT não cobre esses zip.
- O nível de esforço alargado passou os pisos declarados em `docs/a19/EXTENDED_TIER_BUDGET.md`. As falhas anteriores do nível padrão continuam falhas. Resultado: `docs/a19/extended_tier.json`.
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` escolheu `deterministic_tool` em T0. `accepted_pass` nesse resultado foi false. Id de registo `d5ead1c546af4d1398f43f7daf259908`.
- O isolamento de rede das execuções de alvos é sondado por esta ordem: `unshare -rn`, `bwrap --unshare-net` quando instalado, e depois um filtro seccomp que devolve EPERM de `socket()` salvo se o domínio for `AF_UNIX`. Neste anfitrião `unshare -n` ainda sai com `Operation not permitted`. `unshare -rn` foi confirmado: uma ligação de loopback teve êxito fora e falhou dentro com errno 101. `network_isolated` é true e `network_namespace` é true nessa execução. `bwrap` e seccomp não foram tentados depois dessa confirmação. Registo: `docs/evidence/network_isolation.json`.
- Motor de reserva: `r2pipe` 2.1.0 conduz `radare2` 5.5.0. `rizin` não estava no `PATH`. `apt-cache show rizin` informa que não há pacote. `angr` não foi instalado nem escolhido. O sha256 do `minigzip` reconstruído coincide com o binário Ghidra pinado. As listas de funções normalizadas não são idênticas: 7 nomes só na exportação Ghidra, 6 só no radare2, 162 desacordos de entrada em bruto, 0 correspondências de entrada em bruto. 132 desacordos de um só endereço são `0x100000` (1048576), a diferença entre os endereços Ghidra e os vaddr ELF. A entrada de programa do radare2 coincide com o cabeçalho ELF. Depois de subtrair essa constante, 132 endereços coincidem e restam 30 desacordos de entrada. `accepted_pass` é false. `docs/evidence/engine_parity_zlib.json`.
- Rizin, 2026-12-04: o Ubuntu 24.04.5 não tem pacote `rizin`. `rizin` 0.8.2-1 do repositório OBS oficial `home:RizinOrg` para `xUbuntu_24.04` foi instalado e correu (`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`). O radare2 não estava instalado, por isso o localizador existente escolheu o rizin através do r2pipe 2.1.0. O sha256 do `minigzip` reconstruído coincide com o binário Ghidra pinado. As listas normalizadas não são idênticas: 12 nomes só no Ghidra, 11 só no rizin, 157 desacordos de entrada em bruto, 0 correspondências. 127 desacordos de um só endereço são `0x100000` (1048576). A entrada de programa do rizin coincide com o cabeçalho ELF. Depois de subtrair essa constante, 127 endereços coincidem e restam 30 desacordos. `identical` permanece false. `accepted_pass` é false. `savings_percent` é null. O registo do radare2 não foi reetiquetado. `docs/evidence/engine_parity_rizin.json`.
- gcc 13.3.0 e clang 18.1.3 construíram o `minigzip` do zlib 1.4 com os CFLAGS pedidos `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN`. A saída padrão gzip foi idêntica para vazio, `abc`, `hello` e uma entrada de 4096 bytes. `identical` é true. `accepted_pass` é false. `docs/evidence/compiler_gzip_bytes.json`.
- Os três registos estão resumidos em `docs/optional/CHECKS.md`.

Estados das tarefas: `docs/tasks/graph.json`. Um agente escreveu-os. Um `SUCCEEDED` do escalonador não é `accepted_pass`.
