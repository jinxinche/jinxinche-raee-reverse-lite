# RAEE Reverse Lite (introducción en español)

Este archivo es una traducción de la página en inglés [README.md](README.md). La página en inglés es la fuente. Este archivo no añade resultados y no convierte un registro incompleto en uno completo. La sección corta en chino titulada «简述» permanece en `README.md`.

RAEE Reverse Lite es un libro de evidencia local para un flujo pequeño de ingeniería inversa. La versión 0.1.0 registra requisitos, artefactos, observaciones, afirmaciones, retractaciones y el estado de las tareas. No reimplementa zlib. Un checkout de esta herramienta no prueba que un objetivo se haya mejorado o verificado. Un comando terminado no es una afirmación verificada.

La referencia del método es [jinxinche/RAEE](https://github.com/jinxinche/RAEE), de solo lectura. Este repositorio no modifica aquel.

Este árbol incluye:

- Una CLI de Python (`rrl` / `python3 -m raee_reverse`) y un servidor MCP por stdio sobre un libro de solo anexión. `accepted_pass` es una compuerta derivada, no una puntuación de confianza. `ok: true` significa que el comando terminó.
- Mediciones congeladas de tres objetivos reales (zlib 1.4, Lua 5.4.9, aklomp/base64 0.5.3) y una muestra sintética de desarrollo. Algunas barras de una sola muestra se cumplieron. Varios objetivos de velocidad y de análisis no se cumplieron y siguen sin cumplirse.
- Comprobaciones de aceptación que etiquetan los registros como blind o not-blind, incluido un conjunto enwik8 sellado y un conjunto amplio sellado posterior.
- Un arnés de enrutamiento de modelos con cinco políticas. El registro de 2026-11-17 no se ejecutó. Una ejecución en vivo del 2026-11-28 contra MiniMax (punto de China) sí se ejecutó. `savings_percent` es null en ambos registros. Lea `docs/a18/live/ROUTING_LIVE_2026-11-28.md` antes de citar cualquier cifra de esa ejecución. Tres seguimientos etiquetados se ejecutaron después en otro host y quedaron en `docs/a18/live/run_2026-12-04/`. `savings_percent` es null. `stable_improvement` permanece false. Lea `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` antes de citar cualquier cifra. Una ejecución local de pago posterior contra MiniMax se conserva byte a byte en `docs/a18/live/run_2026-12-11/harness_rerun.json`. Es parcial: `executed` es true, `completed` es false, `guard_tripped` es `wall-clock deadline reached`, `wall_seconds` es 27473.58597946167. `savings_percent` es null. `stable_improvement` es false. La causa de ese exceso no está demostrada. Decodificar un request id como marca de tiempo es solo una inferencia. Lea `docs/a18/live/run_2026-12-11/PARTIAL.md`. `--record-run-diagnostics` está implementado y apagado por defecto. Registra el tiempo transcurrido de wall, monotonic y boottime, y puede copiar un motivo de aborto del guardia a una fila cuyo reason está vacío. No vuelve a puntuar. Este cambio no envió una solicitud de pago nueva.
- Una comparación estática de una muestra con REA 6.9.0 en `docs/a18/REA_COMPARISON.md`. Esa comparación no es una puntuación de suite.

Estado: 0.1.0, estado de desarrollo Alpha. Esta entrega es la base de la Fase 1, no el flujo completo. Python admitido: desde 3.11 hasta, sin incluir, 3.16. La matriz central de CI es Linux, Windows y macOS en 3.11 y 3.15. No hay dependencias de ejecución. Las notas de entrega, con las distinciones implementado / ejecutado / no verificado / no hecho, están en `docs/DELIVERY.md`.

## Instalación

Estos comandos se ejecutaron en esta VM con CPython 3.12.3:

```bash
python3 -m pip install .
python3 -m raee_reverse --version
```

`python3 -m raee_reverse --version` imprimió `raee-reverse-lite 0.1.0`.

Rango de Python: desde 3.11 hasta, sin incluir, 3.16. La matriz central de CI es Linux, Windows y macOS en 3.11 y 3.15. Los resultados alojados son por commit: `docs/ci/12735f05.md` es un fallo, y `docs/ci/0a74bed.md`, `docs/ci/c661219.md`, `docs/ci/746addd.md` y `docs/ci/dce3995.md` son éxitos de esos SHA.

No hay dependencias de ejecución. `pytest` es un extra de pruebas (`pip install ".[dev]"`).

## Verificación

El flujo central alojado instala el paquete y ejecuta:

```bash
python3 -m pip install ".[dev]"
python3 -m pytest -q --tb=line
python3 tools/check_collection_floor.py
```

El suelo de recolección comprometido en `tests/COLLECTED_IDS.txt` es de 200 pruebas. Notas anteriores de este archivo y de `docs/DELIVERY.md` registran suelos menores de aquellos árboles más viejos, incluidos 164 y una ejecución anterior de 57 pruebas. Esos recuentos siguen siendo registros de esos árboles.

## CLI mínima

`ok: true` significa que el comando terminó. No es un pase de verificación. `rrl gate` sale con 0 solo cuando el `accepted_pass` de esa afirmación es true, y sale con 2 en otro caso.

Este flujo se ejecutó con `--root /tmp/rrl-readme`. La compuerta salió con 2 porque la afirmación nueva no tenía apoyo:

```bash
python3 -m raee_reverse --root /tmp/rrl-readme init
python3 -m raee_reverse --root /tmp/rrl-readme claim add \
  --statement "stdin abc prints count=3 sum=294" \
  --scope-json '{"inputs":["stdin:abc"],"behaviors":["prints-sum"],"environments":["linux-x86_64"],"require_complete_output":true,"complete_output":true}'
python3 -m raee_reverse --root /tmp/rrl-readme gate CLAIM_ID
python3 -m raee_reverse --root /tmp/rrl-readme report --out /tmp/rrl-readme/report.html
```

`tests/test_sandbox_cli.py::test_cli_gate_and_retraction` también ejecuta una observación enlazada, una compuerta que pasa y una retractación.

## Resultados de un vistazo

Estas cifras ya están en este repositorio. Son resultados de un host, una muestra o una ejecución, salvo que el registro enlazado diga otra cosa. No se afirma un porcentaje de ahorro. `savings_percent` permanece null.

| Área | Resultado en este árbol | Registro |
| --- | --- | --- |
| zlib LTO / objetivo cerrado de tiempo de pared de minigzip | No cumplido. Sigue sin cumplirse. | `docs/evidence/zlib_enhancement.json` |
| objetivo crc32 PCLMULQDQ de zlib | Cumplido en una muestra. `stable_improvement` es false. | `docs/evidence/zlib_crc32_goal.json`, `docs/phase4/GOAL_CRC32.md` |
| intentos 2 y 3 de minigzip (tiempo de pared en sandbox) | No cumplidos. `stable_improvement` es false. Esos fallos siguen siendo fallos. | `docs/phase4/ATTEMPT2_RESULT.md`, `docs/phase4/ATTEMPT3_RESULT.md` |
| intento 4 de minigzip (inflate/deflate en proceso) | No cumplido (razón mediana de descompresión 1.1347656764517347). Cambiar la métrica no convirtió en pases los fallos anteriores de tiempo de pared. `stable_improvement` es false. | `docs/phase4/ATTEMPT4_RESULT.md` |
| análisis de Lua 5.4.9 `luac -p` / `-O3` | No cumplido (razón mediana 0.9475223614074023 frente a 0.90). `stable_improvement` es false. | `docs/phase4/LUA_RESULT.md` |
| análisis de Lua 5.4.9 `luac -p` / `-O3 -flto`, 2026-12-04 | No cumplido en un host nuevo (razón mediana 0.9023412865685713 frente a 0.90). El fallo cerrado de `-O3` sigue sin cumplirse. `stable_improvement` es false. | `docs/phase4/LUA_ATTEMPT2_RESULT.md` |
| códecs x86 del README de aklomp/base64 0.5.3 | Cumplió la barra de 0.90 en una muestra (razón mediana 0.652379288319424). `bin/base64` creció de 35568 a 84720 bytes. `stable_improvement` es false. | `docs/phase4/BASE64_RESULT.md` |
| entradas zlib retenidas | Registrado como pase. No es blind. | `targets/zlib/NON_BLIND.md`, `docs/evidence/held_out_check.json` |
| comprobación del corpus publicado de Canterbury | Registrado como pase. No es blind. No se guardan los bytes gzip esperados. | `targets/zlib/published_acceptance/` |
| aceptación de enwik8 | Sellado antes de ejecutar los binarios congelados. `blind` es true. | `docs/evidence/BLIND_ACCEPTANCE.md` |
| conjunto blind amplio (herramientas SQLite 3.54.1 Linux x64 y datos NIST STS 2.1.2) | Sellado antes de ejecutar esos candidatos. Los registros de enwik8 no cambian. Canterbury permanece `blind` false. | `targets/zlib/blind_broad/` |
| enrutamiento de cinco políticas, 2026-11-17 | No ejecutado. `executed` false. `savings_percent` null. | `docs/a18/routing_comparison_2026-11-17.json` |
| enrutamiento de cinco políticas, 2026-11-28, punto MiniMax de China | Ejecutado: 20 tareas zlib, una ejecución por política, modelos M3.1-Flash y M3, sin T2. `executed` true. `savings_percent` null. Lea la nota enlazada antes de citar una cifra. | `docs/a18/live/ROUTING_LIVE_2026-11-28.md`, `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` |
| variantes de enrutamiento de cinco políticas, registradas en 2026-12-04 | Ejecutadas en otro host en el checkout `3018173`. Precio de lista combinado 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Lea la nota enlazada antes de citar una cifra. | `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md`, `docs/a18/live/run_2026-12-04/` |
| enrutamiento de cinco políticas, ejecución local de pago de MiniMax conservada desde 2026-12-11 | Parcial. `executed` true. `completed` false. `guard_tripped` es `wall-clock deadline reached`. `wall_seconds` es 27473.58597946167. `savings_percent` null. `stable_improvement` false. La causa del exceso no está demostrada. | `docs/a18/live/run_2026-12-11/harness_rerun.json`, `docs/a18/live/run_2026-12-11/PARTIAL.md` |
| `--record-run-diagnostics` | Implementado. Apagado por defecto. Registra el tiempo de wall, monotonic y boottime, y copia un motivo de aborto del guardia a una fila con reason vacío. No vuelve a puntuar. No se envió una solicitud de pago nueva. | `src/raee_reverse/live_routing.py`, `tools/run_live_routing.py` |
| REA 6.9.0 | Comparación estática de una muestra, no una puntuación de suite. Una ejecución de 2026-11-17 puntuó cuatro pares y no es un ranking. | `docs/a18/REA_COMPARISON.md`, `docs/a18/REA_RUNTIME_2026-11-17.md` |
| nivel de estrés estándar | Una carga anterior sigue siendo un fallo. Una ejecución posterior pasó los suelos declarados. | `docs/a19/standard_tier.json`, `docs/a19/standard_tier_v3.json` |
| nivel de estrés ampliado | Pasó los suelos declarados en `docs/a19/EXTENDED_TIER_BUDGET.md`. Los fallos anteriores del nivel estándar siguen siendo fallos. | `docs/a19/extended_tier.json` |
| paridad de la lista de funciones de Rizin, 2026-12-04 | Ejecutado en este host. No idéntico. `accepted_pass` es false. `savings_percent` es null. El fallo cerrado de radare2 sigue sin cumplirse. | `docs/evidence/engine_parity_rizin.json` |

Sin verificar, entre otros puntos listados en `docs/DELIVERY.md` y en las notas del enrutamiento en vivo: si se facturaron las solicitudes que agotaron el tiempo en la variante de límite mayor, y si el CNY de precio de lista equivale a la factura real cuando la clave es de plan o de cuota. Las tres ejecuciones de variantes están en `docs/a18/live/run_2026-12-04/`. `savings_percent` es null. No se afirma una cifra de ahorro. No hay modelo T2, así que la política por tipo de tarea no pudo atender las tareas `explain`. Un corte anterior no tenía `rizin` en `PATH`. El 2026-12-04 este host instaló rizin 0.8.2 desde el repositorio oficial de OBS y ejecutó la comparación de motor de reserva ya existente: `parity_executed` true, `identical` false, `accepted_pass` false, `savings_percent` null. `docs/evidence/engine_parity_rizin.json`.

## Dónde está la evidencia

- Entrega y estado en cuatro vías: `docs/DELIVERY.md`.
- Cómo funciona el modelo de evidencia: `docs/RAEE_IN_THIS_SYSTEM.md`.
- Pines de objetivos y notas de fase: `docs/phase0/`, `docs/phase2/`, `docs/phase4/`.
- Registros de medición congelados: `docs/evidence/`.
- Registros de REA y de enrutamiento: `docs/a18/`, con la ejecución MiniMax en vivo bajo `docs/a18/live/`.
- Registros de niveles de estrés: `docs/a19/`.
- Notas de CI alojada de los SHA registrados: `docs/ci/`.
- Grafo de tareas: `docs/tasks/graph.json`. Un agente escribió esos estados. Un `SUCCEEDED` del planificador no es `accepted_pass`.
- Comprobaciones opcionales de aislamiento, motor y compilador: `docs/optional/CHECKS.md`.
- Disposición: `src/raee_reverse/` (biblioteca y CLI), `tools/` (scripts de medición y comprobación), `tests/` (suite central), `targets/` (árboles fijados y conjuntos de aceptación), `config/` (perfiles de modelo y precios), `generated/` y `repro/` (líneas base).

## Qué se ejecutó

- Notas de la Fase 0: `docs/phase0/`.
- `python3 -m pip install .` y `python3 -m pytest -q` en esta VM después del cambio del libro: 57 passed in 6.49s.
- ELF sintético más Ghidra 12.2 sin interfaz: `docs/phase2/DEV_SAMPLE.md`.
- Construcción en sandbox de zlib 1.4 y superficies selladas: `docs/phase2/ZLIB.md`. La aceptación no es blind.
- Línea base compatible: `generated/zlib-baseline/`. Coincidió con las superficies selladas. Copia de reproducción: `repro/zlib-baseline/`.
- El candidato LTO no cumplió el objetivo de velocidad congelado: `docs/evidence/zlib_enhancement.json`. Ese objetivo sigue sin cumplirse.
- Un objetivo crc32 distinto está en `docs/phase4/GOAL_CRC32.md`. Su medición es `docs/evidence/zlib_crc32_goal.json`.
- El intento 2 de minigzip no cumplió la misma barra de tiempo de pared: `docs/phase4/ATTEMPT2_RESULT.md`. `stable_improvement` es false.
- El intento 3 de minigzip tampoco la cumplió: `docs/phase4/ATTEMPT3_RESULT.md`. Razón mediana de descompresión 0.9977490944434495. `stable_improvement` es false.
- Dos objetivos reales posteriores, fijados antes de construirse: Lua 5.4.9 `luac -p` y aklomp/base64 0.5.3. No son la muestra sintética de desarrollo. Notas: `docs/phase2/LUA.md` y `docs/phase2/BASE64.md`.
- El objetivo de análisis Lua `-O3` no se cumplió: razón mediana 0.9475223614074023 frente a 0.90. `docs/phase4/LUA_RESULT.md`. `stable_improvement` es false.
- El intento 2 de análisis Lua, congelado en `ac928b6c79deac755c7cf39422c88ec164752af9` antes de la construcción, no se cumplió en este host: razón mediana 0.9023412865685713 frente a 0.90. Correcto. `stable_improvement` es false. `docs/phase4/LUA_ATTEMPT2_RESULT.md`. El fallo cerrado de `-O3` sigue sin cumplirse.
- El objetivo de códec x86 de base64 cumplió su barra de 0.90 en una muestra: razón mediana 0.652379288319424. `bin/base64` creció de 35568 a 84720 bytes. `docs/phase4/BASE64_RESULT.md`. `stable_improvement` es false.
- El intento 4 de minigzip mide inflate y deflate en proceso, no el tiempo de pared en sandbox: `docs/phase4/ATTEMPT4_RESULT.md`. Razón mediana de descompresión 1.1347656764517347. Los fallos anteriores de tiempo de pared siguen sin cumplirse. `stable_improvement` es false.
- Comparación estática de REA 6.9.0: `docs/a18/REA_COMPARISON.md`. El intento de ejecución de 2026-11-15 no llegó a ser una comparación. Una ejecución de 2026-11-17 puntuó cuatro pares y no es un ranking: `docs/a18/REA_RUNTIME_2026-11-17.md`.
- Las cinco políticas de enrutamiento no se ejecutaron entonces. `docs/a18/routing_comparison_2026-11-17.json` tiene `executed` false y `savings_percent` null.
- Actualización 2026-11-28: se ejecutó una comparación en vivo de cinco políticas contra MiniMax (punto de China, modelos M3.1-Flash y M3, sin T2) sobre 20 tareas zlib, una ejecución por política. `docs/a18/live/routing_live_minimax_cn_2026-11-28.json` tiene `executed` true y `savings_percent` null. Lea `docs/a18/live/ROUTING_LIVE_2026-11-28.md` antes de citar una cifra. El registro de 2026-11-17 de arriba no cambia.
- Actualización 2026-12-04: tres seguimientos MiniMax etiquetados se congelaron antes de cualquier solicitud. `docs/a18/live/SPEC_VARIANTS_2026-12-04.md`. Después se ejecutaron en otro host en el checkout `3018173ddc9b03795d40bb255b12d438d53538f5` y se registraron en `docs/a18/live/run_2026-12-04/`. Precio de lista combinado 4.71662032 CNY. `savings_percent` null. `stable_improvement` false. Lea `docs/a18/live/ROUTING_LIVE_VARIANTS_2026-12-04.md` antes de citar una cifra.
- Actualización 2026-12-11: una ejecución local de pago de MiniMax se conserva byte a byte en `docs/a18/live/run_2026-12-11/harness_rerun.json` (SHA-256 `3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c`). Parcial: `executed` true, `completed` false, `guard_tripped` `wall-clock deadline reached`, `wall_seconds` 27473.58597946167, plazo de 90 minutos, campo de precio de lista 2.20747270 CNY, `unknown_cost_calls` 3. `savings_percent` null. `stable_improvement` false. La causa del exceso no está demostrada. Decodificar un request id como marca de tiempo es solo una inferencia. `docs/a18/live/run_2026-12-11/PARTIAL.md`. Este repositorio no reenvió esa solicitud. `--record-run-diagnostics` está implementado, apagado por defecto, y no se usó en ese registro conservado. No vuelve a puntuar.
- Nivel de estrés estándar: la carga detenida sigue siendo un fallo en `docs/a19/standard_tier.json`. Una ejecución posterior pasó los suelos declarados: `docs/a19/standard_tier_v3.json`.
- Las entradas zlib retenidas están en `targets/zlib/held_out/`. No son blind. `targets/zlib/NON_BLIND.md` no cambia.
- El corpus Canterbury bajo `targets/zlib/published_acceptance/` es una comprobación distinta. No es blind. No se guardan los bytes gzip esperados.
- La comprobación enwik8 bajo `targets/zlib/blind_acceptance/` se selló antes de ejecutar los binarios congelados. `blind` es true. Resultado: `docs/evidence/BLIND_ACCEPTANCE.md`. La licencia MIT no cubre `enwik8.zip`.
- Un segundo conjunto blind está bajo `targets/zlib/blind_broad/`: las herramientas SQLite 3.54.1 Linux x64 y los archivos de datos NIST STS 2.1.2. Se selló antes de ejecutar esos candidatos. Los registros de enwik8 no cambian. El conjunto Canterbury permanece `blind` false. La licencia MIT no cubre esos zip.
- El nivel de estrés ampliado pasó los suelos declarados en `docs/a19/EXTENDED_TIER_BUDGET.md`. Los fallos anteriores del nivel estándar siguen siendo fallos. Resultado: `docs/a19/extended_tier.json`.
- `python3 -m raee_reverse --root /tmp/rrl-route route --task-json /tmp/route-task.json --profiles config/model_profiles.json --prices config/prices.json` eligió `deterministic_tool` en T0. `accepted_pass` en ese resultado fue false. Id de registro `d5ead1c546af4d1398f43f7daf259908`.
- El aislamiento de red de las ejecuciones de objetivos se prueba en este orden: `unshare -rn`, `bwrap --unshare-net` si está instalado, y luego un filtro seccomp que devuelve EPERM desde `socket()` salvo que el dominio sea `AF_UNIX`. En este host `unshare -n` sigue saliendo con `Operation not permitted`. `unshare -rn` quedó confirmado: una conexión de loopback tuvo éxito fuera y falló dentro con errno 101. `network_isolated` es true y `network_namespace` es true en esa ejecución. `bwrap` y seccomp no se probaron después de esa confirmación. Registro: `docs/evidence/network_isolation.json`.
- Motor de reserva: `r2pipe` 2.1.0 conduce `radare2` 5.5.0. `rizin` no estaba en `PATH`. `apt-cache show rizin` informa que no hay paquete. `angr` no se instaló y no se seleccionó. El sha256 de `minigzip` reconstruido coincide con el binario Ghidra fijado. Las listas de funciones normalizadas no son idénticas: 7 nombres solo en la exportación de Ghidra, 6 solo en radare2, 162 desacuerdos de entrada en bruto, 0 coincidencias de entrada en bruto. 132 desacuerdos de una sola dirección son `0x100000` (1048576), la diferencia entre las direcciones de Ghidra y los vaddr ELF. La entrada de programa de radare2 coincide con la cabecera ELF. Tras restar esa constante, 132 direcciones coinciden y quedan 30 desacuerdos de entrada. `accepted_pass` es false. `docs/evidence/engine_parity_zlib.json`.
- Rizin, 2026-12-04: Ubuntu 24.04.5 no tiene paquete `rizin`. Se instaló y ejecutó `rizin` 0.8.2-1 del repositorio oficial OBS `home:RizinOrg` para `xUbuntu_24.04` (`rizin 0.8.2 @ linux-x86-64, package: 0.8.2 (RizinOrg)`). radare2 no estaba instalado, así que el localizador existente eligió rizin a través de r2pipe 2.1.0. El sha256 de `minigzip` reconstruido coincide con el binario Ghidra fijado. Las listas normalizadas no son idénticas: 12 nombres solo en Ghidra, 11 solo en rizin, 157 desacuerdos de entrada en bruto, 0 coincidencias. 127 desacuerdos de una sola dirección son `0x100000` (1048576). La entrada de programa de rizin coincide con la cabecera ELF. Tras restar esa constante, 127 direcciones coinciden y quedan 30 desacuerdos. `identical` permanece false. `accepted_pass` es false. `savings_percent` es null. El registro de radare2 no se reetiquetó. `docs/evidence/engine_parity_rizin.json`.
- gcc 13.3.0 y clang 18.1.3 construyeron `minigzip` de zlib 1.4 con los CFLAGS pedidos `-O3 -fPIC -D_LARGEFILE64_SOURCE=1 -DHAVE_HIDDEN`. La salida estándar gzip fue idéntica para vacío, `abc`, `hello` y una entrada de 4096 bytes. `identical` es true. `accepted_pass` es false. `docs/evidence/compiler_gzip_bytes.json`.
- Los tres registros se resumen en `docs/optional/CHECKS.md`.

Estados de las tareas: `docs/tasks/graph.json`. Un agente los escribió. Un `SUCCEEDED` del planificador no es `accepted_pass`.
