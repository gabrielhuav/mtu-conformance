# Predicción exploratoria sobre reglas con la misma acción

Tras inspeccionar la cobertura aparecieron 12 pares concluyentes con infección física y ninguna discrepancia lógica. Hay otros seis con el mismo patrón en su prefijo. Todos corresponden al operador `read_0B_BACK` en concatenación. La predicción que sigue se formula después de la selección y antes de volver a medir sus transiciones internas. Las ejecuciones principales ya se realizaron y su análisis descartó los contadores internos de los mutantes.

En el estado 3 de la tabla adaptada, los registros 7 y 9 leen respectivamente 0 y blanco. Ambos escriben 1, avanzan a la izquierda y pasan al estado 4. Entre ellos queda el registro 8, que lee 1. Ante un blanco, el mutante elige el registro 7 antes de llegar al 9. El efecto simulado coincide. Solo cambia el recorrido interno.

La [fórmula de coste](../proof/README.md) usa tres bits de estado, registros de longitud 12 y primera diferencia en la posición 4 al cambiar el símbolo. Cada descarte evitado ahorra 12 + 4 = 16 transiciones. La vuelta desde un registro dos posiciones más temprano ahorra 2 × 12 = 24. Por cada activación se predicen **56 transiciones internas menos**. Se comprobará el coste acumulado en las 18 palabras de concatenación, respetando los cortes. La predicción del coste limpio se contrastará además con los 83 casos.

Una diferencia de coste bajo este contrato comprueba la conformidad con una implementación concreta. No constituye por sí misma una violación de la semántica de la máquina fuente. Reordenar las reglas, optimizar la búsqueda o cambiar la arquitectura exige recalibrar el modelo.

## Lema de selección anticipada

Sea j el registro correcto para una configuración y sea i < j un registro del mismo estado de origen que tiene el mismo símbolo de escritura, movimiento y destino que j, con distinta condición de lectura. Supongamos que una alteración de READ acepta i en esa configuración y que todas las demás fases de este paso se ejecutan según la tabla original. Si ℓ es el ancho y pₖ la posición de la primera diferencia para cada registro descartado por la ejecución limpia, la reducción de coste es

$$
\Delta C=\sum_{k=i}^{j-1}(\ell+p_k) +
\begin{cases}
0 & \text{si el destino acepta},\\
(j-i)\ell & \text{si continúa}.
\end{cases}
$$

**Demostración.** El prefijo de registros anteriores a i se cancela. La ejecución modificada evita todos los descartes desde i hasta j−1. La [fórmula de coste por regla](../proof/README.md) asigna al registro seleccionado el mismo término constante para ambos caminos, más su posición por ℓ si continúa. Restar ambos costes produce la expresión. Al escribir y mover igual y cargar el mismo estado se restablece la misma configuración lógica y se añade la misma letra a la historia. En una continuación ambas ejecuciones reinician la búsqueda en la misma posición. Si se acepta, la posición final del lector del programa puede diferir y queda fuera de la proyección lógica. Por inducción, las reducciones se suman mientras todas las selecciones alteradas cumplan la hipótesis. No se afirma que ocurra en todos los programas.

## Contraste posterior

El [registro previo de la predicción](https://github.com/gabrielhuav/mtu-conformance/blob/d1b801a/replication/cost_hypothesis.md) se contrastó mediante una [nueva corrida en JFLAP](cost_check.py). La fórmula limpia coincidió en las 1 140 vistas de la batería externa. En concatenación el registro 7 se anticipó al 9 siempre que el estado 3 leyó blanco. Las 414 vistas comparadas mantuvieron la misma configuración lógica y la diferencia acumulada predicha. Hubo 31 activaciones en 18 entradas y se ahorraron 1 736 transiciones en total. Doce entradas terminaron y seis son prefijos. Ver [mediciones por entrada](cost.tsv).

Por ejemplo, en la entrada 101 se midieron 1 362 y 1 306 transiciones. La diferencia fue 56. En otras familias la misma variante produjo discrepancias antes de un corte. La coincidencia de la acción en este programa no se extiende a todos los usos de esa transición.
