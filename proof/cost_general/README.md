# Coste de elegir una regla anterior con la misma acción

[Cost.lean](Cost.lean) formaliza el [lema de selección anticipada](../../replication/cost_hypothesis.md) para una tabla de longitud arbitraria. Permite que cada registro descartado discrepe en una posición diferente. También demuestra una propiedad de trazas con búsqueda ejecutable, cinta bidireccional y un límite de pasos simulados elegido libremente.

## Resultado por selección

Sea $b$ el ancho de estado en bits y $\ell=2b+6$ la longitud de un registro. Las posiciones de la tabla se numeran desde 1. La selección alternativa ocurre en $i$ y la original en $j>i$. Para cada descarte original, $p_k$ es la posición del primer bit distinto al comparar el estado de izquierda a derecha. Si coinciden los estados y se descarta por el símbolo, $p_k=b+1$.

En Lean, `ps` contiene las posiciones de desacuerdo de los registros anteriores a $i$. La lista `ds` contiene $[p_i,\ldots,p_{j-1}]$. Por tanto $i=|ps|+1$ y $j=|ps|+|ds|+1$. El coste original es el alternativo más

$$
\Delta C = \sum_{k=i}^{j-1}(\ell+p_k) +
\begin{cases}
0 & \text{si el destino acepta},\\
(j-i)\ell & \text{si continúa}.
\end{cases}
$$

El primer sumando corresponde al tramo de búsqueda evitado. El segundo mide la parte del recorrido de regreso que desaparece al elegir una regla anterior. Al aceptar se omite el regreso. Los teoremas prueban la igualdad aditiva en naturales para evitar cualquier ambigüedad de la resta truncada.

| Teorema en `MTU.Cost` | Alcance |
| --- | --- |
| `selected_cost` | La diferencia solo depende de los descartes evitados y de la aceptación. Admite también $i=j$ con ahorro cero. |
| `earlier_cost` | Fórmula anterior para $i<j$, con reducción estrictamente positiva. |
| `uniform` | Si los $n=j-i$ descartes evitados tienen igual $p$, el ahorro es $n(\ell+p)$ al aceptar y $n(2\ell+p)$ al continuar. |
| `gap56`, `gap32` | Para $b=3$, $\ell=12$ y `ds = [4,4]`, se ahorran 56 transiciones al continuar y 32 al aceptar, para cualquier prefijo común. |

## Relación entre la búsqueda, las vistas y la traza

El modelo representa los estados con índices naturales. `mismatch` recorre los bits desde el índice $b-1$ hasta cero. `mismatch_self` da $b+1$ para códigos iguales y `mismatch_bounds` acota el resultado entre 1 y $b+1$. Para interpretar estos precios como comparaciones de códigos se presupone que todos los estados caben en $b$ bits, con $b\geq1$. La parte algebraica vale incluso para listas de naturales que no procedan de una tabla.

`search` recorre registros en orden y devuelve las posiciones de desacuerdo y la primera acción seleccionada, o la ausencia de regla. Las dos búsquedas usan la misma tabla y difieren únicamente en el predicado que compara el símbolo solicitado con la celda actual.

1. `Extends` exige que toda coincidencia original siga siendo válida. `first_match` demuestra que ambas búsquedas obtienen la misma selección o que la alternativa termina antes y sus descartes forman un prefijo propio de los descartes originales.
2. `Aligned` pide que en cada configuración alcanzada por la ejecución original, hasta el límite, coincidan escritura, movimiento y destino, o que ambas búsquedas se agoten. Es una hipótesis sobre acciones elegidas, sin asumir igualdad de trazas ni de costes. No se exige que todas las reglas de la tabla sean equivalentes entre sí.
3. `same_action_cost` enlaza los costes de dos selecciones bajo esas hipótesis. En una búsqueda agotada por ambos lados se recorren los mismos registros y se suma una transición para llegar a rechazo. Una configuración ya final no inicia otra búsqueda.
4. `trace_cost` demuestra por inducción que se conserva la lista de vistas y que la diferencia acumulada de coste es la suma de los ahorros por acción. Cada vista contiene fase, estado, cabeza, cinta como función de los enteros e historial de movimientos. Cuando se consume el límite en un estado ordinario, la última fase es `ready`. Una búsqueda fallida añade una vista `reject` sin avanzar la máquina lógica. Una llegada al estado final produce `accept`, incluso justo en el límite.
5. `segments` calcula por cada acción la bandera de aceptación del destino y la porción de descartes omitida. `trace56` demuestra que si $b=3$ y cada segmento está vacío o tiene la forma `(false,[4,4])`, el ahorro total es 56 veces el número de segmentos de esta última forma. Con 31 activaciones la expresión da 1 736. Identificar esas activaciones en las [mediciones de concatenación](../../replication/cost.tsv) corresponde al contraste experimental.

## Ejemplos comprobados

El espacio de nombres `Examples` contiene tablas sintéticas de nueve registros. Los seis primeros descartan por estado en las posiciones 3, 2, 2, 1, 1 y 1. Los registros 7 y 9 coinciden en la acción. Ante blanco, `looseRead` permite elegir la fila 7, cuya condición pide cero. `exactRead` encuentra la fila 9. En un ejemplo la fila 8 se descarta por símbolo y en otro por el primer bit de estado.

| Trayecto | Original | Alternativo | Ahorro |
| --- | ---: | ---: | ---: |
| Tres pasos a la izquierda, sin aceptar, con `[4,4]` cada vez | 750 | 582 | 168 |
| Una regla con destino final y `[4,1]` | 131 | 102 | 29 |
| Una regla con destino ordinario y `[4,1]` | 247 | 194 | 53 |

Otro ejemplo agota la tabla en 131 transiciones y conserva la configuración inicial al rechazar. Con límite cero se observa solo la vista inicial. El contraejemplo `bad` cambia la escritura de la regla 7. Lean prueba que el ahorro sigue siendo 56, que la condición `Aligned` falla y que las cintas de ambas vistas difieren. El coste por sí solo no identifica la acción ni garantiza la conformidad.

## Reproducción y límites

Ejecutar desde la raíz del repositorio con Lean 4.12.0 y su biblioteca estándar.

```text
lean proof/cost_general/Cost.lean
```

Los ejemplos se comprueban al compilar. Las declaraciones `#print axioms` de los teoremas principales informan únicamente de `propext` o de `propext` y `Quot.sound`. No se requieren dependencias externas, lemas admitidos ni axiomas propios.

La prueba parte de los [precios de las fases](../README.md) del prototipo. El modelo cobra $\ell+p$ por descarte, $4b+8$ por la fila seleccionada al aceptar y $6b+10+i\ell$ por una selección ordinaria en $i$. La inicialización común queda fuera de `run` y se cancela al comparar. La justificación de esos precios a partir del XML y su medición en JFLAP son obligaciones separadas. Tampoco se cuentan segundos, memoria ni transiciones de otras arquitecturas. La igualdad se refiere a las vistas lógicas. La posición física del lector de programa al aceptar puede ser distinta.
