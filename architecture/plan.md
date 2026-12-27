# Protocolo de transferencia a un segundo intérprete

Se fija antes de ejecutar las variantes de esta réplica. Es una extensión posterior a los resultados del [prototipo](../replication/README.md) y de la [comparación sin mutaciones](../observables/README.md). La pregunta es si, con otra representación física, se observan diferencias entre comparar la salida completa y examinar además cada configuración lógica.

## Artefactos y dominio

Se emplearán JFLAP 7.1, el [prototipo](../model/mtu.jff) y la [revisión de Copstein y Melo publicada por Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/practica9/mtu/mtu-corregida.jff), con las huellas fijadas en [compare.py](../comparison/compare.py). La intervención experimental sobre copias temporales es responsabilidad del presente estudio. No se redistribuye ningún JFF ajeno ni se atribuyen defectos inyectados a los autores de los intérpretes.

Se intentarán los 83 casos de `replication.programs.prepared()`, sin corregir las tablas de los programas. Todos admiten la numeración unaria con un único estado final distinto del inicial y sin salidas. Se conserva el orden de reglas, alfabeto 0, 1, B, X y movimientos L, R, S. Se ejecutarán ambos modelos limpios y se contrastarán con la misma referencia directa. Un desacuerdo limpio, una parada fuera de protocolo o un error de decodificación limpio se informará aparte y excluirá ese caso para todas las variantes. Las ejecuciones acotadas con prefijo limpio concordante se conservan.

## Operadores fijados por inspección del XML

1. En cada escritura literal 0 o 1 de T2, T3 o T4 cuyo campo leído en la misma cinta difiera del escrito, incluido el comodín, sustituir el valor por el bit contrario o por blanco JFLAP. Son 22 sitios y 44 variantes de un solo campo. Se conservarán por separado los resultados de inversión y borrado.
2. En las ramas de movimiento L, R, S identificadas por los arcos M2 → M4, S1 → M3, S1 → M6, cambiar solamente el destino al de cada uno de los otros dos movimientos. Son seis variantes de un solo campo.

Se ejecutará el producto completo de las 50 variantes con los casos admisibles. No se equiparará una mutación unaria con una binaria del prototipo ni se agruparán sus denominadores. Se registrará la activación de cada sitio en la ejecución limpia. Las guardas se conservan.

## Observación, cotas y cómputo

Se reutilizarán las fronteras de [observables](../observables/README.md). Para el modelo unario, observar B1 → C1 y cada M6 → C7, y comprobar también la salida en ACEPTA o C6. Para el prototipo, observar READY, ACCEPT o REJECT, contando una sola vez la configuración tras la última regla. Comparar estado lógico, datos no blancos relativos al cabezal y posición desde el origen reconstruida por crecimiento de la cinta. El historial de movimientos se reconstruye a partir de posiciones sucesivas. Un blanco de relleno carece de valor lógico.

Se acota a 32 reglas simuladas y 100 000 micropasos por ejecución. Al llegar a 32 reglas se permite confirmar la aceptación del estado final alcanzado. Se distinguen los cortes lógicos y físicos, los atascos sin veredicto, y las vistas inválidas por codificación, posición, crecimiento o desplazamiento incompatible con un solo movimiento. Se detiene el análisis de vistas al primer error de decodificación. Un fallo de formato, un atasco o un corte nunca se imputarán como rechazo. Se conservará la primera diferencia del prefijo válido emparejable incluso si no hay dos salidas comparables.

Solo cuando ambos recorridos terminen con vistas válidas se puntuarán por separado el veredicto, la configuración terminal con veredicto, el registro terminal con contador e historial y todas las vistas incluyendo la inicial y el registro terminal. La medida de interés es el número de pares y variantes adicionales diferenciados al pasar del registro terminal completo a todas las vistas. Se publicarán también los recuentos por operador, los casos no puntuables y las activaciones. Si no hay ganancia se comunicará igualmente. Esta réplica no estima prevalencia de fallos, equivalencia general ni superioridad entre intérpretes.
