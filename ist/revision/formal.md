# Dictamen interno sobre la corrección formal de la versión 1

**APPROVE** para someter el contenido formal a una lectura crítica de Claude. **No detecté bloqueantes para esa lectura.** Esta evaluación asistida por IA no constituye aprobación del autor, dictamen editorial ni autorización de envío.

Revisé `ist/main.tex` y el PDF integrado `ist/Paper-2-IST-v1.pdf`, con SHA-256 `8DC643C07027D0828AEAE2360A7A2CF03F0D40EC0E816A4A5CEE1AB771E3590D`.

## Fundamento del dictamen

- **Máquina e invariante (§§2.1–2.4).** El codificador de `tools/machine.py` exige claves únicas, estados válidos y ausencia de salidas de finales. Cada registro ocupa `2b+6` celdas. Revisé la copia, el borrado de la marca, la comparación, el retroceso de T3, la actualización y el retorno en `proof/check_xml.py`. El cotejo ejecutado contra `model/mtu.jff` confirmó 20 estados, 100 transiciones y 18 000 contextos tipados, sin discrepancias. Detectó las 54 alteraciones de control. El terminador conserva la última configuración lógica. La finitud de cada fase justifica pasar de la correspondencia de prefijos a la de divergencia.
- **Bloques.** En `alphabet/blocks.py` la lectura termina en la derecha del bloque y la escritura inversa recupera su extremo izquierdo. Una regla ausente termina tras `a` lecturas en el extremo derecho. El desplazamiento se decodifica mediante división euclídea incluso para posiciones negativas. Los costes de `2a` y `3a` son pasos de la máquina compilada. Las 345 observaciones incluyen tres informes de rechazo y dejan 342 configuraciones.
- **Muestreo (§§3.4 y 4).** Para registros terminales iguales, la intersección con los índices discrepantes caracteriza la detección. El primer múltiplo de `d` desde `u` es `d·ceil(u/d)`. En incremento, la sobrescritura ocurre en el paso `2n+2−j`, por lo que el intervalo inclusivo previo tiene longitud `2(n−j+1)`. Las discrepancias de `0` y `10` ocupan respectivamente [1, 2] y [2, 3]. Ambas escapan al periodo cuatro y se observan en el paso dos.
- **Proposición 2 (§5).** `Extends` conserva la disponibilidad de la fila original. `Aligned` impone la misma acción completa o el fallo conjunto en cada búsqueda efectuada sobre la trayectoria base. Tras cancelar el prefijo común se eliminan los descartes de `i` a `j−1` y, solo si se continúa, el retorno de `(j−i)ℓ` celdas. La inducción conserva las vistas y suma los ahorros. El agotamiento del presupuesto de pasos fuente en estado no final deja `READY`. Los controles con escritura distinta invalidan la inferencia inversa a partir del coste.

## Comprobaciones reproducidas

Ejecuté Lean 4.12.0 sobre `proof/Simulation.lean`, `proof/Blocks.lean` y `proof/cost_general/Cost.lean`. Los tres terminaron correctamente. Las dependencias impresas de los teoremas centrales se limitan a `propext` y `Quot.sound`. Además, reconstruí en memoria las 380 igualdades para acciones coincidentes desde `cost_trials/results/trials.tsv` usando la diferencia entre los contadores `clean` y `early`. Lean verificó las 380.

Ejecuté también `proof/check_xml.py --verify-report`, `proof/cost.py` y `review/check.py` con Python 3.12. Los 3 745 contrastes de coste del prototipo y los 760 pares construidos con 4 104 fronteras concuerdan con los registros. Cotejé estos ejemplos en particular.

| Caso | Resultado comprobado |
| --- | --- |
| `0101` | 17 → 49 → 90 transiciones. Estado final `10`, cabeza 2 y sufijo `01`. |
| `0000` | Cuatro movimientos hasta 211 y búsqueda fallida de 12 + 13 + 13 + 1 = 39. Total 250. |
| Dos escrituras estacionarias | Los valores 0 → 1 → 0 y 0 → 0 → 0 difieren únicamente en el paso 1. Ambos historiales terminan en `SS`. |
| Concatenación | 31 selecciones adelantadas sobre 414 vistas. Los ahorros de 56 y 28 por selección dan 1 736 y 868 transiciones, respectivamente. |
| Pruebas construidas | 1 368 adelantos y 134 872 transiciones ahorradas en los 380 pares alineados. Los otros 380 pares discrepan en las vistas pese a cumplir la predicción numérica. |

## Recomendaciones de precisión

1. En §2.2, sustituir la referencia ambigua a la posición inicial de T2 por la posición tras la carga. En coordenadas físicas fijas, `INIT` marca la celda 0 y `HOME` deja el origen lógico en la celda 1. Por ello `T2[1+z] = T(z)` y el cabezal queda en `1+h`. El decodificador Java ajusta el índice local al crecer la cinta por la izquierda. Exigir el cursor de T1 en el primer registro o en el terminador solo en `READY`. La proyección de `ACCEPT` prescinde de ese cursor y `REJECT` deja T1 en el terminador.
2. En §5.1, especificar que ambas ejecuciones parten de la misma configuración y comparten un presupuesto de pasos simulados. Una cota común de micropasos podría interrumpirlas en fronteras distintas. En §5.3, precisar que la guarda modificada admite un cero sobre blanco en cualquier estado coincidente y que los adelantos observados en concatenación ocurren en el estado 3.

**Alcance.** Leí el manuscrito integrado y revisé visualmente las páginas 5, 6, 15 y 16. Contrasté las formalizaciones abstractas, el código y las tablas archivadas. Los precios de fase son entradas al modelo Lean. No repetí las ejecuciones de JFLAP ni verifiqué formalmente el motor Java o la traducción integral desde el XML.

## Adenda sobre la versión corregida

**APPROVE** para lectura crítica de Claude. Confirmé que `ist/Paper-2-IST-v1.pdf` tiene 24 páginas y que su SHA-256 es `C7FB64865C56193FC9DD7C329202B5506D589C9D36151C21213D3966FF4E99D6`.

Comparé las enmiendas de `ist/main.tex` con `14d3ad7` y cotejé los pasajes corregidos en el PDF. El §2.2 fija el origen físico de T2 y distingue la posición de T1 en cada fase observable. El §5.1 explicita la configuración inicial compartida y el presupuesto de acciones fuente que usa Lean. El §5.3 distingue la guarda general de los adelantos observados en el estado 3. Ambas recomendaciones quedan resueltas. No detecté bloqueantes formales para esa lectura.
