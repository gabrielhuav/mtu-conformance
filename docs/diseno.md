# Intérprete de cuatro cintas

Este documento explica el núcleo físico. La [demostración completa en papel](../proof/demostracion.pdf) sustituye al bosquejo inicial. La [extensión por bloques](../alphabet/README.md) permite alfabetos lógicos finitos sin cambiar el JFF. La [comparación experimental posterior](../comparison/README.md) contrasta la revisión de Rico Espluga y CS 154 con el prototipo.

## Alcance y diferencias

Se conservan el objetivo de simular una MT determinista de una cinta y el entorno JFLAP 7.1 de la experiencia docente. La máquina generada tiene 20 estados y 100 transiciones. Es un rediseño con formato propio. No es un parche binario ni un lector directo de cadenas de Copstein y Melo.

| Aspecto | Versión documentada por Rico Espluga | Este prototipo |
| --- | --- | --- |
| Identidad de estado | Índices unarios, inicio q1 y aceptación q2 | Índices binarios de ancho fijo por programa, orden elegido por el codificador |
| Finales | Se unifican en q2, adaptación para el inicio final | Marca de aceptación en el inicio y en cada destino, incluidos finales distintos |
| Datos | Símbolos de longitud variable en la segunda cinta | Una celda física por símbolo con alfabeto fijo |
| Escritura | Copia auxiliar del contenido codificado | Se escribe sobre la celda actual |
| Cuarta cinta | Apoyo a la reescritura | Registro de movimientos para el cotejo |
| Comprobación | La práctica informa veredictos, cintas finales y coste | Estado, cabeza, celdas, fase y movimientos en cada paso simulado |

La tabla compara especificaciones. Para el experimento posterior se ejecutó el JFF de la práctica como dependencia externa sin redistribuirlo. El alfabeto físico fijo y el espacio de la traza son costes de la decisión de diseño. Los recuentos de estados o micropasos de distintas codificaciones no demuestran superioridad.

## Contrato de entrada

Cinta de datos bidireccional, inicialmente blanca salvo la palabra escrita desde la posición cero. La cabeza inicia en cero. El alfabeto físico de trabajo es 0, 1, X y blanco. En la descripción de las reglas, B representa blanco. Los movimientos son L, R y S. El número de estados es arbitrario y finito. Se acepta al entrar en cualquier final, incluso inicialmente. En otro estado, si falta la regla para el símbolo leído, la ejecución termina sin aceptar.

Para n estados, el ancho de cada identificador es el máximo entre 1 y el techo de log₂ n. Se asignan índices desde cero en el orden de la lista de estados y se conservan los ceros a la izquierda. Una bandera A identifica un final y N un estado ordinario.

```text
entrada = i palabra p id_inicial bandera regla* e
regla   = r id_origen c leído escrito movimiento id_destino bandera_destino
palabra = (0 | 1 | X)*
```

No se insertan espacios. En la entrada de la lámina q1, q2 y q3 se codifican con 00, 01 y 10. Una regla que lee 1, conserva el símbolo, avanza a la derecha y lleva de q2 a q3 se representa por `r01c11R10A`.

El [codificador](../tools/machine.py) comprueba estados, símbolos, direcciones, unicidad de reglas y ausencia de salidas desde estados terminales. El [importador](../tools/import_jff.py) admite estados planos de una cinta y blanco XML vacío. Rechaza bloques y comodines. El JFF presupone una cadena bien formada producida por el codificador. Manipular indicadores A/N manualmente puede cambiar el programa. Una verificación de cadenas arbitrarias y una traducción de alfabetos más amplios quedan fuera del prototipo.

## Invariante de simulación

En cada frontera de observación, tras k transiciones de la máquina fuente, se exige lo siguiente.

1. C1 conserva el programa. En READY apunta al principio de la primera regla o al terminador e.
2. C2 contiene las celdas de la máquina fuente con el mismo desplazamiento respecto del origen inicial. Los blancos exteriores se omiten.
3. C3 contiene el código del estado actual, con la cabeza en el primer bit.
4. C4 contiene exactamente k movimientos, en orden. Su cabeza está en la celda siguiente.
5. ACCEPT indica un estado final. REJECT indica que la búsqueda se agotó sin encontrar regla. READY indica que se iniciará la búsqueda. Una frontera REJECT puede seguir a READY sin efectuar otro paso.

**Caso inicial.** INIT instala una marca temporal. COPY copia cada símbolo de la palabra una sola vez. HOME vuelve a la marca, la borra y sitúa la cabeza sobre la celda cero, también para la entrada vacía. LOAD guarda el código inicial y la bandera lleva a ACCEPT o READY tras rebobinar C3. C4 sigue vacía.

**Búsqueda.** MATCH compara códigos de igual ancho. Una diferencia descarta exactamente una regla. Si los códigos coinciden, READ comprueba el símbolo de C2. SKIP, REWIND y NEXT avanzan hasta el siguiente registro restaurando la posición de C3. La gramática reserva A y N como finales de registro. La búsqueda termina porque la tabla es finita. Al llegar a e se entra en REJECT sin cambiar los datos. Por determinismo, una regla seleccionada es la única aplicable.

**Paso simulado.** BACK restablece la cabeza de C3. WRITE actualiza solo la celda actual, MOVE aplica el desplazamiento y añade un símbolo a C4, UPDATE sustituye los bits del estado. Un destino final conduce a ACCEPT. En los demás casos RETURN vuelve al delimitador p y HEADER salta la cabecera. Al rebobinar C3 vuelve a cumplirse el invariante para k+1.

**Alcance del argumento.** Es un bosquejo inductivo para las entradas del codificador. Queda pendiente demostrar mecánicamente que el XML y el motor implementan todas las condiciones, incluidas las extensiones de cinta. Los experimentos no establecen equivalencia universal.

## Coste bajo el modelo abstracto

Si m es la longitud de la palabra, b el ancho de estado y r el número de reglas, la preparación requiere O(m+b) transiciones. Una búsqueda y el retorno recorren como máximo O((r+1)(b+1)) celdas y transiciones por paso de la fuente, incluido el rebobinado de los códigos. La actualización de C2 usa una escritura y un movimiento independientemente de la longitud ocupada. C4 consume una celda por paso. Estas cotas cuentan transiciones de la máquina abstracta. Java, la representación interna de JFLAP y la captura de configuraciones tienen costes adicionales.
