# III-225. Qué se puede demostrar con los datos del curso

**El ejemplo de clase permite separar dos preguntas que producen respuestas opuestas.** ¿Una implementación acepta el lenguaje anunciado por sus autores? ¿Simula fielmente la máquina que se le dio? Para la entrada `0101`, la máquina histórica da el resultado esperado para el lenguaje y discrepa de la máquina docente. Para `0000`, acepta en contra de ambos criterios. Las dos discrepancias se ven en la salida. Por sí solas no demuestran la necesidad de observar configuraciones intermedias.

## Tres predicciones para la misma entrada

1. **Tarea.** Copstein y Melo, informe de 2016, §3.2, p. 4, describen como objetivo las palabras formadas por uno o más ceros y un único uno final. Usamos la pertenencia a `0⁺1` como especificación de la tarea. El texto describe paradas e interrupciones y no define una convención general de estados finales de la máquina simulada.
2. **Máquina docente M.** Las [tres reglas](../examples/slide225.json) son las publicadas. La reconstrucción de III-225 designa q₃ como final. Se exige el primer cero, se atraviesan los ceros siguientes y el primer uno lleva a q₃. Por tanto M acepta `0⁺1{0,1}*`. El programa [exact](../comparison/compare.py) añade una comprobación del blanco. Es otra máquina. Entre las 63 palabras comunes de longitud 0 a 5, los veredictos de las dos tablas cambian en 22.
3. **Intérprete histórico U.** La codificación publicada transmite reglas y palabra sin indicar por separado el conjunto de finales. El XML usa un único estado final de U, ID 20. El [control del XML](course/check.py) verifica que su único arco de entrada es 18 → 20, habilitado por un blanco en la cinta 2 y comodines en las otras tres. Ese arco no distingue q₂ de q₃ en la cinta del estado. Se identifica por ID porque hay dos estados llamados F5. El diagnóstico de la salida por la derecha y de la falta de marca de aceptación ya está en la revisión pública de Rico Espluga, E2 y E3.

| Entrada | Tarea | M, estado y pasos | U, estado y transiciones | Qué se comprueba |
|---|---|---|---|---|
| `0001` | A | A, q₃, 4 | A, F5, 525 | Control positivo publicado |
| `1` | R | R, q₁, 0 | R, C6, 160 | Control sin primera regla |
| `0101` | R | A, q₃, 2 | R, C6, 419 | En M quedan dos símbolos. El informe original ya describe la interrupción de U |
| `0000` | R | R, q₂, 4 | A, F5, 477 | M llega al blanco sin regla. U acepta al salir por la derecha |
| `0` | R | R, q₂, 1 | A, F5, 128 | Testigo mínimo contra ambos criterios |
| `010`, `011` | R | A, q₃, 2 | R, C6, 386 y 397 | Testigos mínimos con discrepancia inversa frente a M |

Las primeras cuatro filas proceden de los [registros del curso](../manuscript/course-notes.md). Las dos últimas se identificaron al ampliar el cotejo. A significa aceptación y R parada sin aceptación. Se cuentan por separado reglas de M y transiciones físicas de U.

## Barrido exploratorio añadido en esta auditoría

Se repitió en JFLAP 7.1 la misma tabla histórica sobre **todas las 511 palabras binarias de longitud 0 a 8**. El [TSV por palabra](course/cases.tsv) incluye los identificadores terminales. No se cambiaron reglas ni se inyectaron defectos. La columna `exact` aplica el predicado matemático a la entrada. Las columnas `direct` e `historical` proceden del motor.

| Tarea | M | U | Palabras | Condición dentro de la cota |
|---|---|---|---:|---|
| A | A | A | 7 | Una o más apariciones de 0 y un único 1 final |
| R | A | R | 240 | Empiezan por 0 y queda al menos un símbolo tras el primer 1 |
| R | R | A | 8 | De uno a ocho ceros sin ningún 1 |
| R | R | R | 256 | Palabra vacía o primer símbolo 1 |

**U discrepa de M en 248 palabras y de la tarea en ocho. M discrepa de la tarea en 240.** En esta cota U acepta exactamente las palabras con uno o más ceros y un 1 opcional al final. Cambiar de criterio puede convertir una aparente mejora en un deterioro. Hacer coincidir un intérprete con M elimina los 248 desacuerdos de simulación y conserva los 240 errores de M respecto de la tarea. Para satisfacer ambas exigencias hay que especificar la tabla que comprueba el blanco y después evaluar su simulación.

La palabra vacía se codificó dejando vacío el campo tras el separador. Su admisibilidad no está explicitada en el informe. Si se excluye, se reduce en uno la última fila y permanecen las discrepancias. El barrido es posterior al descubrimiento de los testigos. Caracteriza esta tabla y este dominio, sin extrapolación a otros programas o a longitud ilimitada.

### Repetición y controles

Desde la raíz del repositorio, con Python 3.12, Java 21 y el JAR local de JFLAP 7.1, ejecutar el [script autónomo](course/check.py). El archivo Java se crea en un directorio temporal. Las rutas de ejemplo son relativas y se sustituyen por la ubicación local de las dependencias.

```powershell
python -B research-audit/course/check.py --jar ../external/JFLAP7.1.jar
```

Sin `--original` el programa obtiene exclusivamente el XML público fijado en la [nota bibliográfica](../manuscript/course-notes.md). Para trabajar sin red se añade `--original ../external/original.jff`. Por defecto contrasta el TSV completo byte por byte. La opción `--out ../replica-225.tsv` escribe un archivo nuevo. Las opciones `--direct` y `--compatible` admiten los dos JFF docentes originales del cotejo, comprobados por huella.

- Se ejecutaron dos rutas en Java. La primera usó la pareja de archivos del aula. La segunda reconstruyó M desde las tres reglas y convirtió los 35 bloques vacíos del XML histórico a estados, conservando 89 transiciones. Las dos produjeron el mismo TSV. Esto no prueba equivalencia general de JFLAP 6.4 y 7.1.
- Un segundo ejecutor en Python interpretó los bloques del XML publicado directamente. Coincidió con Java en estado terminal, ID, veredicto y transiciones de U en las 511 entradas. Ambos comparten el codificador, controlado contra las dos cadenas impresas del informe. M se contrastó con un predicado independiente y su conteo de pasos. Cualquier ambigüedad de sucesores o exceso del límite de 10 000 transiciones aborta la prueba. No hubo cortes.
- Se fijaron las huellas del JAR y de los JFF en el script. El SHA-256 de [cases.tsv](course/cases.tsv) es `bb4f31b6d480f2c636f100c928fccb25f1c6f7bf04954eee87c8baf08661f720`. Importar `word` como texto para conservar ceros iniciales. `lambda` designa la palabra vacía.

## Procedencia y alcance de los créditos

| Fuente | Aportación documentada | Límite de atribución |
|---|---|---|
| Copstein y Melo | Máquina histórica de cuatro cintas, formato, ejemplo 2, tabla, `0001` y la interrupción de `0101`. El [informe y la revisión del JFF](../manuscript/course-notes.md) están identificados por separado | La designación de q₃ como final de la fuente corresponde a la reconstrucción docente |
| Gabriel Hurtado Avilés y el curso de ESCOM | Selección de dos modelos para la Práctica 9, explicación de la codificación, cotejo de M y U, documentación de los dos sentidos de discrepancia e indicación sobre S. [Procedencia](../docs/procedencia.md) y [mapa de folios](../manuscript/course-notes.md) | Hay continuidad documental desde 2024 para la elección de modelos. La indicación de 2026 no fecha cada corrección ni establece prioridad entre entregas. Los datos tampoco miden aprendizaje |
| Rico Espluga | [Revisión pública 8531d57](../comparison/README.md), §§3, 5 y 7 de su informe. Diagnóstico, implementación revisada y experimentos propios. Se reserva q₂ final, se permutan los códigos de q₂ y q₃ para conservar la identidad lógica y se añade S mediante `000` en el campo de movimiento | El informe ya reproduce los cuatro casos, compara dos tablas en 12 corridas y comunica 893 pruebas de la Lista 7 y 2 000 aleatorias. Son recuentos de esa fuente. No se suman aquí ni se atribuyen al profesor |
| Proyecto de investigación | [Generador propio](../tools/build.py), codificación, comparación de modelos, lectura de configuraciones y análisis posterior del cruce de tres criterios | Se consultaron antecedentes. La nueva implementación y las nuevas mediciones deben acreditarse por separado de la revisión previa |

Se comprobó que la copia local de P9 y el [comparador registrado](../comparison/results/summary.json) comparten SHA-256 `84603c60ae027fae9dfc357ec69cf77c8290c9d288591d76efc20efe146943b8`. El control docente archivado contiene 37 corridas, entre ellas 18 verificaciones de veredicto de la práctica. No acredita por sí solo el resultado aritmético de la suma. Las tres reglas de III-225 usan R. La posibilidad de codificar S en la máquina simulada es otra extensión, independiente de estos dos desacuerdos.

## Qué verifican los experimentos ya archivados

- En el subconjunto `slide` de [paired.tsv](../comparison/results/paired.tsv), las mismas 511 palabras producen 247 aceptaciones y 264 paradas sin aceptación de M. Las 749 reglas ejecutadas y las 511 configuraciones iniciales dan **1 260 vistas lógicas por intérprete**. Se cruzaron las [observaciones](../observables/results/observations.tsv) y las [filas del libro](../rodger/results/cases.tsv). No hubo discrepancias con M en ese subconjunto. Para III-225 los costes físicos suman 53 436 en el prototipo, 91 284 en Rodger y Finley, 219 373 en Rico Espluga y 1 738 421 en CS 154. Los formatos de arranque difieren.
- Los 511 casos están dentro de los 877 pares L/R, con 2 210 vistas por modelo. El [experimento de configuraciones](../observables/README.md) verifica estado, cinta y posición reconstruida. La [extensión de Rodger y Finley](../rodger/README.md) añade el cuarto modelo y reutiliza los resultados de los tres anteriores. Los 32 pares con S se separan porque CS 154 requiere expansión. Los 83 pares externos del libro incluyen seis prefijos limitados a 32 pasos. La copia histórica de Copstein y Melo queda fuera de esos cuatro modelos.
- El [lote de CS 154](../comparison/results/batch.tsv), líneas 55 y 56, contiene etiquetas R para `ad` y `bb`. El oráculo y el modelo dan A al cabo de una regla. Discrepan las etiquetas bajo la convención de aceptación usada. Hay que establecer qué convención se pretendía antes de imputar el error al programa.
- El [caso de palíndromos](../source_case/README.md) constituye evidencia externa diferente. La tabla publicada de Morphett falla frente a la propiedad de ser palíndromo en [52 falsos positivos y 10 falsos negativos](../source_case/results/cases.tsv). Cambiar el destino de la línea 37 elimina esos 62 desacuerdos en la cota y existe un [argumento por invariante](../source_case/invariant.md) para la variante. Es una discrepancia del programa fuente, ajena a III-225. Los 511 ejemplos de ese estudio corresponden a otra tarea.
- La [escritura restaurada](../observables/results/examples.tsv) es una alteración deliberada del programa. Las [intervenciones en copias de la revisión de Rico](../architecture/README.md) son inducidas por el estudio. No acreditan defectos preexistentes en su archivo.

## Qué afirmación admite la evidencia

Es defendible presentar un **fallo reproducible del ejemplo 2 frente al lenguaje anunciado**, con `0` como testigo mínimo y `0000` como testigo docente. La discrepancia está en la combinación de ejemplo, codificación e intérprete. Para hablar de una infracción del contrato de simulación general hay que fijar qué máquinas admite el formato, cómo identifica finales, qué ocurre al encontrar el blanco y qué constituyen aceptación, rechazo y corte. Si se permite variar libremente el conjunto final, dos máquinas con idénticas reglas y distinto conjunto final pueden requerir respuestas opuestas con idéntica codificación. Ningún intérprete determinista puede recuperar ese dato sin una convención adicional.

Para atribuir un fallo al motor habría que demostrar una desviación respecto de la regla XML habilitada partiendo de la misma configuración física. El cotejo del XML respalda el comportamiento observado. Para sostener que la inspección interior descubrió un defecto natural invisible a la salida todavía haría falta un programa sin alterar, una primera configuración divergente bajo semántica compartida, un control independiente de decodificación y una salida completa que vuelva a coincidir. Los dos testigos docentes ya difieren al terminar.
