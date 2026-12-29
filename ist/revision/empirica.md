# Control interno de evidencia empírica de IST v1

**Decisión para la lectura crítica de Claude — APPROVE.** No encontré bloqueantes para esa lectura. Hay una precisión necesaria sobre los prefijos en la sección 4.4. El dictamen se limita a la coherencia empírica de la versión congelada y sus archivos de respaldo.

**PDF revisado** `ist/Paper-2-IST-v1.pdf`
**SHA-256** `8dc643c07027d0828aeae2360a7a2cf03f0d40ec0e816a4a5cee1ab771e3590d`

## Hallazgo que conviene resolver en la siguiente versión

En la página 14, «common prefix» puede leerse como una sucesión de configuraciones del mismo índice lógico. En el prototipo, `replication/study_external.py` compara por orden los registros disponibles, incluido el aviso de rechazo que repite el último paso. Puede detectar una salida prematura cuando la referencia ya avanzó un paso más. Por ejemplo, en `cat_311` con `read_00_SKIP` la variante rechaza tras tres pasos y la primera discrepancia se registra en el paso cuatro de la referencia.

Al filtrar las filas con `terminal=NA` y `prefix_diff=1`, y separar aquellas donde `first > min(ref_steps, u_steps)`, obtuve los siguientes recuentos.

| Panel | Pares excluidos | Diferencia al mismo paso | Rechazo frente al paso siguiente | Total por eventos |
|---|---:|---:|---:|---:|
| Catálogo a 32 | 840 | 540 | 24 | 564 |
| Transductores a 32 | 987 | 663 | 16 | 679 |
| Transductores a 64 | 561 | 503 | 2 | 505 |

Recomiendo conservar los totales por eventos y explicar el desglose en la sección 4.4. El análisis unario descarta avisos repetidos en `architecture/study.py`. La distinción afecta a la interpretación de los prefijos excluidos. Al exigir el mismo índice, siguen apareciendo las mismas tres variantes adicionales en cada panel del prototipo. Las comparaciones sobre pares completos quedan intactas.

## Contraste de resultados y controles

Con Python 3.12.14 ejecuté `python -B review/check.py` sobre el árbol de trabajo. Todas las aserciones pasaron. Verifiqué además los 157 archivos del manifiesto del ZIP de replicación, cotejé sus fuentes y datos de texto con los locales y recalculé los recuentos desde los TSV del ZIP. Las tablas 2 a 5 del PDF coinciden con los datos.

- **Tabla 2.** Los 877 casos aportan 1 333 pasos y 877 vistas iniciales, para un total de 2 210 configuraciones por intérprete. Hay 357 casos sin pasos. Coinciden los totales, medianas, máximos y ambos ejemplos de la última columna.
- **Tablas 3 y 4.** Cada combinación de caso y variante aparece una vez por panel y cota. Verifiqué la inclusión de los conjuntos D, F, T, E y A. Reconstruí E añadiendo a T las diferencias exclusivas de A con índice inicial cero. Los 774 casos adicionales del catálogo corresponden a F frente a D. La ganancia interior A menos E es de 8/5 966, 10/9 427 y 0/1 253 a 32 pasos. T y A detectan las mismas 47, 73 y 11 variantes, respectivamente. A 64 pasos se conservan exactamente los 18 pares adicionales de transductores frente a T, diez interiores y ocho iniciales, entre 9 853 evaluables.
- **Sensibilidad.** Las 511 palabras de cada versión del palíndromo dan 52 falsos positivos y diez falsos negativos en la publicada y cero de ambos en la alternativa. En los 2 442 pares comparables de las 31 entradas originales, la alternativa conserva los 20 testigos y añade ocho. Es evidencia acotada.
- **Coste.** Las dos serializaciones registran 31 selecciones anticipadas y ahorros de 1 736 y 868 transiciones. Los 380 ensayos de acción idéntica acumulan 1 368 selecciones y 134 872 transiciones ahorradas. Los 380 controles con escritura alterada tienen los mismos costes que sus parejas y difieren lógicamente tras el primer paso. La comprobación cubre 4 104 fronteras. El acierto de la predicción de coste resulta insuficiente para acreditar igualdad de cintas.
- **Tabla 5.** Recalculé las medianas y los cuartiles inclusivos de los cambios emparejados en los 60 bloques medidos de cinco JVM. Los tres intervalos intercuartílicos cruzan cero. El artículo evita atribuir una ventaja estable de velocidad.

## Límites

En el panel unario solo 1 253 de 4 150 pares son evaluables y 874 de ellos no activan la edición. Las exclusiones dependen del fallo. El rendimiento interior se concentra en palíndromos e incremento. La reutilización de trazas, la construcción retrospectiva de E y la dependencia entre entradas del mismo programa restringen la generalización. Las secciones 3 y 6 reconocen estos límites.

Esta revisión verifica los registros conservados y el cálculo de los resultados. No repetí las ejecuciones de JFLAP, los experimentos de tiempo ni la comprobación formal en Lean. Los indicadores almacenados por sí solos no permiten descartar un error compartido por los adaptadores y el oráculo.

## Adenda sobre la versión de 24 páginas

**Decisión independiente para la lectura crítica de Claude — APPROVE.** Verifiqué el PDF con SHA-256 `C7FB64865C56193FC9DD7C329202B5506D589C9D36151C21213D3966FF4E99D6` y revisé los cambios frente a `14d3ad7`.

La sección 4.4 resuelve el hallazgo original al separar las diferencias al mismo índice de las salidas tempranas en los tres recuentos. La tabla 4 incorpora E y permite comprobar la ganancia interior de 10 pares sobre 3 918 detecciones en los extremos. El resumen precisa los denominadores y conserva el alcance de los controles. Ejecuté de nuevo `python -B review/check.py`. Pasaron todas las comprobaciones, incluidas las de los tres desgloses y la columna E por tarea. Sin bloqueantes empíricos para esta lectura.
