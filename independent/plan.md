# Extensión a siete transformaciones de cinta

Plan previo a medir variantes, 27 de diciembre de 2026. La replicación previa y su resultado ya se conocen. Se inspeccionaron la sintaxis, las reglas y las descripciones de estas fuentes para seleccionar tareas compatibles. El registro en el repositorio deja constancia del orden de trabajo y no constituye una prerregistración independiente.

**Pregunta.** ¿Con qué programas e insumos nuevos una variante del intérprete muestra una discrepancia intermedia que desaparece antes de detenerse? La unidad es una combinación de variante, programa y entrada. Se distinguirán los programas afectados, las variantes con algún caso de recuperación y las variantes que solo se detecten mediante la trayectoria completa en toda esta batería.

## Fuentes y población fija

Se descargarán como texto las tablas de dos colecciones de una cinta, sin ejecutar sus herramientas ni redistribuir sus archivos.

- [Fabio Massaioli, fbbdev/turing, ejemplos](https://github.com/fbbdev/turing/tree/3a223046b257668d361780622c81f5a0a88cef9f/examples). Se eligen los dos programas aritméticos sin separador blanco interno que admiten traducción directa al alfabeto de trabajo. Se excluye la suma binaria, que además usa dos marcas auxiliares. `*` es el blanco. Se interpreta la llegada a `halt` como conclusión satisfactoria del cálculo, una convención del adaptador.
- [Vishal Snedan Robertson, Robetron/Turing-Machines-JFLAP](https://github.com/Robetron/Turing-Machines-JFLAP/tree/4e4174775e311a3229af32cf8b67fc9bbb24226f). Cinco transformaciones con salida contrastable y alfabeto compatible. Se leerán los bloques vacíos de JFLAP 6.4 como estados y las transiciones en el orden del XML. Se conservarán el estado de inicio y los finales indicados. Los símbolos a y b se codifican 0 y 1, la marca x y cada operador aritmético se codifican X en su tabla y el blanco XML se codifica B.

| Archivo | Entradas | Casos | Especificación externa al simulador |
| --- | --- | ---: | --- |
| binaryIncr.txt | Todas las binarias de longitud 1 a 4, con ceros iniciales | 30 | Incrementar en uno conservando al menos el ancho inicial |
| unaryDup.txt | Uno a cuatro unos | 4 | Duplicar el valor en unario |
| Unary Addition.jff | i y j entre 1 y 3, separados por + | 9 | i+j unos |
| Unary Subtraction.jff | 1 ≤ j ≤ i ≤ 4, separados por − | 10 | i−j unos, incluida la salida vacía |
| Reversal.jff | Todas las palabras sobre a y b de longitud 1 a 3 | 14 | Invertir el orden |
| Insert a Symbol.jff | Todas las palabras sobre a y b de longitud 1 a 4 | 30 | Anteponer b |
| Delete a Symbol.jff | Todas las palabras sobre a y b de longitud 1 a 4 | 30 | Borrar el primer símbolo |

Estos dominios positivos breves se eligieron por coste y representación. No se seleccionarán filas según el efecto de las mutaciones. Las especificaciones de salida de Robertson son nuestra interpretación de las operaciones sobre cintas, con el origen en el primer símbolo de entrada. Se verificará el contenido continuo de salida sin omisiones interiores ni símbolos residuales. Una palabra vacía de salida exige una cinta blanca.

## Controles y análisis

1. Verificar SHA-256 de cada fuente frente a la lista siguiente. Ejecutar las 127 entradas mediante la referencia directa de [replication/programs.py](../replication/programs.py) hasta 256 pasos para contrastar las tareas. Comprobar las trazas de la MTU limpia en el motor real de JFLAP 7.1 antes del tratamiento. Una discrepancia en la referencia, el motor o el adaptador se diagnosticará y documentará antes de continuar.
2. Aplicar las mismas 82 variantes persistentes de [replication/study_external.py](../replication/study_external.py) al intérprete propio. Los programas externos se mantienen fijos. Se esperan 10 414 ejecuciones de variantes a 64 pasos simulados, con un límite de 100 000 transiciones de JFLAP por ejecución. Un fallo del motor o del decodificador interrumpirá el experimento.
3. El análisis principal usa un prefijo de **32 pasos**, igual que la replicación anterior. Se recorta cada traza justo al alcanzar READY o ACCEPT en el paso 32. En la sensibilidad de **64 pasos** se usa su totalidad. Son los mismos pares. Un límite con READY en cualquiera de los dos lados censura la comparación terminal. Se cuentan por separado las diferencias en el prefijo disponible en ambos lados.
4. En pares que terminan en ambos lados se compararán los siete observadores de la replicación, desde el veredicto hasta el seguimiento completo. Se define recuperación como una discrepancia en alguna frontera, incluida la inicial, con identidad terminal en fase, pasos, estado, posición, cinta e historial de movimientos. Se contará por separado la detección adicional al omitir la frontera inicial. Conservar testigos de la primera discrepancia y del final, y resultados por programa, procedencia y operador. En cada pareja se conserva el primer paso y los campos discrepantes cuando los haya.

Los casos, operadores y programas de una misma colección son dependientes. Esta extensión mide replicabilidad descriptiva en fuentes distintas, sin inferir frecuencia de defectos reales ni independencia estadística. Los resultados se refieren a la traducción de tablas al modelo común. Se identificarán las desviaciones de este plan.

## Huellas de los archivos originales

```text
9ee41cd97b75b12014d233d66064a9a42de23daac28a1ae158f5f6ff85495187  binaryIncr.txt
0f3f1c2a9dc811c7a0bb4f0a2e383f91bd9bc69cc3be549f2ca10e32726c6749  unaryDup.txt
b093d20ed46afe7bb42aade89d124b089a9328c61349384a49876113532f9112  Unary Addition.jff
74c38c3f58485d1aeee930cff03844add6e20da2cc503e178203da7e1fcaef5e  Unary Subtraction.jff
477111933ff03eeb7c6279c16b75a6ec74a44f74a7f9e985a48377cb3da078e7  Reversal.jff
ae1e28da1a35a88c8ba79ada332b89517fee8bc978ec056034040bace13d108b  Insert a Symbol.jff
d9518978ea1da23915249542a34724d4a05af8bd300a943a2c5c5c869e91614a  Delete a Symbol.jff
```
