# Qué se puede afirmar con estas pruebas

[English case study](three-oracles.md) · [Recuento](replication/README.md) · [Regeneración](regeneration/README.md) · [Código del ejemplo docente](course/pack.py)

## El problema del curso

Para evaluar una MTU hay dos preguntas distintas. ¿El programa resuelve la tarea? ¿La máquina universal ejecuta bien el programa? En el ejemplo III-225 las respuestas pueden apuntar en sentidos opuestos. La diferencia se observa sin aplicar mutaciones a los intérpretes.

Si los tres veredictos son binarios y se conservan las mismas entradas, se pueden distinguir los casos donde la MTU discrepa de los otros dos criterios y los casos donde produce la respuesta buscada por un camino que discrepa de la fuente. Hay ocho del primer tipo y 240 del segundo en las 511 palabras medidas. Por eso sustituir la implementación histórica por una simulación fiel **aumenta en 232 los errores frente al lenguaje**, aunque elimina los 248 desacuerdos con la máquina fuente. Al exigir el blanco final en la tabla, ambos recuentos caen a cero en ese dominio.

| Resultado | Alcance de la evidencia |
| --- | --- |
| [Partición de las discrepancias](three-oracles.md) | Identidad para tres veredictos binarios sobre un dominio común. Si hay cortes o bloqueos hay que registrarlos antes de contar |
| [Barrido de la versión histórica](curso.md) | 511 palabras, una tabla, finales bajo la reconstrucción docente. La prueba no depende de agregar el caso vacío |
| [Contraste de las dos tablas](course/both.md) | Mismo prototipo, 2.044 ejecuciones entre directas e interpretadas. La comparación completa cubre veredicto y número de reglas |
| [Prueba para todas las palabras de ceros](course/zeros.md) | Inducción para el XML indicado y su semántica, con certificado simbólico en Python. No cubre cualquier programa ni demuestra el motor de JFLAP |

El diagnóstico de aceptación al encontrar blanco ya aparece en la revisión de Rico Espluga. El contraste reproducible de los tres criterios, el control manteniendo fijo el prototipo y el análisis de la familia infinita aportan evidencia adicional. La investigación se originó en el curso. No hay datos que permitan estimar aprendizaje ni atribuir en exclusiva una solución anterior.

## El problema del artículo de mutaciones

Una comparación de dos pruebas que exige ejecuciones legibles puede excluir justo los cambios que destruyen el formato. El porcentaje de recuperación pesa cada edición según sus discrepancias elegibles. Una edición sin discrepancias elegibles pesa cero.

* En el prototipo quedaron 25 de 26 ediciones activas. En el intérprete unario quedaron 6 de 42. Cambian simultáneamente el diseño y el catálogo de ediciones.
* El 97,8 % unario corresponde a 408 de 417 discrepancias elegibles, entre 7.536 activaciones. Sin cambios de movimiento se obtiene 107/116. En los transductores pasa de 502/504 a 28/30. Es una [comprobación posterior](scope/README.md), sin alterar el criterio original.
* La pérdida de observaciones persiste al quitar las dos ediciones destacadas. Los fallos de recuperación desaparecen al quitar una de ellas. Las salidas idénticas con daños transitorios desaparecen al quitar la otra.
* El [contraste de Rodger y Finley](rodger/README.md) reutiliza los casos y el motor. La primera infracción ocurre en la misma acción en 298 casos de extensión derecha. La recuperación del formato y el bloqueo dependen del intérprete. Es una comparación dirigida. Las tasas principales corresponden a los dos sistemas iniciales.

## Cómo comprobar los resultados

Los tres ZIP de la [versión 3.2](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v3.2) separan el caso docente, el recuento sobre registros y la regeneración física. Cada uno tiene instrucciones y manifiesto. La regeneración usa entradas externas con huella fija. La repetición local con el mismo instrumental no es una réplica por un equipo independiente.

Para comprobar los tres veredictos desde la raíz del clon basta con ejecutar `python -I -S -B research-audit/contrast.py`. Las [filas históricas](course/cases.tsv), el [contraste del prototipo](course/both.tsv) y el [resultado agregado](contrast.csv) se pueden leer como texto.

Los próximos datos que cambiarían la interpretación serían casos de otras familias de programas con una especificación independiente, tabulados antes de mirar los resultados de los intérpretes. Repetir más palabras de III-225 mejora su descripción, pero sigue siendo una sola tabla.


[Informe de ejecución](replay.md) · [Huellas de descarga](SHA256SUMS)
