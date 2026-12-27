# Alfabetos finitos en la MTU fija

[Compilador](blocks.py) · [Ejemplo](example.json) · [Pruebas](test_blocks.py) · [Comparación en JFLAP](verify.py) · [Resultados](results/summary.json)

Una MT determinista de una cinta puede usar un alfabeto finito de etiquetas Unicode. El compilador la traduce a una MT física que solo necesita `0`, `1` y el blanco real. El codificador existente [machine.py](../tools/machine.py) prepara la entrada del mismo [intérprete de cuatro cintas](../model/mtu.jff). El nombre y la longitud en caracteres de las etiquetas quedan fuera del intérprete.

## Un ejemplo completo

La palabra de [example.json](example.json) tiene dos símbolos, `α` y `fin de palabra`. El segundo ocupa una única celda lógica. En este ejemplo el blanco se llama `□`. Cada celda ocupa tres posiciones físicas.

| Símbolo lógico | Bloque físico |
| --- | --- |
| □ | Tres blancos reales |
| α | 001 |
| β | 010 |
| X | 011 |
| fin de palabra | 100 |

Desde la raíz del repositorio, con Python 3.12 y JDK 21, se pueden inspeccionar la palabra codificada, el programa físico y el contenido completo de la cinta 1.

```powershell
python alphabet/blocks.py alphabet/example.json --emit word
python alphabet/blocks.py alphabet/example.json --emit physical
python alphabet/blocks.py alphabet/example.json --emit map
python alphabet/blocks.py alphabet/example.json
```

La primera orden imprime `001100`. Para ejecutar el programa en JFLAP 7.1, pegar la salida completa de la última orden en la cinta 1 y dejar las otras tres vacías. La misma entrada se encuentra en la fila `unicode` de [inputs.tsv](results/inputs.tsv). El estado inicial es `inicio` y el estado final es `acepta`. La secuencia de movimientos lógicos es `LRRRS`. La cinta 4 registra movimientos físicos.

| Tras el paso lógico | Estado | Cabeza lógica | Celda −1 | Celda 0 | Celda 1 | Celda 2 | Pasos físicos acumulados |
| ---: | --- | ---: | --- | --- | --- | --- | ---: |
| 0 | inicio | 0 | □ | α | fin de palabra | □ | 0 |
| 1 | izquierda | −1 | □ | X | fin de palabra | □ | 9 |
| 2 | vuelta | 0 | β | X | fin de palabra | □ | 18 |
| 3 | marca | 1 | β | □ | fin de palabra | □ | 27 |
| 4 | derecha | 2 | β | □ | α | □ | 36 |
| 5 | acepta | 2 | β | □ | α | X | 42 |

Para esta palabra se midieron **5 pasos lógicos, 42 pasos físicos y 95 969 transiciones de la MTU**. El programa físico tiene 73 estados y 111 reglas. Los tres contadores miden operaciones distintas.

## Contrato de entrada

- `alphabet` enumera sin duplicados todas las etiquetas de la cinta, incluido el blanco elegido en `blank`. Las etiquetas son cadenas no vacías y se comparan literalmente. Una `é` precompuesta y una `e` seguida de un acento combinante pueden designar dos símbolos distintos.
- `states`, `start` y `finals` definen los estados, el inicio y el conjunto de aceptación. Una configuración cuyo estado es final acepta de inmediato, incluso si es la inicial.
- `rules` contiene listas de cinco campos en el orden estado, símbolo leído, símbolo escrito, movimiento y destino. Se admiten L, R y S. Se rechazan las claves repetidas y las salidas de estados finales.
- `word` es una lista de símbolos distintos del blanco que pueden repetirse. La lista vacía representa la entrada vacía. Si se omite, se usa dicha lista. La opción `--word` permite sustituirla mediante otra lista JSON.

## Codificación y fronteras

Con un alfabeto Γ, el ancho es `b = max(1, ceil(log₂ |Γ|))`. La etiqueta blanca se representa mediante `b` blancos reales. La letra `B` indica un blanco en la descripción física de una regla. El resto de las etiquetas recibe identificadores de 1 a `|Γ|−1`, en orden de declaración y saltando el blanco, representados en binario con `b` dígitos. Ni el bloque de ceros ni una mezcla de bits y blancos son códigos válidos en una frontera. El compilador presupone entradas bien formadas.

La celda lógica `h` corresponde a los índices físicos desde `hb` hasta `hb+b−1`. En una frontera ordinaria `Qᵢ` la cabeza apunta al primer índice del bloque. Para cada estado no final se leen los `b` símbolos mediante un árbol de prefijos, sin cambiarlos. El último movimiento de lectura es S. Si existe una regla, se escribe de derecha a izquierda, con S en la primera celda. El destino de una regla S ya queda alineado. Para L o R se recorren otras `b` celdas en la dirección indicada.

| Operación | Pasos de la MT física | Posición física tras la operación |
| --- | ---: | ---: |
| Estado inicial final | 0 | 0 |
| Regla S | 2b | hb |
| Regla L | 3b | (h−1)b |
| Regla R | 3b | (h+1)b |
| Regla ausente | b | hb+b−1 |

Cuando falta una regla para una etiqueta válida, el árbol termina en un estado `D_q` sin salidas que identifica el estado lógico de origen. Por ejemplo, `DQ0` corresponde a `Q0`. La llegada a ese estado físico en fase `READY` es interna. La posterior fase `REJECT` produce la frontera lógica de rechazo, sin añadir un paso lógico ni cambiar la cinta. El cociente entero redondeado hacia abajo recupera el índice lógico incluso si es negativo. Para `b=4` y cabeza física `−1`, la cabeza lógica queda en `−1`.

## Validación

```powershell
$jar = (Resolve-Path -LiteralPath '..\Listas de ejercicios\1er Lista\JFLAP7.1.jar').Path
python alphabet/test_blocks.py -v
python alphabet/verify.py "$jar" --out run/alphabet
```

Las nueve pruebas unitarias incluyen ida y vuelta para alfabetos de hasta 257 etiquetas, celdas con índices negativos, rechazo de bloques inválidos, estados de rechazo, caminos compartidos y un error de escritura que desaparece antes de la aceptación.

El experimento con el JAR incluye las 165 combinaciones de símbolo leído, símbolo escrito y dirección para tamaños de alfabeto de 1 a 5, mediante máquinas de un paso. Se añaden cinco casos con etiquetas Unicode y compuestas, entrada inicial en estado final, rechazo directo y rechazos tras cruzar ambos extremos de la entrada.

[TraceJflap.java](../tools/TraceJflap.java) observa la ejecución del JFF. Al alcanzar un estado lógico se decodifican la cinta, la cabeza, la fase, el estado y los desplazamientos. Se verifica también el patrón físico de lectura, escritura y movimiento. La referencia de [verify.py](verify.py) ejecuta directamente las reglas sobre etiquetas, sin utilizar la tabla de bloques. Cada configuración proyectada se compara con su correspondiente configuración lógica.

La ejecución de referencia produjo **345 fronteras lógicas, sin discrepancias en 170 casos**, con 167 aceptaciones y 3 rechazos. [boundaries.tsv](results/boundaries.tsv) conserva la proyección por caso. [summary.json](results/summary.json) registra las huellas del JAR y del modelo. Los límites experimentales son 100 pasos lógicos, 1 000 físicos y un millón de transiciones de la universal. Al agotarse una cota se interrumpe la evaluación sin atribuir rechazo a la máquina.

Estos datos proceden de programas sintéticos y de límites finitos. Las fórmulas de coste corresponden a la MT física. La búsqueda secuencial de reglas en la MTU puede requerir muchas más transiciones al aumentar el programa físico.
