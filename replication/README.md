# Programas externos y clases nuevas de error

[Protocolo fijado en f02f937](https://github.com/gabrielhuav/mtu-conformance/blob/f02f937/replication/plan.md) · [Control de la tarea original](baseline.md) · [Resultados por par](results/pairs.tsv) · [Primera diferencia y recuperación](results/witnesses.tsv) · [Resumen](results/summary.json)

**Resultado principal.** Entre 5 966 pares terminados, observar todos los pasos distinguió 20 pares más que comparar la última configuración con su historial. Esos 20 pares proceden de un solo programa y de cinco variantes que también se detectan con otras entradas al final. En esta batería la observación de cada paso ayuda a localizar y documentar diferencias transitorias. No aumenta el total de variantes distintas detectadas.

## Muestra y ejecución

Se usaron [34 programas históricos](../external_suite/README.md) y [dos programas de Morphett](baseline.md), 83 combinaciones de programa y entrada. Los programas proceden de terceros y no se usaron para diseñar el prototipo. Los adaptadores, la selección y la ejecución son del mismo equipo. El conjunto contiene muchos programas pequeños emparentados, con un solo caso por tabla de Busy Beaver y varios por tarea de Morphett.

El intérprete limpio coincidió con las [1 140 vistas directas](results/baseline.tsv) de los 83 casos, incluidos seis prefijos acotados. Cada variante modifica una sola transición de la MTU propia. Las 54 del piloto se conservan y se añaden 28. Se ejecutaron 82 × 83 = 6 806 pares en JFLAP 7.1. Hubo 840 pares sin una comparación terminal válida al alcanzar alguno de los lados 32 pasos simulados. En 564 de esos pares ya se veía una diferencia en el prefijo común. El máximo de 100 000 transiciones internas por ejecución nunca se agotó. El piloto anterior también tuvo 840 cortes por coincidencia numérica y utilizó máquinas y límites distintos.

## Información frente a frecuencia

| Observación | Pares con diferencia | Variantes detectadas al menos una vez |
| --- | ---: | ---: |
| Veredicto | 1 003 | 39 |
| Veredicto, estado, cabezal y cinta finales | 1 777 | 47 |
| Terminal anterior más contador e historial de movimientos | 1 787 | 47 |
| Inicial, cada cuatro pasos y terminal | 1 805 | 47 |
| Inicial, cada dos pasos y terminal | 1 807 | 47 |
| Cada paso excepto la vista inicial, conservando la terminal | 1 807 | 47 |
| Todas las vistas | 1 807 | 47 |

El incremento de 774 al observar la configuración final es mayor que el de 20 al pasar del último registro completo a todos los registros. El historial de movimientos ya contiene información del pasado. La ventaja sobre una configuración terminal sin historial es 30. Tomar vistas cada dos pasos igualó el seguimiento completo en esta batería. El ejemplo de restauración del piloto explica por qué esa igualdad no es general. Se comparan selecciones sobre las mismas trazas almacenadas. No se midió el ahorro de tiempo de capturar menos vistas.

| Programa o familia | Pares concluyentes | Cortes | Terminal completo | Todos los pasos | Diferencia |
| --- | ---: | ---: | ---: | ---: | ---: |
| Busy Beaver, dos estados | 751 | 69 | 120 | 120 | 0 |
| Busy Beaver, tres estados | 1 811 | 157 | 381 | 381 | 0 |
| Concatenación | 960 | 516 | 432 | 432 | 0 |
| Palíndromos | 2 444 | 98 | 854 | 874 | 20 |

| Fase alterada | Variantes | Concluyentes | Cortes | Terminal completo | Todos los pasos |
| --- | ---: | ---: | ---: | ---: | ---: |
| COPY, copia de la entrada | 6 | 462 | 36 | 140 | 152 |
| LOAD, carga del estado inicial | 2 | 154 | 12 | 77 | 77 |
| READ, selección por lectura | 16 | 1 096 | 232 | 257 | 263 |
| UPDATE, actualización del estado | 4 | 266 | 66 | 255 | 255 |
| WRITE, escritura del piloto | 48 | 3 636 | 348 | 778 | 780 |
| MOVE, movimiento del piloto | 6 | 352 | 146 | 280 | 280 |

En doce pares la primera diferencia apareció al copiar la entrada. Otros seis corresponden a una decisión equivocada de lectura y dos a una escritura. En `pal_0` con `copy_0_1`, el modelo alterado empieza con 1 y la referencia con 0. Al finalizar, ambos aceptan al tercer paso con la cinta vacía y la misma trayectoria RLS. El [archivo de testigos](results/witnesses.tsv) permite revisar cada uno de los 20 pares.

## Qué pudo observarse al ejecutar el XML

La [instrumentación posterior de las transiciones](coverage/README.md) distingue una variante que nunca se activó de otra que cambió el recorrido físico. Del total de 82 variantes, 32 no se activaron, dos solo se activaron en pares acotados y 48 se activaron en al menos un par que terminó por ambos lados. De estas últimas, 47 produjeron diferencias lógicas en algún par concluido.

```mermaid
flowchart TD
    A["6 806 pares"] --> B["5 966 terminados"]
    A --> C["840 con corte"]
    B --> D["4 147 sin activar la fila"]
    B --> E["1 819 con cambio físico"]
    E --> F["1 787 visibles al final"]
    E --> G["20 visibles solo en vistas intermedias"]
    E --> H["12 con la misma trayectoria lógica"]
    C --> I["564 con diferencia de prefijo"]
    C --> J["276 sin diferencia observada"]
```

Los 12 pares que conservan la trayectoria lógica usan la tarea de concatenación. En ellos la MTU alterada ejecuta una regla anterior con idéntico efecto. El [análisis del coste](cost_hypothesis.md) muestra cuándo se puede distinguir ese recorrido físico sin atribuirle una diferencia semántica.

## Comprobación posterior sobre palíndromos

El [análisis de la tabla publicada](../source_case/README.md) encontró una discrepancia entre su comportamiento y su objetivo. El contraste principal usa la tabla sin modificar. Para comprobar si ese problema explica los 20 pares adicionales se repitió la evaluación con un cambio local de destino en la regla de la línea 37.

Primero se ejecutaron 511 palabras con cada versión de la tabla en la MTU limpia. Coincidieron los veredictos y los pasos con el intérprete independiente del formato original. Las 7 386 vistas de la versión publicada y las 8 194 de la propuesta también coincidieron con la referencia de cinta densa. Cada versión mantuvo su propio comportamiento. La primera incumplió la especificación de palíndromo 62 veces y la segunda ninguna en ese intervalo.

Después se repitieron las 82 mutaciones del intérprete sobre las mismas 31 palabras de longitud 0 a 4 con la tabla enmendada. De los 2 542 pares por versión, 2 442 finalizaron en ambas versiones. Dos solo completaron la versión publicada. Para una comparación emparejada se restringieron las dos columnas al conjunto común.

| Criterio en los 2 442 pares comunes | Tabla publicada | Cambio local |
| --- | ---: | ---: |
| Terminal completo | 852 | 844 |
| Todos los pasos | 872 | 872 |
| Pares con diferencia únicamente intermedia | 20 | 28 |

Los 20 originales reaparecen y se añaden ocho. El fenómeno persiste al corregir la regla. Esta [prueba de sensibilidad](sensitivity/summary.json) es posterior al hallazgo. No es otra muestra independiente ni una tercera familia de programas. Ver [datos](sensitivity/fixed_pairs.tsv) y [argumento de corrección](../source_case/invariant.md).

## Cómo repetir

Se usaron Python 3.12, JDK 21 y JFLAP 7.1. Desde la raíz, sustituir el valor de la variable por la ruta del JAR. Los adaptadores leen cuatro tablas públicas de texto con revisiones y SHA-256 fijos. El intérprete de sintaxis directa vuelve a obtener una de ellas o admite una copia exacta con `--source`. Las descargas nunca se ejecutan como código.

```powershell
$jar = 'ruta/al/JFLAP7.1.jar'
python -B -m unittest external_suite.test_import source_case.test_palindrome replication.test_protocol
python -B -m replication.programs
python -B -m replication.study_external $jar --verify
python -B -m source_case.palindrome --verify
python -B -m replication.sensitivity $jar --verify
python -B -m replication.coverage.check --jar $jar --verify
python -B -m replication.cost_check $jar --verify
```

Los modos `--verify` comparan archivos generados en directorios temporales con los depositados. El TSV de pares usa `NA` para una comparación terminal inconclusa. En `ref_end` y `u_end`, READY significa que se alcanzó la cota. La columna `prefix_diff` señala una diferencia en las vistas emparejables, incluso en cortes. La primera diferencia se numera desde cero. Las codificaciones de estados se comparan literalmente, incluidos valores que un fallo de bits puede dejar sin nombre en el programa. Las huellas del [JFF de cada variante](results/variants.tsv) y las de las entradas permiten identificar exactamente lo ejecutado.
