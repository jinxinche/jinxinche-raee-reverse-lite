# RAEE Reverse Lite (Einführung auf Deutsch)

Diese Datei ist eine Übersetzung der englischen Seite [README.md](README.md). Die englische Seite ist die Quelle. Diese Datei fügt keine Ergebnisse hinzu und macht aus einem unvollständigen Datensatz keinen abgeschlossenen. Der kurze chinesische Abschnitt mit der Überschrift „简述“ bleibt in `README.md`.

RAEE Reverse Lite ist ein lokales Nachweisbuch für einen kleinen Reverse-Engineering-Ablauf. Version 0.1.0 zeichnet Anforderungen, Artefakte, Beobachtungen, Behauptungen, Rücknahmen und den Aufgabenstand auf. Es implementiert zlib nicht neu. Ein Checkout dieses Werkzeugs beweist nicht, dass ein Ziel verbessert oder geprüft wurde. Ein beendeter Befehl ist keine geprüfte Behauptung.

Die Methodenreferenz ist [jinxinche/RAEE](https://github.com/jinxinche/RAEE), nur lesend. Dieses Repository ändert jenes nicht.

Dieser Baum enthält:

- Eine Python-CLI (`rrl` / `python3 -m raee_reverse`) und einen MCP-stdio-Server auf einem nur anhängenden Buch. `accepted_pass` ist ein abgeleitetes Tor, keine Vertrauenszahl. `ok: true` bedeutet, dass der Befehl endete.
- Eingefrorene Messungen an drei echten Zielen (zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3) und eine synthetische Entwicklungsprobe. Einige Ein-Proben-Grenzen wurden erreicht. Mehrere Geschwindigkeits- und Parse-Ziele wurden verfehlt und bleiben verfehlt.
- Abnahmeprüfungen, die Datensätze als blind oder not-blind kennzeichnen, einschließlich einer versiegelten enwik8-Menge und einer späteren versiegelten breiten Menge.
- Ein Modell-Routing-Harness mit fünf Strategien. Der Datensatz vom 2026-11-17 wurde nicht ausgeführt. Ein Live-Lauf vom 2026-11-28 gegen MiniMax (China-Endpunkt) wurde ausgeführt. `savings_percent` ist in beiden Datensätzen null. Lesen Sie `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, bevor Sie eine Zahl aus diesem Lauf zitieren. Drei gekennzeichnete Folgeläufe wurden später auf einem anderen Host ausgeführt und in `docs/a18/live/run_2026-12-04/` festgehalten. `savings_percent` ist null. `stable_improvement` bleibt false. Lesen Sie `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, bevor Sie eine Zahl zitieren. Ein späterer lokaler bezahlter MiniMax-Lauf ist bytegenau in `docs/a18/live/run_2026-12-11/harness_rerun.json` erhalten. Er ist teilweise: `executed` ist true, `completed` ist false, `guard_tripped` ist `wall-clock deadline reached`, `wall_seconds` ist 27473.58597946167. `savings_percent` ist null. `stable_improvement` ist false. Die Ursache dieser Überschreitung ist nicht erwiesen. Eine Request-Id als Zeitstempel zu lesen, ist nur eine Folgerung. Lesen Sie `docs/a18/live/run_2026-12-11/PARTIAL.md`. `--record-run-diagnostics` ist umgesetzt und standardmäßig aus. Es zeichnet die vergangene Zeit von wall, monotonic und boottime auf und kann einen Guard-Abbruchgrund auf eine Zeile kopieren, deren reason leer ist. Es bewertet nicht neu. Diese Änderung hat keine neue bezahlte Anfrage gesendet.
- Ein statischer Ein-Proben-Vergleich mit REA 6.9.0 in `docs/a18/REA_COMPARISON.md`. Dieser Vergleich ist keine Suite-Punktzahl.

Stand: 0.1.0, Entwicklungsstatus Alpha. Diese Ausgabe ist das Fundament von Phase 1, nicht die ganze Pipeline. Unterstütztes Python: von 3.11 bis ausschließlich 3.16. Die Kern-CI-Matrix ist Linux, Windows und macOS auf 3.11 und 3.15. Es gibt keine Laufzeitabhängigkeiten. Liefernotizen, einschließlich der Unterscheidung umgesetzt / ausgeführt / ungeprüft / nicht getan, stehen in `docs/DELIVERY.md`.

## Installation

Diese Befehle liefen auf dieser VM mit CPython 3.12.3:

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` druckte `raee-reverse-lite 0.1.0`.

Python-Bereich: von 3.11 bis ausschließlich 3.16. Die Kern-CI-Matrix ist Linux, Windows und macOS auf 3.11 und 3.15. Gehostete Ergebnisse gelten je Commit: `docs/ci/12735f05.md` ist ein Fehlschlag, und `docs/ci/0a74bed.md`, `docs/ci/c661219.md`, `docs/ci/746addd.md` und `docs/ci/dce3995.md` sind Erfolge für diese SHAs.

Es gibt keine Laufzeitabhängigkeiten. `pytest` ist ein Test-Extra (`pip install ".[dev]"`).

## Prüfung

Der gehostete Kernablauf installiert das Paket und führt aus:

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

Die festgeschriebene Sammeluntergrenze in `tests/COLLECTED_IDS.txt` beträgt 200 Tests. Frühere Notizen in dieser Datei und in `docs/DELIVERY.md` halten kleinere Untergrenzen jener älteren Bäume fest, darunter 164 und ein früherer Lauf mit 57 Tests. Diese Zählungen bleiben Aufzeichnungen jener Bäume.

## Minimale CLI

`ok: true` bedeutet, dass der Befehl endete. Es ist kein bestandener Nachweis. `rrl gate` endet nur dann mit 0, wenn `accepted_pass` dieser Behauptung true ist, sonst mit 2.

Dieser Ablauf lief mit `--root /tmp/rrl-readme`. Das Tor endete mit 2, weil die neue Behauptung keine Stütze hatte:

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` führt außerdem eine verknüpfte Beobachtung, ein bestehendes Tor und eine Rücknahme aus.

## Ergebnisse auf einen Blick

Diese Zahlen stehen bereits in diesem Repository. Es sind Ergebnisse eines Hosts, einer Probe oder eines Laufs, sofern der verlinkte Datensatz nichts anderes sagt. Ein Einsparungsprozentsatz wird nicht behauptet. `savings_percent` bleibt null.

| Bereich | Ergebnis in diesem Baum | Datensatz |
| --- | --- | --- |
| zlib LTO / geschlossenes minigzip-Wandzeit-Ziel | Verfehlt. Bleibt verfehlt. | `docs/evidence/zlib_enhancement.json` |
| zlib-crc32-PCLMULQDQ-Ziel | Auf einer Probe erreicht. `stable_improvement` ist false. | `docs/evidence/zlib_crc32_goal.json`, `docs/phase4/GOAL_CRC32.md` |
| minigzip-Versuche 2 und 3 (Sandkasten-Wandzeit) | Verfehlt. `stable_improvement` ist false. Diese Fehlschläge bleiben Fehlschläge. | `docs/phase4/ATTEMPT2_RESULT.md`, `docs/phase4/ATTEMPT3_RESULT.md` |
| minigzip-Versuch 4 (inflate/deflate im Prozess) | Verfehlt (Medianverhältnis der Dekompression 1.1347656764517347). Der Metric-Wechsel hat die früheren Wandzeit-Fehlschläge nicht zu Bestehen gemacht. `stable_improvement` ist false. | `docs/phase4/ATTEMPT4_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3`-Parse | Verfehlt (Medianverhältnis 0.9475223614074023 gegen 0.90). `stable_improvement` ist false. | `docs/phase4/LUA_RESULT.md` |
| Lua 5.4.9 `luac -p` / `-O3 -flto`-Parse, 2026-12-04 | Auf einem neuen Host verfehlt (Medianverhältnis 0.9023412865685713 gegen 0.90). Der geschlossene `-O3`-Fehlschlag bleibt verfehlt. `stable_improvement` ist false. | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| x86-Codecs aus dem README von aklomp/base64 0.5.3 | Die 0.90-Grenze auf einer Probe erreicht (Medianverhältnis 0.652379288319424). `bin/base64` wuchs von 35568 auf 84720 Bytes. `stable_improvement` ist false. | `docs/phase4/BASE64_RESULT.md` |
| zurückgehaltene zlib-Eingaben | Als bestanden aufgezeichnet. Nicht blind. | `targets/zlib/NON_BLIND.md`, `docs/evidence/held_out_check.json` |
| Prüfung des veröffentlichten Canterbury-Korpus | Als bestanden aufgezeichnet. Nicht blind. Erwartete gzip-Bytes werden nicht gespeichert. | `targets/zlib/published_acceptance/` |
| enwik8-Abnahme | Vor dem Lauf der eingefrorenen Binärdateien versiegelt. `blind` ist true. | `docs/evidence/BLIND_ACCEPTANCE.md` |
| Breite blind-Menge (SQLite 3.54.1 Linux-x64-Werkzeuge und NIST-STS-2.1.2-Daten) | Vor dem Lauf dieser Kandidaten versiegelt. Die enwik8-Datensätze sind unverändert. Canterbury bleibt `blind` false. | `targets/zlib/blind_broad/` |
| Fünf-Strategien-Routing, 2026-11-17 | Nicht ausgeführt. `executed` false. `savings_percent` null. | `docs/a18/routing_comparison_2026-11-17.json` |
| Fünf-Strategien-Routing, 2026-11-28, MiniMax-China-Endpunkt | Ausgeführt: 20 zlib-Aufgaben, ein Lauf je Strategie, Modelle M3.1-Flash und M3, kein T2. `executed` true. `savings_percent` null. Lesen Sie die verlinkte Notiz, bevor Sie eine Zahl zitieren. | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| Fünf-Strategien-Routing-Varianten, aufgezeichnet 2026-12-04 | Auf einem anderen Host beim Checkout `3018173` ausgeführt. Kombinierter Listenpreis 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Lesen Sie die verlinkte Notiz, bevor Sie eine Zahl zitieren. | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/run_2026-12-04/` |
| Fünf-Strategien-Routing, lokaler bezahlter MiniMax-Lauf, erhalten seit 2026-12-11 | Teilweise. `executed` true. `completed` false. `guard_tripped` ist `wall-clock deadline reached`. `wall_seconds` ist 27473.58597946167. `savings_percent` null. `stable_improvement` false. Die Ursache der Überschreitung ist nicht erwiesen. | `docs/a18/live/run_2026-12-11/harness_rerun.json`, `docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | Umgesetzt. Standardmäßig aus. Zeichnet wall-, monotonic- und boottime-Zeit auf und kopiert einen Guard-Abbruchgrund auf eine Zeile mit leerem reason. Bewertet nicht neu. Es wurde keine neue bezahlte Anfrage gesendet. | `src/raee_reverse/live_routing.py`, `tools/run_live_routing.py` |
| REA 6.9.0 | Statischer Ein-Proben-Vergleich, keine Suite-Punktzahl. Ein Lauf vom 2026-11-17 bewertete vier Paare und ist keine Rangfolge. | `docs/a18/REA_COMPARISON.md`, `docs/a18/REA_RUNTIME_2026-11-17.md` |
| Standard-Belastungsstufe | Eine frühere Last bleibt ein Fehlschlag. Ein späterer Lauf bestand die erklärten Untergrenzen. | `docs/a19/standard_tier.json`, `docs/a19/standard_tier_v3.json` |
| Erweiterte Belastungsstufe | Bestand die in `docs/a19/EXTENDED_TIER_BUDGET.md` erklärten Untergrenzen. Die früheren Fehlschläge der Standardstufe bleiben Fehlschläge. | `docs/a19/extended_tier.json` |
| Rizin-Funktionslisten-Parität, 2026-12-04 | Auf diesem Host ausgeführt. Nicht identisch. `accepted_pass` ist false. `savings_percent` ist null. Der geschlossene radare2-Fehlschlag bleibt verfehlt. | `docs/evidence/engine_parity_rizin.json` |

Ungeprüft, neben anderen Punkten in `docs/DELIVERY.md` und den Live-Routing-Notizen: ob die zeitüberschrittenen Anfragen der Variante mit höherer Ausgabeschranke abgerechnet wurden, und ob der Listenpreis in CNY der tatsächlichen Rechnung entspricht, wenn der Schlüssel ein Tarif- oder Kontingentschlüssel ist. Die drei Variantenläufe stehen in `docs/a18/live/run_2026-12-04/`. `savings_percent` ist null. Eine Einsparungszahl wird nicht behauptet. Es gibt kein T2-Modell, daher konnte die Strategie nach Aufgabentyp die `explain`-Aufgaben nicht bedienen. Ein früherer Schnitt hatte kein `rizin` auf `PATH`. Am 2026-12-04 installierte dieser Host rizin 0.8.2 aus dem offiziellen OBS-Repository und führte den vorhandenen Ersatzmaschinen-Vergleich aus: `parity_executed` true, `identical` false, `accepted_pass` false, `savings_percent` null. `docs/evidence/engine_parity_rizin.json`.

## Wo der Nachweis liegt

- Lieferung und Vier-Wege-Status: `docs/DELIVERY.md`.
- Wie das Nachweismodell arbeitet: `docs/RAEE_IN_THIS_SYSTEM.md`.
- Ziel-Pins und Phasennotizen: `docs/phase0/`, `docs/phase2/`, `docs/phase4/`.
- Eingefrorene Messdatensätze: `docs/evidence/`.
- REA- und Routing-Datensätze: `docs/a18/`, der Live-MiniMax-Lauf unter `docs/a18/live/`.
- Belastungsstufen-Datensätze: `docs/a19/`.
- Gehostete CI-Notizen zu festgehaltenen SHAs: `docs/ci/`.
- Aufgabengraph: `docs/tasks/graph.json`. Ein Agent schrieb diese Zustände. Ein `SUCCEEDED` des Planers ist nicht `accepted_pass`.
- Optionale Isolations-, Maschinen- und Compiler-Prüfungen: `docs/optional/CHECKS.md`.
- Aufbau: `src/raee_reverse/` (Bibliothek und CLI), `tools/` (Mess- und Prüfskripte), `tests/` (Kernsuite), `targets/` (gepinnte Bäume und Abnahmemengen), `config/` (Modellprofile und Preise), `generated/` und `repro/` (Baselines).

## Was ausgeführt wurde

- Phase-0-Notizen: `docs/phase0/`.
- `python3 -m pip install .` und `python3 -m pytest -q` auf dieser VM nach der Buchänderung: 57 passed in 6.49s.
- Synthetisches ELF plus kopfloses Ghidra 12.2: `docs/phase2/DEV_SAMPLE.md`.
- Sandkasten-Bau von zlib 1.4 und versiegelte Flächen: `docs/phase2/ZLIB.md`. Die Abnahme ist nicht blind.
- Kompatible Baseline: `generated/zlib-baseline/`. Sie entsprach den versiegelten Flächen. Reproduktionskopie: `repro/zlib-baseline/`.
- Der LTO-Kandidat verfehlte das eingefrorene Geschwindigkeitsziel: `docs/evidence/zlib_enhancement.json`. Dieses Ziel bleibt verfehlt.
- Ein anderes crc32-Ziel steht in `docs/phase4/GOAL_CRC32.md`. Seine Messung ist `docs/evidence/zlib_crc32_goal.json`.
- minigzip-Versuch 2 verfehlte dieselbe Wandzeit-Grenze: `docs/phase4/ATTEMPT2_RESULT.md`. `stable_improvement` ist false.
- minigzip-Versuch 3 verfehlte sie erneut: `docs/phase4/ATTEMPT3_RESULT.md`. Medianverhältnis der Dekompression 0.9977490944434495. `stable_improvement` ist false.
- Zwei spätere echte Ziele, vor dem Bau gepinnt: Lua 5.4.9 `luac -p` und aklomp/base64 0.5.3. Sie sind nicht die synthetische Entwicklungsprobe. Notizen: `docs/phase2/LUA.md` und `docs/phase2/BASE64.md`.
- Das Lua-`-O3`-Parse-Ziel wurde verfehlt: Medianverhältnis 0.9475223614074023 gegen 0.90. `docs/phase4/LUA_RESULT.md`. `stable_improvement` ist false.
- Lua-Parse-Versuch 2, vor dem Bau in `ac928b6c79deac755c7cf39422c88ec164752af9` eingefroren, wurde auf diesem Host verfehlt: Medianverhältnis 0.9023412865685713 gegen 0.90. Korrekt. `stable_improvement` ist false. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. Der geschlossene `-O3`-Fehlschlag bleibt verfehlt.
- Das base64-x86-Codec-Ziel erreichte seine 0.90-Grenze auf einer Probe: Medianverhältnis 0.652379288319424. `bin/base64` wuchs von 35568 auf 84720 Bytes. `docs/phase4/BASE64_RESULT.md`. `stable_improvement` ist false.
- minigzip-Versuch 4 misst inflate und deflate im Prozess, nicht die Sandkasten-Wandzeit: `docs/phase4/ATTEMPT4_RESULT.md`. Medianverhältnis der Dekompression 1.1347656764517347. Die früheren Wandzeit-Fehlschläge bleiben verfehlt. `stable_improvement` ist false.
- Statischer Vergleich REA 6.9.0: `docs/a18/REA_COMPARISON.md`. Der Laufzeitversuch vom 2026-11-15 wurde kein Vergleich. Ein Lauf vom 2026-11-17 bewertete vier Paare und ist keine Rangfolge: `docs/a18/REA_RUNTIME_2026-11-17.md`.
- Die fünf Routing-Strategien wurden damals nicht ausgeführt. `docs/a18/routing_comparison_2026-11-17.json` hat `executed` false und `savings_percent` null.
- Aktualisierung 2026-11-28: ein Live-Vergleich mit fünf Strategien gegen MiniMax (China-Endpunkt, Modelle M3.1-Flash und M3, kein T2) über 20 zlib-Aufgaben, ein Lauf je Strategie. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` hat `executed` true und `savings_percent` null. Lesen Sie `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, bevor Sie eine Zahl zitieren. Der Datensatz vom 2026-11-17 oben ist unverändert.
- Aktualisierung 2026-12-04: drei gekennzeichnete MiniMax-Folgen wurden vor jeder Anfrage eingefroren. `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`. Sie wurden später auf einem anderen Host beim Checkout `3018173ddc9b03795d40bb255b12d438d53538f5` ausgeführt und in `docs/a18/live/run_2026-12-04/` festgehalten. Kombinierter Listenpreis 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Lesen Sie `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, bevor Sie eine Zahl zitieren.
- Aktualisierung 2026-12-11: ein lokaler bezahlter MiniMax-Lauf ist bytegenau in `docs/a18/live/run_2026-12-11/harness_rerun.json` erhalten (SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`). Teilweise: `executed` true, `completed` false, `guard_tripped` `wall-clock deadline reached`, `wall_seconds` 27473.58597946167, Frist 90 Minuten, Listenpreisfeld 2.20747270 CNY, `unknown_cost_calls` 3. `savings_percent` null. `stable_improvement` false. Die Ursache der Überschreitung ist nicht erwiesen. Eine Request-Id als Zeitstempel zu lesen, ist nur eine Folgerung. `docs/a18/live/run_2026-12-11/PARTIAL.md`. Dieses Repository hat diese Anfrage nicht erneut gesendet. `--record-run-diagnostics` ist umgesetzt, standardmäßig aus und wurde auf diesem erhaltenen Datensatz nicht benutzt. Es bewertet nicht neu.
- Standard-Belastungsstufe: die gestoppte Last bleibt ein Fehlschlag in `docs/a19/standard_tier.json`. Ein späterer Lauf bestand die erklärten Untergrenzen: `docs/a19/standard_tier_v3.json`.
- Zurückgehaltene zlib-Eingaben liegen in `targets/zlib/held_out/`. Sie sind nicht blind. `targets/zlib/NON_BLIND.md` ist unverändert.
- Der Canterbury-Korpus unter `targets/zlib/published_acceptance/` ist eine eigene Prüfung. Er ist nicht blind. Erwartete gzip-Bytes werden nicht gespeichert.
- Die enwik8-Prüfung unter `targets/zlib/blind_acceptance/` wurde vor dem Lauf der eingefrorenen Binärdateien versiegelt. `blind` ist true. Ergebnis: `docs/evidence/BLIND_ACCEPTANCE.md`. Die MIT-Lizenz deckt `enwik8.zip` nicht.
- Eine zweite blind-Menge liegt unter `targets/zlib/blind_broad/`: die SQLite-3.54.1-Linux-x64-Werkzeuge und die NIST-STS-2.1.2-Datendateien. Sie wurde vor dem Lauf dieser Kandidaten versiegelt. Die enwik8-Datensätze sind unverändert. Die Canterbury-Menge bleibt `blind` false. Die MIT-Lizenz deckt diese Zip-Dateien nicht.
- Die erweiterte Belastungsstufe bestand die in `docs/a19/EXTENDED_TIER_BUDGET.md` erklärten Untergrenzen. Die früheren Fehlschläge der Standardstufe bleiben Fehlschläge. Ergebnis: `docs/a19/extended_tier.json`.
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` wählte `deterministic_tool` auf T0. `accepted_pass` in diesem Ergebnis war false. Datensatz-Id `d5ead1c546af4d1398f43f7daf259908`.
- Die Netzisolation von Zielläufen wird in dieser Reihenfolge geprüft: `unshare -rn`, `bwrap --unshare-net` falls installiert, dann ein seccomp-Filter, der von `socket()` EPERM liefert, außer die Domäne ist `AF_UNIX`. Auf diesem Host endet `unshare -n` weiterhin mit `Operation not permitted`. `unshare -rn` wurde bestätigt: eine Loopback-Verbindung gelang außerhalb und scheiterte innerhalb mit errno 101. `network_isolated` ist true und `network_namespace` ist true für diesen Lauf. `bwrap` und seccomp wurden nach dieser Bestätigung nicht versucht. Datensatz: `docs/evidence/network_isolation.json`.
- Ersatzmaschine: `r2pipe` 2.1.0 steuert `radare2` 5.5.0. `rizin` war nicht auf `PATH`. `apt-cache show rizin` meldet kein Paket. `angr` wurde nicht installiert und nicht gewählt. Der sha256 des neu gebauten `minigzip` stimmt mit der gepinnten Ghidra-Binärdatei überein. Normalisierte Funktionslisten sind nicht identisch: 7 Namen nur im Ghidra-Export, 6 nur in radare2, 162 rohe Eintrittsabweichungen, 0 rohe Eintrittsübereinstimmungen. 132 Abweichungen einer einzelnen Adresse sind `0x100000` (1048576), der Abstand zwischen Ghidra-Adressen und ELF-vaddrs. Der Programmeintritt von radare2 stimmt mit dem ELF-Kopf überein. Nach Abzug dieser Konstanten stimmen 132 Adressen überein, und 30 Eintrittsabweichungen bleiben. `accepted_pass` ist false. `docs/evidence/engine_parity_zlib.json`.
- Rizin, 2026-12-04: Ubuntu 24.04.5 hat kein `rizin`-Paket. `rizin` 0.8.2-1 aus dem offiziellen OBS-Repository `home:RizinOrg` für `xUbuntu_24.04` wurde installiert und ausgeführt (`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`). radare2 war nicht installiert, daher wählte der vorhandene Locator rizin über r2pipe 2.1.0. Der sha256 des neu gebauten `minigzip` stimmt mit der gepinnten Ghidra-Binärdatei überein. Normalisierte Listen sind nicht identisch: 12 Namen nur in Ghidra, 11 nur in rizin, 157 rohe Eintrittsabweichungen, 0 Übereinstimmungen. 127 Abweichungen einer einzelnen Adresse sind `0x100000` (1048576). Der Programmeintritt von rizin stimmt mit dem ELF-Kopf überein. Nach Abzug dieser Konstanten stimmen 127 Adressen überein, und 30 Abweichungen bleiben. `identical` bleibt false. `accepted_pass` ist false. `savings_percent` ist null. Der radare2-Datensatz wurde nicht umetikettiert. `docs/evidence/engine_parity_rizin.json`.
- gcc 13.3.0 und clang 18.1.3 bauten zlib-1.4-`minigzip` mit den angeforderten CFLAGS `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN`. Die gzip-Standardausgabe war für leer, `abc`, `hello` und eine 4096-Byte-Eingabe identisch. `identical` ist true. `accepted_pass` ist false. `docs/evidence/compiler_gzip_bytes.json`.
- Die drei Datensätze sind in `docs/optional/CHECKS.md` zusammengefasst.

Aufgabenstände: `docs/tasks/graph.json`. Ein Agent schrieb sie. Ein `SUCCEEDED` des Planers ist nicht `accepted_pass`.
