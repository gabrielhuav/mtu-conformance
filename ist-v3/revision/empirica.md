# Dictamen experimental independiente de Paper 2, versión 3

**Modelo** · GPT-6.3 Astra Ultra. Arbitraje científico simulado para una comunicación breve de *Information and Software Technology*.

**Documento** · `ist-v3/Paper-2-IST-v3.pdf`. SHA-256 calculado sobre el PDF y coincidente con el solicitado.

`4EF856438952B6F79961320D3EACBFD07864D93EB646F5B3249F2D381FED87BF`

**Juicio científico simulado** · Revisión menor. El resultado central se sostiene. El filtro deja fuera una edición que una comprobación durante la ejecución detecta incluso cuando coincide toda la firma de salida. La unidad de evidencia sigue siendo una edición en un intérprete. El segundo conjunto muestra cómo cambia la detección de esa edición al cambiar las pruebas.

**Decisión para una nueva lectura privada de Fable** · **APPROVE**. No encontré una discrepancia que exija retener el manuscrito para esa lectura. Esta decisión no autoriza el envío a IST ni sustituye el juicio del autor.

## Recuento independiente

Leí `ist-v3/main.tex`, el dictamen de Claude de la ronda 2, los protocolos, código y tablas pertinentes en `v2experiment` y `v3experiment`. Con Python 3.12.14 y código propio en memoria comprobé la unicidad y cobertura del producto caso por edición. Crucé los pares con las comparaciones físicas por ambas claves. Las cifras siguientes proceden de los TSV.

| Panel | Intentos | Activaciones | Ediciones activadas | Elegibles | Ediciones elegibles | F | FC | A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prototipo | 16 728 | 4 680 | 26 | 3 345 | 25 | 3 335 | 3 345 | 3 345 |
| Unario inicial | 10 200 | 7 536 | 42 | 417 | 6 | 369 | 408 | 417 |
| Transductores, dos ediciones dirigidas | 254 | 245 | 2 | 9 | 1 | 7 | 7 | 9 |
| Transductores, otras 48 | 6 096 | 4 777 | 42 | 495 | 10 | 495 | 495 | 495 |
| Transductores, total | 6 350 | 5 022 | 44 | 504 | 11 | 502 | 502 | 504 |

Reejecuté la selección de las 204 tablas. Se reproduce el intervalo de 8 a 53 acciones. Los 1 335 cortes del prototipo tienen prefijo divergente y solo `update_10_0` se pierde por completo. En unaria quedan 190 programas y cuatro de las seis ediciones son de movimiento. Repetí los 10 000 remuestreos por programa con semilla 20261229 y obtuve 96,4–99,1 % para FC/A. Los nueve fallos comienzan en la vista inicial de `erase_007`. Sin ella quedan 365/365 y al retirar cada una de las otras cinco se obtiene entre 97,0 y 97,6 %. El intervalo solo expresa sensibilidad a la composición del panel.

## Qué cuenta como alarma

Reproduje las quince celdas interiores de la tabla 1. Hay 2 825 atascos, 936 cortes, 2 880 cambios de veredicto, 804 diferencias adicionales de firma y 91 igualdades. De las 5 237 observaciones clasificadas como malformadas, 408 se manifiestan por primera vez en el propio atasco. La precedencia indicada en la leyenda es importante.

| Política unaria inicial | Alarmas / pares incluidos | Ediciones señaladas |
| --- | ---: | ---: |
| Solo salidas comparables | 3 684 / 3 775 | 30 |
| Incluidos los atascos | 6 509 / 6 600 | 42 |
| Incluidos además los cortes | 7 445 / 7 536 | 42 |

La última política señala 5 146 de las 5 237 malformadas. Los 936 cortes son inconclusos y no aportan una edición nueva. El manuscrito distingue estas políticas y separa la regresión física de la comparación con el simulador. Con ello responde a R1–R3 de la crítica anterior.

Reevalué la gramática en 5 412 fronteras limpias sin violaciones. Conté 375 huecos en 180 ejecuciones de `erase_095`, 89 en la última acción y 131 seguidos por otro hueco en la acción siguiente. Las secuencias registradas acreditan 286 reescrituras. En `bb3_0120` las transiciones 47 y 45 convergen en la marca y la 72 reconstruye el separador. Las 91 salidas idénticas se pierden al retirar esta única edición. El texto resuelve la cuestión empírica de R4 y extrae la consecuencia metodológica de R5 sin atribuir un defecto al programa publicado.

## Transferencia y dos precisiones que recomendaría a los autores

1. **Explicitar el denominador de §5.** Verifiqué los 127 casos contra el generador de entradas. Los controles registran 1 699 fronteras sin alarma. Hubo 126 aceptaciones y un corte limpio, `dup_1111`, que afecta a 34 activaciones. De las 4 988 activaciones con veredicto limpio, 1 723 se atascan, 989 se cortan y 2 276 tienen dos salidas. La firma distingue 2 159 pares de 29 ediciones. Las 117 igualdades presentan violación interior y corresponden a `erase_095` en seis tareas. La séptima, suma, nunca la activa. El único par activado restante de esa edición se corta en ambos lados. Indicar las 34 exclusiones por el control limpio haría que §5 aplicara más claramente su propia recomendación.
2. **Mostrar dónde se pone a prueba la reducción.** En las 3 775 salidas iniciales hay cinco diferencias exclusivas del contador físico y 109 de la cadena T2. En las 2 113 salidas del segundo lote, 1 509 cambian de veredicto, por lo que ambas reglas coinciden automáticamente. Las 604 de igual veredicto son la prueba informativa. Entre los dos campos conservados, cambian ambos en 509, únicamente el contador en 85 y únicamente T2 en 10. Ninguna discrepancia se pierde. El conjunto de dos ediciones dirigido aporta por separado 163 pares, 46 distintos y 117 iguales. El artículo acierta al calificar la regla de exploratoria. Las 48 ediciones ya se conocían del primer panel y se reutilizan los siete programas. El resultado no estima el rendimiento ante una nueva clase de fallos.

## Límites de la comprobación

Además de mi recuento ejecuté sin escritura los módulos `v2experiment.selection`, `v3experiment.outcomes.analysis`, `v3experiment.mechanism.check`, `v3experiment.transfer.study` y `v3experiment.transfer.extend`. Pasaron sus comprobaciones. En transferencia contrasté ambos contadores con los controles y los pares originales. La igualdad de los búferes y cabezales procede de los indicadores archivados de Java. Los registros de transferencia resumen la gramática y no permiten recalcularla celda por celda. No repetí JFLAP, no compilé el PDF ni certifiqué la cronología de los protocolos. La comprobación del PDF fue criptográfica y la lectura científica se hizo sobre el fuente.

## Adenda de cierre · GPT-6.3 Astra Ultra

**SHA-256 del PDF final verificado** · `095C295FB91F3D0DE5E8027146B15A923176EF274294EB579E839E6E629BB94C`

Comprobé en el PDF y en el fuente las dos precisiones de §5. Figuran las 34 activaciones sin veredicto limpio y el desglose de las 2 113 comparaciones en 1 509 cambios de veredicto y 604 pares restantes (509, 85 y 10). Las siete pruebas de `test_panel.py` pasaron.

Las capturas de `snapshots.tsv` permiten ahora reevaluar la gramática de los controles y las dos ediciones focales. La recalculé sobre 1 699 fronteras limpias, 1 699 de `erase_095` y 144 de `erase_007`. Concuerdan las alarmas y su primera aparición. Ningún control vulnera la gramática. En los 117 pares terminales activados de `erase_095` la violación es interior y la última captura T2 coincide con la limpia. Las otras 48 ediciones conservan la limitación de los indicadores archivados. No repetí JFLAP.

**Juicio científico simulado** · Aceptar como comunicación breve desde la perspectiva experimental. Quedaron resueltas las dos observaciones menores.

**Paso a una nueva lectura privada de Fable** · **APPROVE**. El dictamen se refiere a la huella final indicada y no constituye autorización para enviar a la revista.
