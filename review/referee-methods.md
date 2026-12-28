# Revisión SIMULADA de método y evidencia

**Recomendación simulada de árbitro anónimo · Revisión mayor**

Ejercicio interno de preparación del segundo manuscrito para *Information and Software Technology*. Se revisaron los materiales del repositorio en la revisión `a1d8eb1`, en particular el [texto principal](../docs/manuscript-results.md), los [resultados externos](../docs/external-results.md) y el [anexo técnico](../docs/conformance-appendix.tex). El dictamen se refiere a esos materiales previos a la integración. Carece de carácter editorial y de relación oficial con la revista.

## Valor del trabajo

El resultado de mayor interés para ingeniería de software es cuánto cambia el diagnóstico al elegir qué observar de una ejecución. El contraste entre veredicto y configuración final aporta 774 detecciones en la primera batería externa. El historial añade 10, y las vistas de toda la ejecución aportan otras 20. Esa diferencia de magnitud merece aparecer en el resumen. Un equipo que solo verifica si el programa acepta o rechaza tiene aquí un motivo concreto para revisar también la cinta, la posición del cabezal y el estado final.

El estudio tiene tres fortalezas. Los observadores se evalúan sobre las mismas ejecuciones. Los [testigos](../replication/results/witnesses.tsv) permiten localizar la primera discrepancia y comprobar la recuperación final. Además, la [prueba de palíndromos](../source_case/README.md) separa un error de la tabla fuente de la fidelidad del intérprete. En las 511 palabras por versión se reproducen los 52 falsos positivos y 10 falsos negativos de la tabla publicada. Su corrección local conserva las 20 recuperaciones y añade ocho en los 2.442 pares que terminaron en ambas versiones.

## Objeciones principales

### 1. Separar inicialización, pasos interiores e historial

El «registro terminal completo» incluye toda la secuencia de movimientos. En el intérprete unario, [el código](../architecture/study.py) incluso reconstruye esa secuencia con las posiciones sucesivas del cabezal. Por tanto, la comparación terminal ya utiliza información histórica. Conviene mantener por separado la configuración final sin historial y explicar el coste de obtener cada dato. Los observadores periódicos también conservan el registro terminal completo.

Reconté las filas de [la primera batería](../replication/results/pairs.tsv), [las siete tareas](../independent/results/pairs32.tsv) y [el intérprete unario](../architecture/results/pairs.tsv). La columna «T + inicial» es un análisis posterior. Suma al registro terminal con historial (T) los casos con `terminal=0`, `all=1` y `first=0`.

| Batería a 32 pasos | Evaluables / intentados | T | T + inicial | Todas | Ganancia interior sobre T + inicial | Variantes distintas con T y con todas |
|---|---:|---:|---:|---:|---:|---:|
| Prototipo, 36 programas | 5.966 / 6.806 | 1.787 | 1.799 | 1.807 | 8 | 47 en ambos |
| Prototipo, siete tareas | 9.427 / 10.414 | 3.910 | 3.918 | 3.928 | 10 | 73 en ambos |
| Unario, 36 programas | 1.253 / 4.150 | 377 | 379 | 379 | 0 | 11 en ambos |

En la primera batería, las 20 recuperaciones corresponden a diez entradas de palíndromos y cinco variantes. Doce empiezan en la inicialización y siguen siendo visibles después. Las ocho de borrado de la segunda batería y las dos del intérprete unario solo se observan al inicio. Las diez de incremento provienen de una sola variante, `write_00_B`. Al retirar palíndromos o incremento de sus respectivas baterías, la ganancia atribuible a pasos interiores desaparece.

En los tres conjuntos, la primera diferencia de cada par recuperado se observa como máximo en el paso 4. Conservar T y las vistas 0 a 4 disponibles habría bastado en estos pares terminados. Es una descripción retrospectiva. El [contraejemplo de dos pasos](../replication/test_protocol.py) muestra por qué muestrear únicamente índices pares puede fallar. El texto debe distinguir la utilidad de encontrar una ejecución afectada de la de identificar una variante adicional.

### 2. Tratar las exclusiones como resultado

En el unario solo se puede puntuar el 30,2 % de los pares. Hubo 2.031 vistas inválidas, 578 atascos sin invalidez previa y 288 cortes. De los 1.253 evaluables, 874 nunca activaron la transición cambiada. Las 50 variantes se activaron alguna vez, pero solo 11 se activaron en pares evaluables. En la primera batería del prototipo hubo 1.819 activaciones en 5.966 pares terminados, con 12 cambios físicos invisibles en toda la traza lógica. La [cobertura](../replication/coverage/coverage.tsv) permite informar ambos denominadores. Estas poblaciones difícilmente admiten una clasificación de arquitecturas por fiabilidad.

Un cálculo complementario muestra por qué importa condicionar la conclusión a la terminación. Tomé la unión de las variantes con `all=1` y las que tienen algún `terminal=NA` con `prefix_diff=1`. El total de variantes con evidencia de discrepancia asciende a 50, 76 y 12, respectivamente. En ambas baterías del prototipo se añaden `read_0B_BACK`, `read_1B_BACK` y `read_XB_BACK`. En el unario se añade `erase_052`. Este indicador de diagnóstico incluye prefijos y debe figurar separado de la comparación terminal. Un corte deja abierto el desenlace.

### 3. Precisar qué se tradujo y qué se contó

- En [los 83 casos externos](../replication/results/baseline.tsv), 83 inicializaciones y 1.041 reglas producen 1.124 configuraciones por índice lógico. Las 16 lecturas adicionales de parada sin regla explican los 1.140 registros. En [alfabetos ampliados](../alphabet/results/boundaries.tsv), el mismo criterio da 342 configuraciones y tres lecturas adicionales. Conviene unificar las unidades con las 2.210 configuraciones de los 877 pares comunes.
- En el prototipo, [MOVE](../tools/study.py) cambia dos campos de la misma transición para conservar la coherencia entre movimiento y registro. La inyección cubre 82 variantes en 44 sitios. En la arquitectura unaria se editaron 50 variantes en 25 sitios. Cuatro intérpretes participaron en la comparación limpia y dos en las pruebas de mutación.
- El [adaptador de Morphett](../replication/programs.py) enumera símbolos en el orden 0, 1, X, blanco. En el estado 3 de la [tabla original de concatenación](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/concatenate.txt) figuran 1, 0 y blanco. Esto sitúa el cero en el registro 7 de la adaptación y en el 8 del original. Frente al blanco del registro 9, la [fórmula](../proof/cost_general/README.md) predice ahorros de 56 y 28 micropasos, respectivamente. El segundo valor es una predicción algebraica en esta revisión. Identificar el orden en cada medición y diferenciar el coste del recorrido del coste de instrumentarlo.

### 4. Delimitar la novedad y la validez

El artículo ganaría al contrastar explícitamente qué aportan las fronteras de simulación frente a la mutación débil de [Howden](https://doi.org/10.1109/TSE.1982.235571), las estrategias de oráculo de [Li y Offutt](https://doi.org/10.1109/TSE.2016.2597136) y la propagación de [Du y colaboradores](https://doi.org/10.1145/3597503.3639179). El valor específico reside en alinear representaciones heterogéneas y medir qué se pierde en dos niveles de observación. Las entradas se agrupan por programa, varios operadores alteran el mismo sitio y las fuentes externas fueron adaptadas por el equipo. Los planes [principal](../replication/plan.md), [de ampliación](../independent/plan.md) y [unario](../architecture/plan.md) documentan decisiones internas previas a sus propias mediciones. La ampliación a 64 pasos reutiliza ejecuciones. Conviene evitar inferencias poblacionales a partir del número de filas.

## Preguntas para los autores

1. ¿Qué dato debe registrar un implementador para detectar un resultado incorrecto, y qué debe añadir para localizar el primer desacuerdo? ¿Cómo cambia el trabajo requerido si el historial se infiere de las posiciones?
2. ¿Qué pruebas del lector distinguen una cinta mal formada de un fallo en la reconstrucción del origen? ¿Cómo se investigaría el primer caso inválido sin perder su desenlace físico?
3. ¿Se mantiene la recomendación práctica en tareas con recuperaciones tardías, máquinas más largas o defectos documentados de intérpretes? Si falta esa evidencia, ¿qué parte se propone como hipótesis futura?

## Evidencia incorporada durante la revisión

En la actualización `cf2791a`, la [auditoría](../manuscript/audit.json) reproduce los incrementos tras controlar la inicialización y las variantes adicionales en prefijos. Los [datos del contraste de orden](../replication/order.tsv) también confirman la predicción de 28 micropasos. En 18 entradas, las 31 activaciones suman 868 transiciones de diferencia en el orden publicado y 1.736 en el normalizado. Estas dos objeciones cuentan ya con respaldo experimental para su incorporación al texto.

Recalculé además el cambio emparejado de tiempo de los [cinco procesos de Java](../observation_cost/README.md). En los 60 bloques, pasar de la última vista a todas da una mediana de +2,08 % y cuartiles de −3,32 % y +10,86 %. La medición se hizo en los 759 casos limpios del piloto. Los cuatro modos mantienen el registro de movimientos y verificaciones comunes. Conviene limitar la conclusión al coste incremental observado en esa máquina. Sigue abierta la pregunta práctica sobre el coste en programas largos y en el intérprete unario.

## Alcance de la comprobación y criterio editorial

Recalculé las tablas a partir de los TSV, comprobé la identidad de coste en los [760 pares sintéticos](../cost_trials/results/trials.tsv), contrasté en memoria las 1.022 decisiones y los pasos de palíndromos desde la tabla original y su variante, y ejecuté 14 pruebas locales de protocolo, lectura y clasificación. Todas pasaron. La revisión deja fuera una nueva ejecución integral de JFLAP y la recompilación de las pruebas Lean. Los 380 controles de escritura distinta conservan el coste predicho y alteran la cinta, una razón para mantener separados ambos criterios.

El [alcance editorial](https://www.sciencedirect.com/journal/information-and-software-technology/about/aims-and-scope) incluye pruebas, verificación y validación. La [guía oficial](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors) exige para un artículo de investigación un resumen estructurado de hasta 300 palabras con *Context, Objectives, Methods, Results, Conclusion*, y un máximo de 15.000 palabras que incluye referencias y apéndices y asigna 200 a cada tabla o figura. Deben indicarse el depósito y enlace a los datos o justificar su ausencia, y declararse la asistencia generativa empleada en la redacción. La responsabilidad de verificar y aprobar el contenido corresponde a la autoría humana.

**Condición para reconsiderar el dictamen.** Dar prioridad a la decisión de ingeniería sobre qué observar, incluir los denominadores y las exclusiones en el cuerpo principal, y separar los contrastes previstos de las explicaciones retrospectivas. Con ese alcance, el resultado de no ganar variantes distintas en pares completados es tan informativo como los casos de recuperación.
