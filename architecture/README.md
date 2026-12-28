# Transferencia a una MTU de codificación unaria

El [protocolo dadf49c](https://github.com/gabrielhuav/mtu-conformance/blob/dadf49c/architecture/plan.md) fijó 50 intervenciones antes de ejecutar las variantes de esta réplica. La segunda arquitectura es la [revisión de la MTU de Copstein y Melo publicada por Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/practica9/mtu/mtu-corregida.jff). El presente estudio diseñó e inyectó los cambios sobre copias en memoria. Los resultados de esas copias no describen defectos del archivo publicado.

Se ejecutaron en JFLAP 7.1 tanto el [prototipo](../model/mtu.jff) como el intérprete unario sin alterar. En los 83 casos de 36 programas ambos coincidieron con las 1 124 configuraciones lógicas de la referencia directa y con sus desenlaces, incluidos seis prefijos de 32 pasos. En la [réplica anterior](../replication/README.md) se contaron 1 140 registros porque cada uno de los 16 rechazos añadió una lectura de parada sin ejecutar otra regla. Aquí se comprueba esa lectura por separado. Se conservaron los programas originales, incluso las dos entradas en que la tabla de palíndromos discrepa de la tarea matemática. El criterio es ejecutar fielmente la tabla suministrada.

## Hallazgo y denominadores

**La ventaja observada proviene de la configuración inicial.** Entre 1 253 pares puntuables, la salida con veredicto, configuración terminal, número de pasos e historial distinguió 377 pares. Al incluir todas las vistas se distinguieron 379. Ambas observaciones identificaron las mismas 11 variantes. Las dos diferencias adicionales corresponden a la misma entrada vacía de `bb2_0008`.

En la inicialización sobre cinta vacía, borrar la escritura de la fila 14 o de la 17 deja dos ceros contiguos en el bloque, en vez de tres. El decodificador ve un 1 donde debería haber un blanco. En el estado inicial del programa, tanto el blanco como el 1 inducen la misma escritura de 1, desplazamiento a la derecha y destino. Las vistas coinciden desde el paso 1. La ejecución termina tras cuatro reglas con historial RLRR. En este conjunto bastaría añadir la vista inicial al registro terminal para recuperar los dos pares. Este resultado aislado no demuestra una ventaja de inspeccionar pasos interiores. Los [testigos](results/witnesses.tsv) conservan las vistas divergentes y la última vista.

| Intervención en el XML | Pares | Puntuables | Activados y puntuables | Veredicto | Configuración final | Registro terminal | Todas las vistas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Invertir un bit escrito | 1 826 | 404 | 3 | 0 | 2 | 3 | 3 |
| Escribir blanco en su lugar | 1 826 | 497 | 96 | 0 | 84 | 94 | 96 |
| Cambiar el destino de movimiento | 498 | 352 | 280 | 100 | 280 | 280 | 280 |
| Total | 4 150 | 1 253 | 379 | 100 | 366 | 377 | 379 |

Las cuatro últimas columnas cuentan desacuerdos. El número de variantes distintas detectadas fue 4, 10, 11 y 11, respectivamente. Los 50 mutantes se activaron en algún recorrido limpio, con 3 180 pares activados en total. Solo 11 tuvieron alguna activación en pares puntuables. Los 874 pares puntuables sin activación coincidieron por completo. La proporción de detecciones condicionada a terminación y formato válido está sujeta a una selección fuerte, especialmente en las modificaciones de escrituras. Las magnitudes no permiten ordenar las dos arquitecturas por fiabilidad. Se utilizan programas y entradas compartidos con la [réplica del prototipo](../replication/README.md), pero los sitios físicos intervenidos son diferentes.

## Ejecuciones fuera del cómputo terminal

| Clasificación excluyente | Pares | Con diferencia en el prefijo lógico válido |
| --- | ---: | ---: |
| Vista inválida, con independencia del desenlace físico posterior | 2 031 | 0 |
| Atasco sin veredicto ni vista inválida previa | 578 | 34 |
| Límite lógico en la variante, incluida la coincidencia de límites | 270 | 174 |
| Límite lógico solo en la referencia | 18 | 18 |
| Límite físico | 0 | 0 |

Los 2 031 primeros errores de decodificación se distribuyeron entre 1 535 cintas de datos mal formadas, 332 estados sin código permitido, 134 cambios de extensión incompatibles con el observador y 30 cabezales fuera del inicio de bloque. Son infracciones del contrato de observación. Una vista inválida no indica por sí sola cómo habría terminado la máquina fuente. La ejecución física continuó hasta su cierre o su cota, conservando el desenlace por separado. Así, 209 recorridos con alguna vista inválida llegaron a ACEPTA, 1 031 a C6, 529 se atascaron y 262 alcanzaron el límite lógico. No se computó ninguno de ellos como decisión válida.

## Análisis adicional a 64 pasos

Se repitieron por separado los seis casos de concatenación en los que la referencia alcanzó la cota de 32. Las dos bases coincidieron hasta la aceptación, entre 33 y 51 pasos. De los 300 pares hubo 114 puntuables, 138 con vista inválida, 36 atascos y 12 cortes. Los 30 pares activados y puntuables mostraron diferencias tanto en la configuración terminal como en el registro terminal y en todas las vistas. El veredicto distinguió 18. El [suplemento](supplement/summary.json) analiza las mismas seis entradas con mayor presupuesto y no se suma al experimento principal.

## Método y archivos

1. [study.py](study.py) utiliza los casos de [programs.py](../replication/programs.py), verifica las tres huellas SHA-256 y aplica la misma numeración y traducción que [compare.py](../comparison/compare.py). El único final del programa simulado tiene código unario 00. Los bloques de uno, dos, tres y cuatro ceros codifican 0, 1, blanco y X.
2. [Run.java](Run.java) carga copias independientes del DOM XML y las entrega al mismo transductor de JFLAP que utiliza XMLCodec. En cada variante cambia un solo campo. Los [cambios](results/edits.tsv) y [sitios](results/guards.tsv) se numeran desde cero en orden documental. El guion bajo denota el blanco de JFLAP y la tilde el comodín. En una edición de destino se muestran identificadores de estado físico. Durante la [corrida limpia](results/baseline.tsv) se evalúan las guardas antes de avanzar. Solo cuenta una transición ejecutada con sucesor. Se comprueba que todo par sin activación coincida íntegramente con la referencia.
3. Se reutilizan [CompareJflap.java](../comparison/CompareJflap.java) y [Snapshot.java](../observables/Snapshot.java) para los micropasos y las capturas. La primera frontera unaria es B1 → C1 y cada regla termina en M6 → C7. Se comprueba que la lectura en ACEPTA o C6 sea coherente con la última vista. El prototipo produce vistas en READY y ACCEPT, con REJECT como comprobación adicional. Se impone una cota de 100 000 micropasos por ejecución.
4. El [decodificador](../observables/check.py) recupera el estado lógico y los símbolos relativos al cabezal. La posición desde el origen se reconstruye por crecimiento del intervalo representado. El historial se infiere de posiciones consecutivas. Es una medición condicionada a esas convenciones, sin sensor independiente del movimiento unario. El análisis del prefijo termina ante la primera vista inválida. El formato, los veredictos y los cortes permanecen separados.
5. En [pairs.tsv](results/pairs.tsv), `end` describe la lectura de la variante, `raw_end` y `micro` su desenlace físico y el coste hasta ese punto. `invalid_at` indica el micropaso de la primera vista inválida. `views` cuenta configuraciones válidas y `first` numera la primera distinta desde cero. `prefix_diff` solo compara posiciones comunes. `NA` indica que falta una comparación terminal válida. El [resumen](results/summary.json) separa familias y operadores.

## Reproducción

Con Python 3.12, JDK 21 y las copias externas de JFLAP 7.1 y de la revisión unaria [identificadas aquí](../comparison/README.md), ejecutar desde la raíz del repositorio. Los adaptadores consultan las mismas tablas públicas de texto y cachés de la réplica principal. El JFF externo se lee sin escribirlo ni persistir sus versiones alteradas.

```powershell
$jar = '../external/JFLAP7.1.jar'
$rico = '../external/mtu-corregida.jff'
python -B -m unittest architecture.test_study
python -B -m architecture.study --jar $jar --rico $rico --verify
python -B -m architecture.study --jar $jar --rico $rico --supplement --verify
```

La opción `--base-only` limita la ejecución a ambos intérpretes limpios. Sin `--verify`, el comando regenera las tablas en esta carpeta. La verificación compara el texto de los resultados con saltos de línea normalizados.
