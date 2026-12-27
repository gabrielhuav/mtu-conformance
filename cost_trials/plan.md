# Contraste de la generalización de coste

La [primera observación](../replication/cost_hypothesis.md) corresponde a una distancia de dos registros con p homogénea y continuación. Antes de medir más ejemplos se fija una batería sintética para contrastar la fórmula por construcción. No forma parte de la muestra de programas externos.

Se usarán anchos de código de estado b de 1 a 5, un registro temprano i para 0 y el registro correcto j para 1. Las acciones de estos dos registros coincidirán. Se relajará únicamente la decisión de READ para 0 frente a 1 en el XML propio. Se incluirán posiciones tempranas variadas, hasta b registros de estados distintos con discrepancia en bits sucesivos cuando existan suficientes estados no finales, y opcionalmente un registro del mismo estado con lectura X entre i y j.

Se contrastarán tanto la selección que acepta como la que continúa. En el segundo caso la cabeza avanza hacia la derecha sobre una serie de 1 de longitud 1, 2, 5 o 9. Al final, una regla para blanco lleva a aceptación. El orden relativo de la regla para blanco antes o después del par permite cambiar i. Todas las selecciones modificadas deben conservar la acción ejecutada.

En cada frontera se compararán las configuraciones limpias y alteradas con la máquina directa. Se predecirá el coste limpio con la fórmula ya disponible y la diferencia acumulada mediante la suma de descartes evitados y del recorrido de retorno evitado cuando corresponda. El análisis conservará por separado las salidas terminales y las continuaciones. Se verificará que el ahorro no sea una prueba de corrección mediante un control negativo que cambie la acción del registro anticipado. No se infiere una tasa de fallos reales ni un resultado para otros intérpretes.
