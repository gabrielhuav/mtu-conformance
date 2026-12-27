# Protocolo fijado antes de ejecutar las mutaciones externas

**27 de diciembre de 2026.** Base fc2f498. Este plan interno se versiona antes de observar los resultados de esta batería. El piloto ya es conocido. La réplica la realiza el mismo equipo y es exploratoria. No equivale a un registro independiente.

## Preguntas y unidad

1. ¿En qué programas externos una comparación intermedia añade detecciones al cotejo terminal completo, conservando la historia de movimientos del piloto?
2. ¿Qué cambia si solo se conserva el estado semántico terminal, se muestrea cada dos o cuatro pasos o se omite la observación inicial?
3. ¿Qué clases de fallo conducen a desacuerdos visibles y qué parte de la batería queda inconclusa?

La unidad emparejada es una variante de la MTU por un programa y una entrada. También se informarán variantes distintas detectadas y programas afectados. Las entradas de un programa y las variantes que comparten un operador son dependientes. No se estimará prevalencia poblacional ni se tratarán las filas como ensayos independientes.

## Selección previa de programas

- En el [catálogo de Ligocki](https://github.com/sligocki/busy-beaver/tree/094686459c7b46fc7e374dd7bad5ca8a0ecced60), todas las tablas completas de dos o tres estados con tiempo publicado sobre cinta vacía de al menos dos tercios del máximo de la categoría. Se esperan 10 y 24 tablas, respectivamente. Se validarán los pasos y las marcas finales contra la fuente. Cada tabla se ejecuta con la entrada vacía.
- En los [ejemplos de Morphett](https://github.com/awmorp/turing/tree/896a32029b6cfe861ada2501cedb83910b16f525/machines), dos programas deterministas que caben directamente en el alfabeto y tienen entrada binaria. Para `palindrome2`, todas las 31 palabras de longitud 0 a 4. Para `concatenate`, las 18 palabras de la forma 1^i 0^j 1^k, con i y k de 1 a 3 y j de 1 a 2. Se contrastará la especificación de cada tarea con la referencia directa, incluso si la ejecución acotada queda inconclusa.
- La selección no usa los resultados de las mutaciones. Las dos fuentes preceden al prototipo. No se incluyen las máquinas del piloto, los tres ejemplos del cotejo previo ni sus generadores. Una procedencia externa no garantiza independencia estadística, heterogeneidad de algoritmos ni independencia de los adaptadores.
- El tratamiento se aplica al [JFF propio](../model/mtu.jff), sin alterar programas ajenos. Se comprobará el modelo limpio contra una ejecución directa antes de analizar las variantes. Cualquier divergencia de base detendrá el análisis para documentar su causa.

## Operadores

Se conservarán los 54 mutantes anteriores de escritura y desplazamiento como control. Cada variante nueva cambia una transición XML y se genera independientemente del resto.

| Fase | Cambio | Variantes previstas |
| --- | --- | ---: |
| COPY | Copiar otro símbolo no blanco durante la carga de la palabra | 6 |
| LOAD | Invertir el bit del estado de inicio al cargarlo | 2 |
| READ | Invertir la decisión de tomar o descartar la regla según el símbolo de cinta | 16 |
| UPDATE | Invertir el bit escrito al instalar el nuevo estado, para cada par de bits anterior y nuevo | 4 |

Son 82 variantes y 83 casos previstos. Los cambios son persistentes. Una discrepancia puede ser transitoria. Un código de estado inesperado se compara literalmente, sin reasignarlo a un estado válido. Un fallo del ejecutor o del decodificador invalida la corrida y exige diagnóstico.

## Reglas de análisis

Límite de 32 reglas simuladas y 100 000 transiciones del intérprete por ejecución. Una vista READY en el límite se considera inconclusa aunque la siguiente búsqueda pudiera fallar. Un tope interno se investigará por separado. Se conservarán los prefijos y se contarán las discrepancias visibles antes del corte, sin imputar un rechazo. Las proporciones de detección terminal se calcularán sobre pares donde ambos lados terminan.

Se compara el veredicto, después la configuración terminal (veredicto, estado de la fuente, cabezal y cinta), después el terminal completo del piloto (añade número de pasos e historial de movimientos). El análisis principal contrasta este último con el seguimiento de todas las fronteras incluida la inicial. Los observadores cada dos o cuatro pasos incluyen la inicial y la terminal. Un control adicional omite la inicial y conserva las demás junto con la terminal. La detección requiere una diferencia en alguno de los campos observados. La comparación usa el mismo registro de ejecución para todos los observadores. Se publicarán primera diferencia, desglose por fase y familia, exclusiones y testigos reproducibles de discrepancias que desaparecen, si los hay.

Los recuentos de detección miden discrepancias con la referencia. Un mutante sin detecciones puede no haberse ejecutado, ser equivalente en estos casos o quedar oculto. Los resultados no estiman la frecuencia de defectos reales. Cualquier desviación o análisis posterior se señalará aparte.
