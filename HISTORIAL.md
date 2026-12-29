# Archivo de trabajo hasta la versión 3.1

[Volver a la portada](README.md) · Las descripciones de disponibilidad y estado corresponden a la fecha de cada corte.

# Conformidad de máquinas de Turing en JFLAP

**Paper 2 · Prototipo privado de investigación · Autor propuesto del manuscrito, Gabriel Hurtado Avilés**

## Versión 3.1 histórica · Information and Software Technology

**Fable 5.2 recomendó aceptar en el arbitraje simulado.** Las cuatro observaciones quedaron cerradas en el [dictamen del 29 de diciembre de 2026](ist-v3-1/revision/fable/01-cierre.md). El autor aún debe verificar el manuscrito, las contribuciones y la disponibilidad de datos.

[Manuscrito](ist-v3-1/Paper-2-IST-v3.1.pdf) · [LaTeX de Overleaf](ist-v3-1/Paper-2-IST-v3.1-LaTeX.zip) · [Resultados, datos y revisiones](ist-v3-1/README.md) · [Lista de revisión personal](ist-v3-1/REVISION_AUTOR.md)

Después de la recomendación de revisión menor de Fable se verificaron las transiciones 45 y 110 sobre las 331 parejas y las tres políticas sobre los transductores. [Respuesta a S1–S4](ist-v3-1/RESPUESTA.md). La versión 3.1 conserva la evidencia de cada paso y las versiones anteriores. No hay envío editorial.

## Versión 3 histórica · Information and Software Technology

[Artículo de siete páginas](ist-v3/Paper-2-IST-v3.pdf) · [Archivos y arbitrajes internos](ist-v3/README.md) · [Respuesta a R1–R5](ist-v3/RESPUESTA.md) · [Comprobación experimental](v3experiment/README.md)

Fable retiró su rechazo inicial y pidió una revisión mayor de la versión 2. La tercera entrega incorpora el seguimiento físico de las restauraciones y 6.350 pruebas adicionales. Tras tres dictámenes internos se reenvió al mismo hilo de Fable 5.2. No se ha presentado a la editorial.

## Versión 2 histórica · Information and Software Technology

[Comunicación breve de siete páginas](ist-v2/Paper-2-IST-v2.pdf) · [Paquete y dictámenes](ist-v2/README.md) · [Respuesta al rechazo simulado](ist-v2/RESPUESTA.md) · [Experimento sobre 204 programas](v2experiment/README.md)

El 29 de diciembre de 2026 se entregó la versión corregida a Fable 5.2 en la conversación de arbitraje del Paper 2. Los tres evaluadores internos aprobaron esa segunda lectura. Falta la validación humana y resolver el depósito antes de un envío real.

## Versión 1 histórica · Information and Software Technology

[Artículo en plantilla Elsevier, 24 páginas](ist/Paper-2-IST-v1.pdf) · [LaTeX para Overleaf](ist/Paper-2-IST-LaTeX.zip) · [Simulador](simulator/MTU.html) · [Replicación](ist/Paper-2-IST-replication.zip) · [Revisiones](ist/revision/README.md)

La [selección editorial](ist/SELECCION.md) documenta el JIF Q1 de Ingeniería de Software y la modalidad de suscripción sin cargo de publicación. Las tres revisiones internas de IA respaldan el paso a una lectura crítica de Claude. La validación humana y el depósito para la revista siguen pendientes.

Para el traspaso usar el [paquete exclusivo del Paper 2](ist/Paper-2-IST-Claude.zip), el [prompt](README%20for%20IAS/PROMPT_CLAUDE.md) y el [README for IAS](README%20for%20IAS/README.md). El paquete es privado y contiene los datos de correspondencia del autor. La primera revisión de Fable concluyó con rechazo simulado e invitación a reenviar. Esta versión se conserva como antecedente.

## Borrador anterior de 15 páginas · 28 de diciembre de 2026

[Artículo en inglés, 15 páginas](manuscript/paper-2.pdf) · [Fuentes editables](manuscript/paper-2-source.zip) · [Simulador portátil](simulator/MTU.html) · [Arbitraje simulado y respuestas](review/README.md) · [ZIP para revisión](review/paper-2-review.zip)

Para reproducir la lámina III-225, descarga y abre `simulator/MTU.html` sin conexión. Con `0101` pulsa dos veces **Regla**. Se alcanza q3 en 90 micropasos y quedan dos símbolos por leer. La entrada `0000` termina sin aceptación en 250 micropasos. El ejemplo de recuperación permite ver una escritura que luego desaparece.

Los cuatro intérpretes coincidieron en 2.210 configuraciones de 877 casos. Al comprobar la configuración final en vez de usar solo el veredicto, el primer catálogo revela 774 discrepancias adicionales. Al conservar también el historial y la carga, observar pasos interiores aporta 8, 10 y 0 pares más en las tres baterías externas. En los pares concluyentes, la observación completa y el registro terminal con historial detectan las mismas variantes en cada batería. La [auditoría](manuscript/audit.json), la [medición de la observación](observation_cost/README.md) y el [contraste de órdenes](replication/order.tsv) respaldan el borrador.

El [mapa de la Unidad III](manuscript/course-notes.md) y las [notas de reproducción](manuscript/README.md) acompañan al artículo. Los dictámenes son simulados. El manuscrito sigue pendiente de validación del autor y de depósito antes de presentarlo a una revista.

¿Podemos detectar una simulación equivocada incluso cuando el resultado final coincide? Este proyecto surgió en un curso de Teoría de la Computación de ESCOM-IPN. La lámina III-225 mostró dos discrepancias en una máquina universal de cuatro cintas. Aquí se genera un intérprete nuevo para JFLAP 7.1 y se comparan sus configuraciones con las de una máquina ordinaria ejecutada en Python.

[Máquina JFLAP](model/mtu.jff) · [Diseño y argumento de corrección](docs/diseno.md) · [Estudio y resultados](docs/estudio.md) · [Antecedentes y autoría](docs/procedencia.md)

## Cuarta etapa · Cuatro intérpretes y una prueba general de coste

[Anexo técnico en inglés, PDF](docs/conformance-appendix.pdf) · [LaTeX](docs/conformance-appendix.tex) · [Rodger y Finley](rodger/README.md) · [Siete programas nuevos](independent/README.md) · [Segunda arquitectura](architecture/README.md) · [Teoremas en Lean](proof/cost_general/README.md) · [Contraste de coste](cost_trials/README.md)

El intérprete original de tres cintas de Rodger y Finley completó 877 casos L/R y 32 de S sin discrepancias. En 83 casos externos sus 1 124 vistas coincidieron, incluidos seis prefijos acotados. Las [cadenas de ejemplo](rodger/results/examples.tsv) permiten reproducir la lámina III-225 en las tres cintas del libro.

Las siete transformaciones externas aportaron 10 414 pares de variante y entrada. A 32 pasos, 18 de los 9 427 pares concluyentes mostraron discrepancias que desaparecieron. Diez se observaron en el incremento binario y ocho solo al inicializar el borrado. En una intervención separada de 4 150 pares sobre copias en memoria del modelo de Rico Espluga, 1 253 admitieron comparación terminal y dos diferencias adicionales aparecieron únicamente al inicializar. En ambos estudios los observadores terminal completo y paso a paso detectaron el mismo conjunto de variantes distintas. Los resultados miden detección por ejecución y dependen de la tarea.

La fórmula de selección anticipada se verificó en Lean 4.12 para un número arbitrario de descartes heterogéneos y para prefijos de ejecución. En JFLAP se midieron 380 pares que conservan la acción y 380 controles de escritura distinta. La diferencia de coste se predijo en ambos grupos. Solo el primero preservó las configuraciones. La mecanización presupone los costes de fase y se limita al modelo abstracto del prototipo.

## Tercera etapa · ¿Qué se pierde al mirar solo el resultado final?

[Programas externos y experimentos](replication/README.md) · [Cobertura de las mutaciones](replication/coverage/README.md) · [Caso real de palíndromos](source_case/README.md) · [Lema de coste](replication/cost_hypothesis.md) · [Revisión de 19 trabajos](literature/README.md) · [Nuevas secciones en inglés](docs/external-results.md)

Se evaluaron 36 programas anteriores al proyecto con 82 variantes del intérprete propio en JFLAP 7.1. En 5 966 de los 6 806 pares ambas ejecuciones terminaron. Al comparar las configuraciones intermedias se distinguieron **20 pares adicionales** respecto del último registro completo. Los 20 se concentran en un programa. Ambos observadores detectaron 47 variantes distintas. La [tabla de palíndromos estudiada](source_case/README.md) tenía dos contraejemplos mínimos. Los 20 casos adicionales se conservaron al cambiar una regla para corregirla.

El alcance de cada observación queda especialmente claro en 12 ejecuciones de concatenación. Una alteración cambió el estado físico durante la búsqueda y mantuvo todas las configuraciones lógicas. Se predijo y verificó una diferencia de 56 transiciones de JFLAP por cada selección anticipada de una regla con la misma acción.

## Resultados de la segunda etapa

[Borrador de métodos, resultados y limitaciones para el manuscrito en inglés](docs/manuscript-results.md)

[Demostración matemática en PDF](proof/demostracion.pdf) · [Verificación en Lean](proof/README.md) · [Alfabetos finitos](alphabet/README.md) · [Comparación de tres intérpretes](comparison/README.md) · [Cintas y estados paso a paso](observables/README.md)

La MTU conserva el mismo XML. Un compilador traduce cualquier alfabeto lógico finito de etiquetas Unicode a bloques físicos. Una etiqueta como `fin de palabra` ocupa una celda lógica. Se comprobaron 170 casos y 345 fronteras lógicas sin discrepancias. Para obtener la entrada de ejemplo, ejecutar `python alphabet/blocks.py alphabet/example.json` y pegar la cadena resultante en la cinta 1. El formato extendido está pensado para la simulación automática.

Se ejecutaron en JFLAP 7.1 las tres implementaciones sobre 19 máquinas fuente y 877 pares de máquina y palabra con L/R. Coincidieron con la referencia en los 877 veredictos y las 2 210 configuraciones observadas por modelo.

| Intérprete | Cintas | Transiciones totales | Mediana por caso |
| --- | ---: | ---: | ---: |
| Prototipo del estudio | 4 | 120 896 | 96 |
| Revisión de Rico Espluga | 4 | 482 156 | 492 |
| CS 154 | 1 | 4 170 464 | 3 998 |

Además se compararon 32 pares con S. CS 154 necesitó una traducción a R y L. Se alinearon sus pasos auxiliares y se obtuvieron 64 configuraciones de la máquina fuente por intérprete, todas coincidentes. El recuento de transiciones depende del formato, del alfabeto, del número de cintas y del programa. No mide velocidad en segundos. El control negativo de una escritura incorrecta seguida de restauración produjo el mismo veredicto y la misma cinta final en los tres modelos. El seguimiento intermedio localizó el fallo en el primer paso en los tres.

La prueba matemática cubre las fases del XML y la compilación por bloques para entradas bien formadas. Lean 4.12 comprueba las proposiciones abstractas de simulación y geometría de bloques. Un cotejo independiente examinó las 18 000 combinaciones locales de fase y símbolos en el XML. La fórmula exacta de coste del prototipo coincidió con 3 745 conteos observados en conjuntos parcialmente solapados. La implementación de Java y el compilador Python quedan fuera de la prueba mecanizada.

## Un fallo que desaparece

La entrada es `0`. En el primer paso el programa debe escribir `1` sin moverse. En el siguiente escribe `0` y acepta. Una variante experimental del intérprete escribe equivocadamente `0` en el primer paso.

| Instante | Referencia | Variante con fallo |
| --- | --- | --- |
| Inicial | 0 | 0 |
| Tras la primera escritura | **1** | **0** |
| Al aceptar | 0 | 0 |

La posición final de la cabeza, el estado, el número de pasos y el registro de movimientos `SS` también coinciden. El cotejo intermedio localiza la primera discrepancia en la celda cero del paso uno. [Programa](examples/recovery.json) y [trazas medidas](results/recovery.tsv).

## Abrir el ejemplo de clase

1. Abrir [mtu.jff](model/mtu.jff) en JFLAP 7.1. Elegir *Input → Step*.
2. Pegar una de las cadenas completas en la primera cinta y dejar vacías las otras tres.
3. Observar la simulación al entrar a `READY`, `ACCEPT` o `REJECT`. Cada paso de la máquina simulada requiere varias transiciones de la universal.

| Palabra | Contenido inicial de la cinta 1 | Resultado en este prototipo |
| --- | --- | --- |
| `0101` | `i0101p00Nr00c00R01Nr01c00R01Nr01c11R10Ae` | Acepta en q3, 2 pasos simulados y 90 transiciones de la MTU |
| `0000` | `i0000p00Nr00c00R01Nr01c00R01Nr01c11R10Ae` | Se detiene sin aceptar en q2, 4 pasos simulados y 250 transiciones de la MTU |

El programa de la lámina entra al estado final con entrada pendiente. El lenguaje de esa máquina es `0⁺1{0,1}*`. Exigir exactamente `0⁺1` requeriría otra regla que comprobara el blanco. Esta implementación mantiene los nombres y la semántica de los estados mediante una tabla binaria. El formato de entrada cambia con respecto a las máquinas anteriores.

## Reproducir la evaluación

Se probaron Python 3.12.14, JDK 21 y JFLAP 7.1 en Windows. Python solo usa la biblioteca estándar. El JAR se obtiene por separado de [JFLAP](https://www.jflap.org/). Los comandos se ejecutan en la raíz del repositorio. El ejemplo de PowerShell presupone la distribución local del curso y permite sustituir la ruta del JAR.

```powershell
$jar = (Resolve-Path -LiteralPath '..\Listas de ejercicios\1er Lista\JFLAP7.1.jar').Path
python tools/test_study.py -v
python tools/machine.py examples/slide225.json 0101
python tools/study.py "$jar" --out run
```

Usar el ejecutable de Python 3.12 si `python` apunta a otra versión. Para regenerar el modelo ejecutar `python tools/build.py`. El experimento verifica que el modelo versionado coincide con el generador. Para una ejecución breve añadir `--base-only`. Para convertir una máquina ordinaria simple ejecutar `python tools/import_jff.py maquina.jff 0101`. Para la palabra vacía omitir el último argumento.

La [referencia](tools/machine.py) ejecuta la función de transición directamente. El [lector Java](tools/TraceJflap.java) ejecuta el JFF en el motor real de JFLAP. El [experimento](tools/study.py) compara ambas secuencias, genera los cambios experimentales en una carpeta temporal y guarda los resultados. No necesita red durante la ejecución.

## Estado del trabajo

En la ejecución de referencia hubo **759 casos y 2 491 observaciones sin discrepancias**. Se detuvieron 744 ejecuciones. Las otras 15 aportan prefijos de 20 pasos y quedan inconclusas. En las 511 palabras de la lámina, la máquina aceptó 247 y se detuvo sin aceptar en 264. Hay además 13 014 ejecuciones con fallos inyectados y resultados separados por familia. Ver [resumen](results/summary.json).

La sección anterior describe el piloto inicial. Sus casos se reutilizan parcialmente en la segunda etapa. No se han sumado como muestras nuevas. La tercera etapa amplía los programas y las clases de defecto e incluye una revisión dirigida. La cuarta etapa incorpora un segundo estudio de mutaciones con otra codificación. Queda pendiente una réplica por otro equipo. No se ha enviado el artículo. Se excluyeron expedientes, entregas, transcripciones, enlaces privados de Classroom y binarios de terceros.
