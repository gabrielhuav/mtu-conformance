# Cotejo exhaustivo de los micropasos del JFF

El [comprobador](check_xml.py) lee directamente [el modelo de cuatro cintas](../model/mtu.jff). Su especificación es una función parcial escrita a partir de las fases del [diseño](../docs/diseno.md). No importa el generador, el codificador ni el oráculo de ejecución. No usa datos de las corridas de referencia para decidir si un efecto es correcto.

## Reproducción

Con Python 3.12 y su biblioteca estándar, ejecutar desde la raíz del repositorio.

```text
python proof/check_xml.py --verify-report
```

El programa relee la tabla, realiza el cotejo y genera en memoria 54 variantes. Al final contrasta el informe reconstruido con [check_report.json](check_report.json) byte por byte. Devuelve cero si todo coincide. El primer error detiene el cotejo. Se puede pasar una ruta alternativa como argumento posicional sin modificar los archivos. Ejecutar sin opciones omite la comparación del informe. La opción `--write-report` lo regenera únicamente para el modelo del repositorio.

## Proposición comprobada

Fijada la interpretación local indicada a continuación, para toda fase y toda cuádrupla de símbolos de los alfabetos declarados, las guardas del XML habilitan a lo sumo una transición. La transición existe exactamente cuando la función `specification` está definida. En ese caso coinciden la fase de destino, los cuatro símbolos que quedan en las celdas leídas y los cuatro desplazamientos de cabeza.

| Cinta | Símbolos admitidos | Tamaño |
| --- | --- | ---: |
| C1, programa | blanco, `i p r e c 0 1 X B L R S A N` | 15 |
| C2, datos | blanco, `0 1 X m` | 5 |
| C3, estado | blanco, `0 1` | 3 |
| C4, movimientos | blanco, `L R S` | 4 |

El XML vacío en lectura o escritura representa el blanco físico. El carácter `B` de C1 codifica ese blanco en la máquina simulada. `~` en lectura abarca el alfabeto completo de la cinta. En escritura conserva el símbolo leído en esa misma cinta. Se escribe antes de desplazar las cabezas. Se interpretan L, S y R como −1, 0 y +1. Cada celda no visitada conserva su valor por definición del micropaso. La orientación y el origen global de cada cinta forman parte del argumento de simulación.

El lector exige una máquina plana de cuatro cintas, etiquetas e identificadores únicos, extremos conocidos y un campo de lectura, escritura y movimiento por cinta. Solo INIT es inicial y solo ACCEPT es final. ACCEPT y REJECT carecen de salidas. Los demás estados tienen al menos una lectura habilitada. La posición gráfica de los nodos carece de efecto en el cotejo.

Para cada fila se expande el producto de las guardas. Una segunda fila para la misma fase y lecturas se rechaza incluso si el efecto coincide. Cada posición de la función parcial se compara con una llamada independiente a la especificación. Para cada escritura omitida en esa función se exige que la celda conserve su valor. Para cada movimiento omitido se exige desplazamiento cero.

| Obligación | Fases |
| --- | --- |
| Colocar y borrar la marca, copiar y volver al origen de datos | INIT, COPY, HOME |
| Cargar los bits, rebobinar y distinguir A de N | LOAD, RESET_A, RESET_N |
| Distinguir registro y fin, comparar identificador y símbolo leído | READY, NEXT, MATCH, READ |
| Saltar el resto del registro o preparar la escritura tras rebobinar | SKIP, REWIND, BACK |
| Decodificar la escritura, mover C2 y registrar el movimiento en C4 | WRITE, MOVE |
| Sustituir los bits y decidir si continuar o aceptar | UPDATE |
| Volver al delimitador del programa y cruzar la cabecera | RETURN, HEADER |
| Mantener vacía la función de transición | ACCEPT, REJECT |

El dominio tiene 20 × 15 × 5 × 3 × 4 = **18 000 contextos locales**. El modelo registrado cubre 6 838 con sus 100 filas y deja 11 162 sin transición. Se incluyen lecturas inalcanzables desde entradas bien formadas. Una lectura sin transición describe un punto fuera del dominio de la función parcial. El rechazo observable del programa corresponde específicamente a REJECT.

## Controles negativos

En WRITE hay 16 pares de símbolo físico anterior y código solicitado, cada uno con tres sustituciones incorrectas. En MOVE hay tres direcciones y dos sustituciones por dirección. En cada variante de movimiento también se altera la letra escrita en C4 para conservar la coherencia interna de la traza. El comprobador vuelve a interpretar el XML de cada variante. Solo contabiliza una detección si discrepa el efecto de una lectura habilitada. El informe enumera las 48 + 6 variantes detectadas.

Esta prueba estática examina todos los contextos locales. La [evaluación dinámica](../docs/estudio.md) depende de las ejecuciones que se hayan seleccionado y de qué diferencias resulten observables. Sus recuentos de detección responden a preguntas distintas.

## Límites

La verificación depende de la especificación escrita a mano, del lector, de la semántica asumida y del entorno Python. La huella SHA-256 identifica el archivo. El argumento inductivo debe justificar la gramática, la sincronización de los códigos de ancho fijo, el progreso entre fronteras y la relación con la máquina fuente. Quedan fuera del cotejo local el comportamiento del motor Java, la representación de la cinta infinita, el procesamiento de entradas mal formadas y cualquier extensión de alfabeto.
