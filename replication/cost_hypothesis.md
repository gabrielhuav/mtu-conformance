# Predicción exploratoria sobre reglas con la misma acción

Tras inspeccionar la cobertura aparecieron 12 pares concluyentes con infección física y ninguna discrepancia lógica. Hay otros seis con el mismo patrón en su prefijo. Todos corresponden al operador `read_0B_BACK` en concatenación. La predicción que sigue se formula después de la selección y antes de volver a medir sus transiciones internas. Las ejecuciones principales ya se realizaron y su análisis descartó los contadores internos de los mutantes.

En el estado 3 de la tabla adaptada, los registros 7 y 9 leen respectivamente 0 y blanco. Ambos escriben 1, avanzan a la izquierda y pasan al estado 4. Entre ellos queda el registro 8, que lee 1. Ante un blanco, el mutante elige el registro 7 antes de llegar al 9. El efecto simulado coincide. Solo cambia el recorrido interno.

La [fórmula de coste](../proof/README.md) usa tres bits de estado, registros de longitud 12 y primera diferencia en la posición 4 al cambiar el símbolo. Cada descarte evitado ahorra 12 + 4 = 16 transiciones. La vuelta desde un registro dos posiciones más temprano ahorra 2 × 12 = 24. Por cada activación se predicen **56 transiciones internas menos**. Se comprobará el coste acumulado en las 18 palabras de concatenación, respetando los cortes. La predicción del coste limpio se contrastará además con los 83 casos.

Una diferencia de coste bajo este contrato comprueba la conformidad con una implementación concreta. No constituye por sí misma una violación de la semántica de la máquina fuente. Reordenar las reglas, optimizar la búsqueda o cambiar la arquitectura exige recalibrar el modelo.
