# Tres intérpretes de máquinas de Turing en JFLAP 7.1

Se ejecutaron el [prototipo de este repositorio](../model/mtu.jff), la revisión de Copstein y Melo de [Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) y el [modelo de CS 154](https://github.com/lyhng/universal-tm/tree/1ddbfb780541eb80e6a4495e223e36cb0e985773). Los archivos de terceros se leyeron sin modificar. El experimento mide fidelidad del veredicto, número de pasos simulados y transiciones que ejecuta cada intérprete.

## Resultado en el dominio común

En los **877 pares de máquina y palabra** con movimientos L/R, los tres intérpretes coincidieron con la máquina ordinaria en el veredicto y el número de pasos simulados. Se observaron 442 aceptaciones y 435 paradas sin aceptar. Las 19 máquinas ordinarias ejecutaron en conjunto 1 333 pasos. Ninguna simulación agotó el límite.

| Modelo | Cintas | Símbolos iniciales acumulados | Micropasos totales | Mediana por par | Máximo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prototipo con traza | 4 | 53 987 | 120 896 | 96 | 1 171 |
| Rico Espluga | 4 | 82 724 | 482 156 | 492 | 3 015 |
| CS 154 | 1 | 87 664 | 4 170 464 | 3 998 | 37 998 |

Un micropaso es una transición del intérprete en JFLAP. Cuenta la inicialización y el trabajo para producir el resultado. En cada uno de los 877 pares, el prototipo realizó menos micropasos. Las razones de los totales de Rico Espluga y CS 154 frente al prototipo fueron 3,99 y 34,50. La longitud codificada, los alfabetos, la organización de la cinta y los bloques de CS 154 también cambian. Estas cifras caracterizan las implementaciones completas sobre esta batería. No miden segundos de ejecución ni aíslan el efecto de la arquitectura.

**Sensibilidad al conjunto de entradas.** En 357 casos la máquina ordinaria no pudo aplicar una primera regla. Al retirarlos, quedan 520 pares con 94 673, 380 691 y 3 682 553 micropasos respectivamente. Si además se excluye la máquina que motivó el diseño, quedan 265 pares con 56 855, 217 652 y 2 242 769 micropasos. Estos subconjuntos se solapan con la batería principal.

| Programa | Palabra | Resultado | Pasos de M | Prototipo | Rico Espluga | CS 154 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| III-225 | `0101` | A | 2 | 90 | 401 | 3 713 |
| III-225 | `0000` | R | 4 | 250 | 688 | 5 917 |
| Ejemplo de CS 154 | `ab` (aquí `01`) | A | 4 | 151 | 563 | 4 654 |

### Baterías

| Grupo | Máquinas | Pares | Construcción |
| --- | ---: | ---: | --- |
| `slide` | 1 | 511 | [Lámina III-225](../examples/slide225.json). Todas las palabras binarias de longitud 0 a 8. Se acepta al encontrar el primer 1 tras uno o varios ceros, incluso con sufijo. |
| `tour` | 1 | 63 | Ejemplo de CS 154. Se usa 0 para a y 1 para b. El cabezal puede retroceder por el extremo izquierdo. Todas las palabras de longitud 0 a 5. |
| `exact` | 1 | 63 | Variante que exige blanco tras el 1. Acepta exactamente `0⁺1`. Todas las palabras de longitud 0 a 5. |
| `acyclic` | 16 | 240 | Entre tres y cinco estados. Cada regla aumenta el índice de estado. Símbolos 0, 1, X y blanco. Semilla 941731. Todas las palabras binarias de longitud 0 a 3 por máquina. |

Cada máquina tiene un único estado final, distinto del inicial y sin salidas. Las entradas pueden estar vacías. La parada en estado no final sin transición aplicable es rechazo. El dominio común evita discrepancias entre aceptar al llegar al estado final y comprobar la condición al detenerse. Los ejemplos terminan por construcción. Los resultados no prueban equivalencia para máquinas arbitrarias o divergentes.

### Movimiento S en una batería separada

En otras 16 máquinas se cubrieron los 16 pares de lectura y escritura sobre `01XB`, donde B denota blanco. Cada máquina intenta escribir, permanecer, releer y restaurar el símbolo inicial. Una segunda entrada por máquina no satisface la primera precondición. Los 32 casos produjeron 16 aceptaciones y 16 rechazos en los tres modelos.

El protocolo de CS 154 solo ofrece L y R. Para ese modelo se compiló cada regla S en una escritura y R hacia un estado auxiliar, seguida de la restauración del vecino derecho sin cambiarlo y L hacia el destino. Se validaron el estado lógico, la cinta final y la posición de la cabeza antes y después de esta expansión en el oráculo de Python. También se ejecutó directamente en JFLAP la máquina expandida. Los 32 pasos simulados de la batería original se convierten en 64 para CS 154. Por ello se mantienen fuera de los 877 pares nativos. El resultado demuestra el comportamiento de la adaptación, sin atribuir soporte nativo de S a CS 154.

## Protocolo y controles

1. [compare.py](compare.py) genera los [35 programas ordinarios](results/programs.json), obtiene la referencia mediante [la cinta dispersa de Python](../tools/machine.py) y escribe un JFF temporal de una cinta por programa. Cada referencia directa también se ejecuta en JFLAP y deben coincidir veredicto y pasos. Para las tres primeras familias se comprueba además el lenguaje esperado.
2. Una misma tabla de transiciones se traduce conservando el orden de sus reglas. En el prototipo, los estados tienen anchura binaria fija y marca de aceptación. Para Rico Espluga se reservan q₁ inicial y q₂ final, con símbolos 0, 1, blanco y X en ese orden. Para CS 154, el inicial se enumera primero, los símbolos se enumeran como blanco, 0, 1 y X, y las reglas siguen el orden origen, leído, destino, escrito y movimiento. Se verifican las cadenas conocidas para `0101` de III-225 y `ab` del enunciado de CS 154.
3. [CompareJflap.java](CompareJflap.java) carga cada JFF por `XMLCodec` y usa `TMSimulator.stepConfiguration`. Solo se inicializa la primera cinta. Copias idénticas de un sucesor cuentan una vez. Una copia de la configuración detenida no cuenta como transición. Dos sucesores físicos diferentes interrumpen la prueba. El límite es 500 000 micropasos. `LIMIT` y una parada fuera del protocolo (`STUCK`) quedan separados del rechazo.
4. Para contar pasos de la máquina simulada se cuentan las salidas efectivas de `MOVE` en el prototipo, `M1` en la revisión de Rico Espluga y el bloque exterior `move_head` (id 6) en CS 154. Cada ruta de aplicación de una regla pasa por ese punto una vez. En CS 154 ambos bloques de salida son finales. Se exige concordancia entre el bloque exterior y el símbolo bajo el cabezal, `A` en el bloque 5 o `R` en el 8. En los otros modelos se comprueban las paradas positivas `ACCEPT` y `ACEPTA` y las negativas `REJECT` y `C6`, respectivamente.

**Calibración externa.** El [lote original de CS 154](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/test/test_batch.txt#L51-L56) tiene 52 casos. Un oráculo adicional decodificó sus programas unarios y evaluó si la máquina estaba en un estado final al detenerse. Los 52 veredictos y conteos de pasos de CS 154 coincidieron con ese oráculo. Se reprodujeron 50 de las 52 etiquetas impresas. En las líneas 55 y 56, `ad` y `bb`, el archivo indica R. La primera letra lleva a un estado final sin salidas. Tanto el modelo como el oráculo devuelven A tras un paso con una letra pendiente. La condición de consumir la palabra completa requeriría otro programa. Esta discrepancia afecta a las etiquetas bajo la semántica indicada. El lote se conserva separado y se muestran todos sus resultados.

El total de 3 720 ejecuciones JFLAP comprende 909 pares por cuatro ejecuciones (M y tres intérpretes), 32 ejecuciones directas del programa expandido y 52 controles de CS 154. El contraste entre intérpretes se limita a veredictos y conteos. No se cotejó entre los tres cada celda de salida ni cada configuración intermedia.

## Reproducción

Usar JFLAP 7.1, Java 21 y Python 3.12 sin paquetes adicionales. La corrida de referencia utilizó Corretto 21.0.4 y Python 3.12.14. Guardar fuera del repositorio el JAR y las copias sin modificar de los siguientes archivos. Los enlaces apuntan a revisiones fijas. Descargar el contenido original mediante *Raw*, evitando conversiones de fin de línea.

- [mtu-corregida.jff de Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/practica9/mtu/mtu-corregida.jff)
- [main.jff de CS 154](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/src/main.jff) y [test_batch.txt](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/test/test_batch.txt). El [enunciado, pp. 1–5](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/S18-Ahmad%20Y-CS154-Project-V2.pdf) define la codificación y salida.

Desde la raíz del repositorio, con las cuatro dependencias en una carpeta hermana llamada `external`, ejecutar en PowerShell

```powershell
python -B comparison/compare.py --jar ../external/JFLAP7.1.jar --rico ../external/mtu-corregida.jff --cs154 ../external/main.jff --batch ../external/test_batch.txt --verify
```

El programa comprueba primero las huellas SHA-256 de los cinco archivos, incluido el JFF local. La opción `--verify` ejecuta el experimento en una carpeta temporal y contrasta los cuatro resultados byte por byte con el directorio de referencia. Para guardar otra corrida, sustituir `--verify` por `--out ../replica`.

- [paired.tsv](results/paired.tsv) conserva una fila por par. Importar `word` como texto para preservar ceros iniciales. `lambda` identifica la palabra vacía. `direct` es el veredicto de M. `steps` y `steps_lr` son los pasos de la fuente y de su adaptación a L/R. Por intérprete se registran veredicto, pasos simulados, micropasos y longitud de la entrada codificada.
- [batch.tsv](results/batch.tsv) contiene la línea original, su etiqueta y los resultados de calibración.
- [programs.json](results/programs.json) conserva las tablas fuente. Cada regla lleva origen, leído, escrito, movimiento y destino.
- [summary.json](results/summary.json) registra huellas, semilla, totales, discrepancias y subconjuntos. `native` reúne únicamente los cuatro grupos L/R. Las claves `native_positive` y `native_positive_no_slide` permiten comprobar la sensibilidad a casos de cero pasos y a III-225.
