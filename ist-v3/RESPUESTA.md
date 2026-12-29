# Respuesta a la revisión mayor de la segunda ronda

**[Which mutations disappear when test oracles require decodable runs?](Paper-2-IST-v3.pdf)** · *Information and Software Technology* · Short Communication · 29 de diciembre de 2026.

SHA-256 `095C295FB91F3D0DE5E8027146B15A923176EF274294EB579E839E6E629BB94C`. La versión 2 y la segunda crítica permanecen intactas. Esta versión responde a las dos condiciones que el árbitro señaló para cambiar su recomendación. Incluye una tabla de todas las activaciones y registra en JFLAP las transiciones que restauran el separador. Además, contrasta la conclusión en otros programas.

## R1 · Qué se detecta realmente

El resumen y la tabla 1 distinguen la comparación con la especificación y una prueba de regresión contra la misma máquina sin alterar. FC carece de valor definido si se pierde la decodificación. La firma física sí puede compararse cuando ambas versiones terminan. La cifra de 7,2 % del análisis de sensibilidad quedó en el archivo histórico.

| Política sobre las 7.536 activaciones unarias | Pares señalados / considerados | Ediciones señaladas |
|---|---:|---:|
| Solo salidas físicas comparables | 3.684 / 3.775 | 30 |
| Se añaden los 2.825 atascos | 6.509 / 6.600 | 42 |
| Se avisa también de los 936 cortes | 7.445 / 7.536 | 42 |

La última política reproduce el recuento del árbitro, incluidas 5.146 de las 5.237 ejecuciones con una lectura inválida. Un corte carece de veredicto y no prueba un fallo. Las [filas de la tabla](../v3experiment/outcomes/outcomes.tsv) y las [políticas](../v3experiment/outcomes/regression.tsv) permiten reconstruir los tres denominadores. El contador de acciones después de la pérdida de decodificación mide cruces instrumentados. Se retiró del texto el pasaje sobre los controles diseñados. Las diferencias de recuento físico de esos controles permanecen en los [datos](../v2experiment/controls.tsv).

## R2 y R3 · Concentración de resultados y elegibilidad

El resumen y el §3 identifican las 417 activaciones elegibles de 7.536 y las seis ediciones de 42. Con esta selección todos los veredictos unarios elegibles aceptan. Al retirar `erase_007`, FC pasa de 408/417 a 365/365. Al retirar `erase_095` desaparecen las 91 salidas idénticas. El [desglose por edición omitida](../v3experiment/outcomes/omit.tsv) incluye todas las demás. Los 1.335 cortes del prototipo ya difieren en el prefijo. Solo aparecen cortes para `update_10_0` entre sus activaciones. Los intervalos describen la composición del conjunto observado. La selección deliberada de programas impide interpretar el 1,5 % sugerido como límite poblacional.

## R4 · Reproducción del mecanismo

La [repetición instrumentada](../v3experiment/mechanism/README.md) usa el JAR y la máquina original identificados por SHA-256. La figura 1 representa lecturas directas de `bb3_0120` ([datos](../v3experiment/mechanism/example.tsv)). Los pasos físicos acumulados de la figura se distinguen de los índices XML desde cero.

En la copia alterada se omite el separador en la fila 95. Las filas 45 y 47 igualan la celda al escribir una marca. La fila 54 la copia a T4, la 63 borra, la 67 reconstruye T2 y la 72 vuelve a escribir el separador en una coordenada diferente. El desplazamiento del búfer por sí solo no explica el cambio. De 375 omisiones se restauraron 286. En 131 de esas acciones se abrió otro hueco. Persistieron las 89 omisiones de la última acción. Las 91 ejecuciones restantes de la edición terminaron con firmas idénticas.

La bandera comprueba un invariante parcial en cada frontera. Su memoria adicional es un bit y la inspección continua sigue siendo necesaria. Se verificaron las 5.412 fronteras limpias y las activaciones de la edición. No se atribuye un defecto a la versión publicada por Rico Espluga.

## R5 · Resultado adicional en siete transductores

La condición de elegibilidad depende del propio resultado de la mutación. El §1 sitúa el problema frente a fallos por terminación anómala y oráculos parciales. Véanse las [notas de lectura](lit/nota.md). La nueva prueba cambia la inferencia por edición.

1. Se ejecutaron dos ediciones focales en las 127 entradas de siete transductores previamente estudiados con el prototipo. Se conservan 1.699 observaciones limpias y las [capturas de ambas ediciones](../v3experiment/transfer/snapshots.tsv). De las 118 activaciones de `erase_095`, una llega al límite junto con su control. Las 117 restantes tienen un error interior y una salida física idéntica. Esta vez el invariante distingue una edición entera que la comparación de salidas no detectó.
2. Tras esos resultados se fijó la [prueba adicional](../v3experiment/transfer/extension.md), en el commit privado `5ea09cf`, antes de ejecutar las otras 48 ediciones. No se presenta como prerregistro externo ni como una muestra aleatoria. El primer panel mostró que T2 y el contador físico bastaban para repetir las discrepancias observadas. La comprobación elegida para la segunda etapa mantuvo además el veredicto. En 1.509 de 2.113 pares terminales ya cambiaba el veredicto. En los otros 604 cambiaron ambos campos en 509, solo el contador en 85 y solo T2 en diez.
3. El [recuento en dos etapas](../v3experiment/transfer/extension.json) comprende 6.350 intentos adicionales. Se mantienen separados de los 26.928 originales. Los nuevos programas cambian las cargas de trabajo y se mantienen el intérprete y los operadores de mutación. No se ha estimado rendimiento en fallos naturales.

## Pendientes de autorización para un envío real

El paquete privado tiene instrucciones de reproducción y sumas de comprobación. No se ha publicado. Gabriel debe verificar el texto, validar la atribución de contribuciones CRediT y la declaración de IA y autorizar la versión definitiva. Sigue pendiente un depósito citable de los artefactos redistribuibles o, si existe un impedimento real, su explicación a la editorial. La evaluación de IA sigue siendo una simulación.
