# RAEE Reverse Lite (introduction en français)

Ce fichier est une traduction de la page anglaise [README.md](README.md). La page anglaise est la source. Ce fichier n'ajoute aucun résultat et ne transforme pas un enregistrement incomplet en enregistrement complet. La courte section chinoise intitulée « 简述 » reste dans `README.md`.

RAEE Reverse Lite est un registre local de preuves pour un petit flux de rétro-ingénierie. La version 0.1.0 enregistre des exigences, des artefacts, des observations, des affirmations, des rétractations et l'état des tâches. Il ne réimplémente pas zlib. Un checkout de cet outil ne prouve pas qu'une cible a été améliorée ou vérifiée. Une commande terminée n'est pas une affirmation vérifiée.

La référence de méthode est [jinxinche/RAEE](https://github.com/jinxinche/RAEE), en lecture seule. Ce dépôt ne modifie pas celui-là.

Cet arbre contient :

- Une CLI Python (`rrl` / `python3 -m raee_reverse`) et un serveur MCP stdio sur un registre en ajout seul. `accepted_pass` est une porte dérivée, pas un score de confiance. `ok: true` signifie que la commande s'est terminée.
- Des mesures figées sur trois cibles réelles (zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3) et un échantillon synthétique de développement. Certaines barres d'un seul échantillon ont été atteintes. Plusieurs objectifs de vitesse et d'analyse ont été manqués et restent manqués.
- Des contrôles d'acceptation qui étiquettent les enregistrements blind ou not-blind, dont un ensemble enwik8 scellé et un ensemble large scellé plus tard.
- Un harnais de routage de modèles à cinq politiques. L'enregistrement du 2026-11-17 n'a pas été exécuté. Une exécution en direct du 2026-11-28 contre MiniMax (point chinois) a été exécutée. `savings_percent` est null dans les deux enregistrements. Lisez `docs/a18/live/ROUTING_LIVE_2026-11-28.md` avant de citer un chiffre de cette exécution. Trois suites étiquetées ont ensuite été exécutées sur un autre hôte et enregistrées dans `docs/a18/live/run_2026-12-04/`. `savings_percent` est null. `stable_improvement` reste false. Lisez `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` avant de citer un chiffre. Une exécution locale payante plus tardive de MiniMax est conservée octet pour octet dans `docs/a18/live/run_2026-12-11/harness_rerun.json`. Elle est partielle : `executed` est true, `completed` est false, `guard_tripped` est `wall-clock deadline reached`, `wall_seconds` est 27473.58597946167. `savings_percent` est null. `stable_improvement` est false. La cause de ce dépassement n'est pas démontrée. Décoder un request id comme horodatage n'est qu'une inférence. Lisez `docs/a18/live/run_2026-12-11/PARTIAL.md`. `--record-run-diagnostics` est implémenté et désactivé par défaut. Il enregistre le temps écoulé wall, monotonic et boottime, et peut copier un motif d'abandon du garde sur une ligne dont reason est vide. Il ne rescore pas. Ce changement n'a pas envoyé de nouvelle requête payante.
- Une comparaison statique d'un échantillon avec REA 6.9.0 dans `docs/a18/REA_COMPARISON.md`. Cette comparaison n'est pas un score de suite.

État : 0.1.0, statut de développement Alpha. Cette livraison est le socle de la phase 1, pas le flux complet. Python pris en charge : de 3.11 jusqu'à 3.16 non compris. La matrice CI centrale est Linux, Windows et macOS sur 3.11 et 3.15. Il n'y a pas de dépendances d'exécution. Les notes de livraison, avec les distinctions implémenté / exécuté / non vérifié / non fait, sont dans `docs/DELIVERY.md`.

## Installation

Ces commandes ont été exécutées sur cette VM avec CPython 3.12.3 :

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` a affiché `raee-reverse-lite 0.1.0`.

Plage Python : de 3.11 jusqu'à 3.16 non compris. La matrice CI centrale est Linux, Windows et macOS sur 3.11 et 3.15. Les résultats hébergés sont par commit : `docs/ci/12735f05.md` est un échec, et `docs/ci/0a74bed.md`, `docs/ci/c661219.md`, `docs/ci/746addd.md` et `docs/ci/dce3995.md` sont des succès pour ces SHA.

Il n'y a pas de dépendances d'exécution. `pytest` est un extra de test (`pip install ".[dev]"`).

## Vérification

Le flux central hébergé installe le paquet et exécute :

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

Le plancher de collecte engagé dans `tests/COLLECTED_IDS.txt` est de 200 tests. Des notes plus anciennes de ce fichier et de `docs/DELIVERY.md` enregistrent des planchers plus petits pour ces arbres plus anciens, dont 164 et une exécution antérieure de 57 tests. Ces comptes restent les enregistrements de ces arbres.

## CLI minimale

`ok: true` signifie que la commande s'est terminée. Ce n'est pas une vérification réussie. `rrl gate` sort avec 0 seulement lorsque `accepted_pass` de cette affirmation est true, et sort avec 2 sinon.

Ce flux a été exécuté avec `--root /tmp/rrl-readme`. La porte est sortie avec 2 parce que la nouvelle affirmation n'avait pas de soutien :

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` exécute aussi une observation liée, une porte qui passe et une rétractation.

## Résultats en un coup d'œil

Ces chiffres sont déjà dans ce dépôt. Ce sont des résultats d'un hôte, d'un échantillon ou d'une exécution, sauf si l'enregistrement lié dit autre chose. Aucun pourcentage d'économie n'est affirmé. `savings_percent` reste null.

| Domaine | Résultat dans cet arbre | Enregistrement |
| --- | --- | --- |
| zlib LTO / objectif fermé de temps mur de minigzip | Manqué. Reste manqué. | `docs/evidence/zlib_enhancement.json` |
| objectif crc32 PCLMULQDQ de zlib | Atteint sur un échantillon. `stable_improvement` est false. | `docs/evidence/zlib_crc32_goal.json`, `docs/phase4/GOAL_CRC32.md` |
| tentatives 2 et 3 de minigzip (temps mur en bac à sable) | Manquées. `stable_improvement` est false. Ces échecs restent des échecs. | `docs/phase4/ATTEMPT2_RESULT.md`, `docs/phase4/ATTEMPT3_RESULT.md` |
| tentative 4 de minigzip (inflate/deflate dans le processus) | Manquée (rapport médian de décompression 1.1347656764517347). Changer la métrique n'a pas transformé les échecs antérieurs de temps mur en réussites. `stable_improvement` est false. | `docs/phase4/ATTEMPT4_RESULT.md` |
| analyse Lua 5.4.9 `luac -p` / `-O3` | Manquée (rapport médian 0.9475223614074023 contre 0.90). `stable_improvement` est false. | `docs/phase4/LUA_RESULT.md` |
| analyse Lua 5.4.9 `luac -p` / `-O3 -flto`, 2026-12-04 | Manquée sur un nouvel hôte (rapport médian 0.9023412865685713 contre 0.90). L'échec fermé de `-O3` reste manqué. `stable_improvement` est false. | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| codecs x86 du README d'aklomp/base64 0.5.3 | A atteint la barre de 0.90 sur un échantillon (rapport médian 0.652379288319424). `bin/base64` est passé de 35568 à 84720 octets. `stable_improvement` est false. | `docs/phase4/BASE64_RESULT.md` |
| entrées zlib tenues à l'écart | Enregistré comme réussite. Pas blind. | `targets/zlib/NON_BLIND.md`, `docs/evidence/held_out_check.json` |
| contrôle du corpus publié de Canterbury | Enregistré comme réussite. Pas blind. Les octets gzip attendus ne sont pas stockés. | `targets/zlib/published_acceptance/` |
| acceptation enwik8 | Scellé avant l'exécution des binaires figés. `blind` est true. | `docs/evidence/BLIND_ACCEPTANCE.md` |
| ensemble blind large (outils SQLite 3.54.1 Linux x64 et données NIST STS 2.1.2) | Scellé avant l'exécution de ces candidats. Les enregistrements enwik8 sont inchangés. Canterbury reste `blind` false. | `targets/zlib/blind_broad/` |
| routage à cinq politiques, 2026-11-17 | Non exécuté. `executed` false. `savings_percent` null. | `docs/a18/routing_comparison_2026-11-17.json` |
| routage à cinq politiques, 2026-11-28, point MiniMax Chine | Exécuté : 20 tâches zlib, une exécution par politique, modèles M3.1-Flash et M3, pas de T2. `executed` true. `savings_percent` null. Lisez la note liée avant de citer un chiffre. | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| variantes de routage à cinq politiques, enregistrées en 2026-12-04 | Exécutées sur un autre hôte au checkout `3018173`. Prix catalogue combiné 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Lisez la note liée avant de citer un chiffre. | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/run_2026-12-04/` |
| routage à cinq politiques, exécution MiniMax locale payante conservée depuis 2026-12-11 | Partielle. `executed` true. `completed` false. `guard_tripped` est `wall-clock deadline reached`. `wall_seconds` est 27473.58597946167. `savings_percent` null. `stable_improvement` false. La cause du dépassement n'est pas démontrée. | `docs/a18/live/run_2026-12-11/harness_rerun.json`, `docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | Implémenté. Désactivé par défaut. Enregistre le temps wall, monotonic et boottime, et copie un motif d'abandon du garde sur une ligne au reason vide. Ne rescore pas. Aucune nouvelle requête payante n'a été envoyée. | `src/raee_reverse/live_routing.py`, `tools/run_live_routing.py` |
| REA 6.9.0 | Comparaison statique d'un échantillon, pas un score de suite. Une exécution du 2026-11-17 a noté quatre paires et n'est pas un classement. | `docs/a18/REA_COMPARISON.md`, `docs/a18/REA_RUNTIME_2026-11-17.md` |
| palier de charge standard | Une charge antérieure reste un échec. Une exécution ultérieure a passé les planchers déclarés. | `docs/a19/standard_tier.json`, `docs/a19/standard_tier_v3.json` |
| palier de charge étendu | A passé les planchers déclarés dans `docs/a19/EXTENDED_TIER_BUDGET.md`. Les échecs antérieurs du palier standard restent des échecs. | `docs/a19/extended_tier.json` |
| parité de la liste de fonctions Rizin, 2026-12-04 | Exécuté sur cet hôte. Pas identique. `accepted_pass` est false. `savings_percent` est null. L'échec fermé de radare2 reste manqué. | `docs/evidence/engine_parity_rizin.json` |

Non vérifié, parmi d'autres points listés dans `docs/DELIVERY.md` et les notes de routage en direct : si les requêtes en dépassement de temps de la variante au plafond plus grand ont été facturées, et si le CNY de prix catalogue égale la facture réelle lorsque la clé est une clé de forfait ou de quota. Les trois exécutions de variantes sont dans `docs/a18/live/run_2026-12-04/`. `savings_percent` est null. Aucun chiffre d'économie n'est affirmé. Il n'y a pas de modèle T2, donc la politique par type de tâche n'a pas pu servir les tâches `explain`. Une tranche antérieure n'avait pas `rizin` sur `PATH`. Le 2026-12-04 cet hôte a installé rizin 0.8.2 depuis le dépôt OBS officiel et a exécuté la comparaison de moteur de secours déjà présente : `parity_executed` true, `identical` false, `accepted_pass` false, `savings_percent` null. `docs/evidence/engine_parity_rizin.json`.

## Où se trouve la preuve

- Livraison et statut en quatre voies : `docs/DELIVERY.md`.
- Fonctionnement du modèle de preuve : `docs/RAEE_IN_THIS_SYSTEM.md`.
- Épingles de cibles et notes de phase : `docs/phase0/`, `docs/phase2/`, `docs/phase4/`.
- Enregistrements de mesure figés : `docs/evidence/`.
- Enregistrements REA et de routage : `docs/a18/`, avec l'exécution MiniMax en direct sous `docs/a18/live/`.
- Enregistrements des paliers de charge : `docs/a19/`.
- Notes de CI hébergée pour les SHA enregistrés : `docs/ci/`.
- Graphe de tâches : `docs/tasks/graph.json`. Un agent a écrit ces états. Un `SUCCEEDED` de l'ordonnanceur n'est pas `accepted_pass`.
- Contrôles facultatifs d'isolement, de moteur et de compilateur : `docs/optional/CHECKS.md`.
- Disposition : `src/raee_reverse/` (bibliothèque et CLI), `tools/` (scripts de mesure et de contrôle), `tests/` (suite centrale), `targets/` (arbres épinglés et ensembles d'acceptation), `config/` (profils de modèle et prix), `generated/` et `repro/` (lignes de base).

## Ce qui a été exécuté

- Notes de la phase 0 : `docs/phase0/`.
- `python3 -m pip install .` et `python3 -m pytest -q` sur cette VM après le changement du registre : 57 passed in 6.49s.
- ELF synthétique plus Ghidra 12.2 sans interface : `docs/phase2/DEV_SAMPLE.md`.
- Construction en bac à sable de zlib 1.4 et surfaces scellées : `docs/phase2/ZLIB.md`. L'acceptation n'est pas blind.
- Ligne de base compatible : `generated/zlib-baseline/`. Elle a correspondu aux surfaces scellées. Copie de reproduction : `repro/zlib-baseline/`.
- Le candidat LTO a manqué l'objectif de vitesse figé : `docs/evidence/zlib_enhancement.json`. Cet objectif reste manqué.
- Un objectif crc32 distinct est dans `docs/phase4/GOAL_CRC32.md`. Sa mesure est `docs/evidence/zlib_crc32_goal.json`.
- La tentative 2 de minigzip a manqué la même barre de temps mur : `docs/phase4/ATTEMPT2_RESULT.md`. `stable_improvement` est false.
- La tentative 3 de minigzip l'a encore manquée : `docs/phase4/ATTEMPT3_RESULT.md`. Rapport médian de décompression 0.9977490944434495. `stable_improvement` est false.
- Deux cibles réelles plus tardives, épinglées avant leur construction : Lua 5.4.9 `luac -p` et aklomp/base64 0.5.3. Ce ne sont pas l'échantillon synthétique de développement. Notes : `docs/phase2/LUA.md` et `docs/phase2/BASE64.md`.
- L'objectif d'analyse Lua `-O3` a été manqué : rapport médian 0.9475223614074023 contre 0.90. `docs/phase4/LUA_RESULT.md`. `stable_improvement` est false.
- La tentative 2 d'analyse Lua, figée dans `ac928b6c79deac755c7cf39422c88ec164752af9` avant la construction, a été manquée sur cet hôte : rapport médian 0.9023412865685713 contre 0.90. Correct. `stable_improvement` est false. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. L'échec fermé de `-O3` reste manqué.
- L'objectif de codec x86 de base64 a atteint sa barre de 0.90 sur un échantillon : rapport médian 0.652379288319424. `bin/base64` est passé de 35568 à 84720 octets. `docs/phase4/BASE64_RESULT.md`. `stable_improvement` est false.
- La tentative 4 de minigzip chronomètre inflate et deflate dans le processus, pas le temps mur en bac à sable : `docs/phase4/ATTEMPT4_RESULT.md`. Rapport médian de décompression 1.1347656764517347. Les échecs antérieurs de temps mur restent manqués. `stable_improvement` est false.
- Comparaison statique REA 6.9.0 : `docs/a18/REA_COMPARISON.md`. La tentative d'exécution du 2026-11-15 n'est pas devenue une comparaison. Une exécution du 2026-11-17 a noté quatre paires et n'est pas un classement : `docs/a18/REA_RUNTIME_2026-11-17.md`.
- Les cinq politiques de routage n'ont pas été exécutées alors. `docs/a18/routing_comparison_2026-11-17.json` a `executed` false et `savings_percent` null.
- Mise à jour 2026-11-28 : une comparaison en direct à cinq politiques a été exécutée contre MiniMax (point chinois, modèles M3.1-Flash et M3, pas de T2) sur 20 tâches zlib, une exécution par politique. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` a `executed` true et `savings_percent` null. Lisez `docs/a18/live/ROUTING_LIVE_2026-11-28.md` avant de citer un chiffre. L'enregistrement du 2026-11-17 ci-dessus est inchangé.
- Mise à jour 2026-12-04 : trois suites MiniMax étiquetées ont été figées avant toute requête. `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`. Elles ont ensuite été exécutées sur un autre hôte au checkout `3018173ddc9b03795d40bb255b12d438d53538f5` et enregistrées dans `docs/a18/live/run_2026-12-04/`. Prix catalogue combiné 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Lisez `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` avant de citer un chiffre.
- Mise à jour 2026-12-11 : une exécution MiniMax locale payante est conservée octet pour octet dans `docs/a18/live/run_2026-12-11/harness_rerun.json` (SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`). Partielle : `executed` true, `completed` false, `guard_tripped` `wall-clock deadline reached`, `wall_seconds` 27473.58597946167, délai de 90 minutes, champ de prix catalogue 2.20747270 CNY, `unknown_cost_calls` 3. `savings_percent` null. `stable_improvement` false. La cause du dépassement n'est pas démontrée. Décoder un request id comme horodatage n'est qu'une inférence. `docs/a18/live/run_2026-12-11/PARTIAL.md`. Ce dépôt n'a pas renvoyé cette requête. `--record-run-diagnostics` est implémenté, désactivé par défaut, et n'a pas été utilisé sur cet enregistrement conservé. Il ne rescore pas.
- Palier de charge standard : la charge arrêtée reste un échec dans `docs/a19/standard_tier.json`. Une exécution ultérieure a passé les planchers déclarés : `docs/a19/standard_tier_v3.json`.
- Les entrées zlib tenues à l'écart sont dans `targets/zlib/held_out/`. Elles ne sont pas blind. `targets/zlib/NON_BLIND.md` est inchangé.
- Le corpus Canterbury sous `targets/zlib/published_acceptance/` est un contrôle distinct. Il n'est pas blind. Les octets gzip attendus ne sont pas stockés.
- Le contrôle enwik8 sous `targets/zlib/blind_acceptance/` a été scellé avant l'exécution des binaires figés. `blind` est true. Résultat : `docs/evidence/BLIND_ACCEPTANCE.md`. La licence MIT ne couvre pas `enwik8.zip`.
- Un second ensemble blind est sous `targets/zlib/blind_broad/` : les outils SQLite 3.54.1 Linux x64 et les fichiers de données NIST STS 2.1.2. Il a été scellé avant l'exécution de ces candidats. Les enregistrements enwik8 sont inchangés. L'ensemble Canterbury reste `blind` false. La licence MIT ne couvre pas ces zip.
- Le palier de charge étendu a passé les planchers déclarés dans `docs/a19/EXTENDED_TIER_BUDGET.md`. Les échecs antérieurs du palier standard restent des échecs. Résultat : `docs/a19/extended_tier.json`.
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` a choisi `deterministic_tool` en T0. `accepted_pass` dans ce résultat était false. Identifiant d'enregistrement `d5ead1c546af4d1398f43f7daf259908`.
- L'isolement réseau des exécutions de cibles est sondé dans cet ordre : `unshare -rn`, `bwrap --unshare-net` s'il est installé, puis un filtre seccomp qui renvoie EPERM depuis `socket()` sauf si le domaine est `AF_UNIX`. Sur cet hôte `unshare -n` sort encore avec `Operation not permitted`. `unshare -rn` a été confirmé : une connexion loopback a réussi à l'extérieur et a échoué à l'intérieur avec errno 101. `network_isolated` est true et `network_namespace` est true pour cette exécution. `bwrap` et seccomp n'ont pas été essayés après cette confirmation. Enregistrement : `docs/evidence/network_isolation.json`.
- Moteur de secours : `r2pipe` 2.1.0 pilote `radare2` 5.5.0. `rizin` n'était pas sur `PATH`. `apt-cache show rizin` signale l'absence de paquet. `angr` n'a pas été installé et n'a pas été choisi. Le sha256 de `minigzip` reconstruit correspond au binaire Ghidra épinglé. Les listes de fonctions normalisées ne sont pas identiques : 7 noms seulement dans l'export Ghidra, 6 seulement dans radare2, 162 désaccords d'entrée bruts, 0 correspondances d'entrée brutes. 132 désaccords d'une seule adresse valent `0x100000` (1048576), l'écart entre les adresses Ghidra et les vaddr ELF. L'entrée de programme de radare2 correspond à l'en-tête ELF. Après soustraction de cette constante, 132 adresses correspondent et 30 désaccords d'entrée restent. `accepted_pass` est false. `docs/evidence/engine_parity_zlib.json`.
- Rizin, 2026-12-04 : Ubuntu 24.04.5 n'a pas de paquet `rizin`. `rizin` 0.8.2-1 du dépôt OBS officiel `home:RizinOrg` pour `xUbuntu_24.04` a été installé et exécuté (`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`). radare2 n'était pas installé, donc le localisateur existant a choisi rizin via r2pipe 2.1.0. Le sha256 de `minigzip` reconstruit correspond au binaire Ghidra épinglé. Les listes normalisées ne sont pas identiques : 12 noms seulement dans Ghidra, 11 seulement dans rizin, 157 désaccords d'entrée bruts, 0 correspondances. 127 désaccords d'une seule adresse valent `0x100000` (1048576). L'entrée de programme de rizin correspond à l'en-tête ELF. Après soustraction de cette constante, 127 adresses correspondent et 30 désaccords restent. `identical` reste false. `accepted_pass` est false. `savings_percent` est null. L'enregistrement radare2 n'a pas été réétiqueté. `docs/evidence/engine_parity_rizin.json`.
- gcc 13.3.0 et clang 18.1.3 ont construit `minigzip` de zlib 1.4 avec les CFLAGS demandés `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN`. La sortie standard gzip était identique pour vide, `abc`, `hello` et une entrée de 4096 octets. `identical` est true. `accepted_pass` est false. `docs/evidence/compiler_gzip_bytes.json`.
- Les trois enregistrements sont résumés dans `docs/optional/CHECKS.md`.

États des tâches : `docs/tasks/graph.json`. Un agent les a écrits. Un `SUCCEEDED` de l'ordonnanceur n'est pas `accepted_pass`.
