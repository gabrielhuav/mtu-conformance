# Qué cambia con la batería de pruebas

**La pérdida de ediciones al exigir decodificación persiste al quitar los dos casos destacados.** En el intérprete unario, al excluir conjuntamente `erase_007` y `erase_095`, solo 5 de 40 ediciones activas conservan algún par elegible en BB3 y 10 de 42 en los transductores. Desaparecen tanto los fallos de FC frente a A (365/365 y 495/495 recuperados) como las salidas físicas idénticas entre las activaciones con veredicto de referencia. La selección abarca muchas ediciones. Cada uno de los dos fenómenos destacados depende de una sola.

## Qué se cuenta

BB3 aporta una entrada por cada una de 204 tablas elegidas entre 1.017 de una fuente. Los transductores aportan 127 entradas de siete programas. Las mismas 50 ediciones unarias se usan en ambos paneles. El prototipo tiene 82 ediciones y solo se evalúa aquí en BB3. Los análisis son descriptivos y posteriores al experimento. Se releen las tablas archivadas sin regenerar trayectorias.

| Intérprete y batería | Ediciones activas / probadas | Ediciones elegibles / activas | Pares elegibles / activos | FC/A por par | Media de FC/A por edición con A | FC/A sin movimiento |
|---|---:|---:|---:|---:|---:|---:|
| Prototipo BB3 | 26/82 | 25/26 | 3.345/4.680 | 100 % | 100 % | 3.044/3.044 |
| Unario BB3 | 42/50 | 6/42 | 417/7.536 | 97,84 % | 97,12 % | 107/116 (92,24 %) |
| Unario transductores | 44/50 | 11/44 | 504/5.022 | 99,60 % | 97,98 % | 28/30 (93,33 %) |

FC compara veredicto, configuración lógica final y número de acciones. A compara toda la secuencia y el veredicto. En estos datos, A difiere en todos los pares activos, terminados y decodificables. **En las tres baterías completas, FC y A detectan las mismas ediciones distintas.** Una edición cuenta como detectada si al menos una entrada la revela. La media por edición solo incluye ediciones con algún desacuerdo de A.

Las seis ediciones de movimiento compartidas dan la misma activación, estado de terminación y puntuaciones lógicas en las 1.224 celdas BB3 emparejadas por programa y edición. Sus cuatro ediciones activas aportan 301/417 discrepancias unarias. En transductores las seis aportan 474/504. Al retirarlas, ambos valores unarios bajan del 95 % fijado para el análisis original. Cambia el conjunto evaluado y se conservan apenas 116/6.736 y 30/4.388 activaciones. Esta sensibilidad no modifica el criterio primario ni permite atribuir las diferencias al diseño de la máquina. Las etiquetas de campos y las representaciones físicas difieren.

## Dependencia de las entradas y las tareas

* **Todos los fallos de FC se dan con una palabra de un símbolo y la edición `erase_007`.** Para esa edición, las 52 entradas BB3 y las nueve de transductores de esa longitud son precisamente sus pares elegibles. Las 152 y 118 entradas restantes, respectivamente, producen observaciones inválidas. En todas las ediciones unarias juntas, FC recupera 135/144 y 41/43 en palabras de un símbolo, y 273/273 y 461/461 en palabras más largas. Ese último 100 % excluye la edición problemática. Longitud y programa varían juntos.
* En transductores, los dos fallos se dan en `del_0` y `del_1`. Sin la tarea de borrado, FC recupera 319/319. En las 127 combinaciones no vacías de tareas completas, todas las que incluyen borrado pierden esos dos pares. A añade una edición frente a FC solo en cuatro combinaciones, las que contienen borrado y opcionalmente suma, resta o ambas. Las demás tareas con entradas de un símbolo exponen esa edición mediante FC.
* **La comparación física siempre enfrenta una variante con la ejecución limpia del mismo intérprete unario y la misma entrada.** En BB3, los 91 pares con salida idéntica y observación inválida proceden de `erase_095`. La salida revela esa misma edición en otras 89 entradas. En transductores, 117 de sus 118 activaciones tienen salidas comparables, todas idénticas e inválidas en algún punto. El control y la variante alcanzan el límite en `dup_1111`. Retirar cualquier tarea deja entre 87 y 117 de esos pares y una edición adicional en las tres políticas. En 126 de las 127 combinaciones se conserva la ganancia. La suma sola nunca activa esa edición. Los subconjuntos se solapan y sus recuentos no estiman probabilidades.

La ganancia de una edición depende de qué pruebas ya se hicieron. Si se conserva el historial de BB3, la edición ya era conocida. Las seis tareas que reproducen el enmascaramiento usan el mismo sitio y el mismo intérprete. La evidencia respalda registrar fallos de decodificación y exclusiones por edición en estas baterías. Para examinar la transferencia del mecanismo haría falta otra representación con un invariante propio y comparaciones contra su propio control.

## Reproducción

Desde la raíz, ejecutar `python -B research-audit/scope/scope.py .` con Python 3.12. El script escribe junto a sí mismo [estratos y exclusiones](sensitivity.csv), [ediciones](edits.csv), [tareas individuales y omisiones](tasks.csv) y [combinaciones](combinations.csv). Las entradas proceden de `v2experiment/programs.tsv`, `v2experiment/prototype/results`, `v2experiment/unary/external` y `v3experiment/transfer`.

`active` cuenta visitas a la transición editada en el camino limpio una vez por par. `ref_cut` recoge activaciones sin veredicto de referencia (34 en los transductores, todas de una misma entrada). Tras retirarlas, `known` se divide en salidas, bloqueos y límites. `invalid` puede cruzarse con las tres categorías. `exit`, `plus_stall` y `plus_cut` acumulan diferencias físicas, bloqueos y alertas por límite, respectivamente. El límite sigue siendo inconcluso. `new_edits_identical_invalid` mide el incremento sobre cada política al marcar las salidas idénticas con observación inválida. `NA` indica cociente sin denominador o comparación física no disponible.
