# Coste de observar durante la ejecución

Estudio exploratorio añadido al integrar el primer borrador. Se ejecutaron los 759 casos del piloto sin mutaciones y se contrastaron las vistas seleccionadas con los registros de referencia existentes. Los 15 prefijos acotados terminan aquí en la última vista disponible. La selección se hace mientras avanza JFLAP. La generación de la referencia, la carga inicial del modelo y la exportación de trazas quedan fuera del cronómetro.

## Diseño

- En cada JVM se cargan una sola vez el JFF y las tablas de casos y referencia. Cada evaluación crea un simulador por caso, sigue el origen y coteja número de pasos físicos y número de registros. Esta instrumentación es común. Se varía qué registros se decodifican y cotejan por completo.
- Los modos son última vista, ambos extremos, pasos pares más última vista y todas las vistas. Un rechazo sin regla añade una lectura de salida. Los 759 casos producen 136 629 transiciones por recorrido. Las medidas se refieren al lote completo.
- Cinco JVM independientes OpenJDK Corretto 21.0.4, heap fijo de 512 MiB, procesador Ryzen 7 7735H y Windows. Cada JVM descarta cuatro bloques completos y registra doce bloques con los cuatro órdenes contrabalanceados de [Observe.java](Observe.java). Cada método ocupa por igual todas las posiciones y cada par ordenado aparece con igual frecuencia como vecino. Se conserva el mismo orden de entradas.
- Las tablas incluyen tiempo transcurrido, CPU del hilo y bytes asignados por el hilo de ejecución. Los bytes asignados no son memoria máxima. Se muestran medianas sobre 60 bloques y cuartiles inclusivos de las diferencias porcentuales dentro del bloque. Las repeticiones de una JVM comparten estado de ejecución. No se interpretan como 60 máquinas independientes. El primer proceso se inspeccionó antes de añadir cuatro réplicas. No se descartaron resultados medidos.

| Vistas | Registros | Mediana, ms | MB asignados | Cambio de tiempo emparejado, mediana [Q1, Q3] |
| --- | ---: | ---: | ---: | ---: |
| Última | 759 | 103,93 | 190,69 | referencia |
| Inicial y última | 1 517 | 105,05 | 192,87 | +5,42 % [−3,89, +13,89] |
| Pares y última | 1 869 | 108,33 | 193,93 | +3,96 % [−2,40, +10,24] |
| Todas | 2 491 | 105,82 | 195,79 | +2,08 % [−3,32, +10,86] |

Las cinco medianas por proceso para el cambio de última vista a todas van de −1,23 % a +6,23 %. Esta dispersión no permite ordenar estrategias por velocidad. El resultado describe incrementos frente al observador terminal en este equipo. El diseño no estima el coste de la traza en la cuarta cinta, común a todos los modos, ni el de una simulación sin observador.

Desde la raíz, `python -B observation_cost/measure.py --verify` recalcula los resúmenes de las mediciones archivadas. Para ejecutar cinco procesos nuevos usar `python -B observation_cost/measure.py --jar RUTA_DEL_JAR`. Las mediciones nuevas van a `run/timing-replication`. Los tiempos cambiarán.

## Comprobaciones adicionales del borrador

La tabla del manuscrito se reconstruye con `python -B manuscript/audit.py --verify`. El contraste de los dos extremos es posterior al protocolo y usa la primera divergencia en el índice cero de los pares que coinciden al terminar.

La prueba posterior `python -B -m replication.order_check RUTA_DEL_JAR --verify` repite las 18 entradas de concatenación con el orden publicado y los mismos identificadores del adaptador. Frente a la tabla normalizada, el registro de lectura 0 pasa del puesto 7 al 8, el de blanco continúa en el 9 y la diferencia local pasa de 56 a 28 transiciones. Se conservan las 414 vistas y las 31 activaciones. Son 868 transiciones de diferencia con el orden original y 1 736 con el orden del adaptador. Los seis prefijos siguen acotados. [Resultados](../replication/order.tsv).
