# Arbitraje simulado de semántica y mecanismo · IST · Comunicación breve

**Revisor de IA** — GPT-6.3 Astra Ultra. Lectura independiente del manuscrito v3 y contraste con el dictamen de Claude sobre v2. Este informe carece de autoridad editorial y de validación humana.

**PDF examinado** — `ist-v3/Paper-2-IST-v3.pdf`

**SHA-256 comprobado** — `4EF856438952B6F79961320D3EACBFD07864D93EB646F5B3249F2D381FED87BF`

**Juicio científico simulado — revisión menor.** La comparación con el intérprete limpio distingue 3 684 de 3 775 salidas. La comprobación de la gramática añade 91 detecciones en ese conjunto y ninguna edición nueva. En los transductores sí añade una edición entre los pares que terminan. La distinción explica por qué importa informar de las exclusiones por edición. La evidencia sostiene este resultado acotado.

**Decisión para otra lectura privada de Fable — APPROVE.** Las cuestiones pendientes de precisión no impiden una segunda lectura crítica privada. Esta decisión no autoriza publicación, depósito ni envío a la revista.

## Intentos de refutación

1. **Desfase de una acción.** En el XML comprobé que las filas 20 y 101 identifican de forma unívoca los cruces B1 → C1 y M6 → C7 usados por el observador original. El primero fija el paso cero. El segundo completa una acción. La aceptación repite el último índice. El corredor emparejado compara estados de control tras cada transición y los cabezales y contenidos en los contactos, fronteras y salidas. Reproduje los 204 pares en JFLAP. Las 5 412 fronteras limpias respetan la gramática. En las editadas identifiqué por separado 375 cadenas con exactamente un blanco interior que, sustituido por un uno, restituye la cadena limpia. Afectan a 180 entradas. Ninguna de las otras 24 produjo una alerta.

2. **Reparación aparente por desplazamiento del búfer.** La fila 95 omite el separador. El primer regreso por 110 en vez de 112 conserva la diferencia. Las filas 45 y 47 hacen converger ambas ejecuciones al escribir `x`. La 54 copia el marcador a T4, la 63 borra la celda de T2, la 67 recarga el marcador y la 72 escribe el separador. La convergencia precede a la restitución del uno. En 266 de las 286 reparaciones se repite el índice del búfer, pero en las 286 cambia la coordenada al descontar los blancos añadidos a la izquierda. En 131 de esas acciones se abre otro hueco, por lo que solo 155 fronteras siguientes están limpias. Los otros 89 huecos de los 375 persisten hasta la salida. Esto descarta el artefacto de alineación propuesto en R4 para estos casos.

3. **Figura 1, página 4.** Contrasté el texto y los trazos vectoriales del PDF con `figures.py`, `example.tsv` y el manifiesto. La entrada `1` de `bb3_0120` pertenece al panel. Tras 338 transiciones físicas las cadenas son `__001000` y `__00_000`, ambas con cabeza en 5. En 485 y 514 se observan `__00x000_` y `_00100______`, con cabeza en 3 y 4, respectivamente. La coordenada del separador pasa de 0 a −4. Ambas ejecuciones aceptan en ocho acciones y 2 093 transiciones físicas. Conviene rotular 338, 485 y 514 como recuentos acumulados para distinguirlos de los índices XML.

4. **Firma reducida.** Volví a medir los once campos de los 895 pares unarios con igual veredicto. En 109 solo cambia la cadena literal de T2 y en cinco solo el contador físico. Ambos campos son indispensables para reproducir las decisiones por par mediante una selección de campos. Juntos cubren las 804 diferencias con igual veredicto. Contrasté también los 2 880 veredictos distintos con los registros finales y en todos cambian ambos campos. Por tanto, el mínimo en este panel es el par T2 y contador físico. El artículo describe correctamente una prueba de tres campos que conserva el veredicto, sin atribuirle minimalidad.

5. **Transferencia.** Al cruzar los TSV de la segunda fase, 1 509 de las 2 113 salidas emparejadas ya difieren en veredicto. Las otras 604 son la prueba más informativa de la reducción y en todas difiere T2 o el contador físico. Sugiero incluir este desglose. En la fase dirigida, las 117 coincidencias de `erase_095` con alerta interior se reparten en seis tareas. El par que agotó el presupuesto queda fuera de ese denominador. La repetición respalda la dependencia de la batería y sigue correspondiendo a un único cambio en una implementación.

## Alcance y límites

Ejecuté con Python 3.12 y JDK 21 los módulos `v3experiment.mechanism.replay` y `v2experiment.unary.physical` con `--verify`, el JAR de JFLAP 7.1 y `mtu-corregida.jff`. Ambos cotejos terminaron sin discrepancias. Ejecuté además `v3experiment.outcomes.analysis`, `v3experiment.transfer.study` y `v3experiment.transfer.extend` sobre sus archivos locales y contrasté los TSV con recuentos propios. No regeneré todas las mutaciones del prototipo ni los transductores en Java. No certifico la fecha de fijación del protocolo ni la validez universal del invariante.

Como precisión final, tras una lectura inválida el contador de acciones sigue contando cruces instrumentados. Su valor ya no garantiza una secuencia fuente válida. Recomiendo aclararlo al definir la firma física. La igualdad de campos a la salida tampoco prueba equivalencia funcional en otras entradas.

## Adenda al PDF final de v3

**SHA-256 comprobado** — `095C295FB91F3D0DE5E8027146B15A923176EF274294EB579E839E6E629BB94C`

El PDF aclara qué cuenta el instrumento tras una lectura inválida y distingue las filas XML de los pasos físicos acumulados. Confirmé el desglose de las 604 salidas con igual veredicto en la segunda fase. En 509 difieren ambos campos seleccionados, en 85 solo el contador y en diez solo T2.

Recalculé la gramática en las 3 542 observaciones de `v3experiment/transfer/snapshots.tsv`. Las 1 699 limpias cumplen la regla. Cada edición focal activa la alerta en 118 entradas. Para `erase_095` comprobé que coinciden los tiempos de las fronteras y que cada diferencia de T2 se explica por un separador omitido. Las 117 parejas que aceptan presentan una infracción interior y recuperan la misma T2 en la última frontera. Este cotejo usa los registros literales y conserva los límites de la revisión anterior.

**Juicio científico simulado — favorable a la aceptación como comunicación breve.** Quedan resueltas las precisiones de esta revisión.

**Paso a una nueva lectura privada de Fable — APPROVE.**
