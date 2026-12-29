# Arbitraje empírico de la segunda versión

**GPT-6.3 Astra Ultra** · Revisión interna simulada para *Information and Software Technology*, modalidad *Short Communication*.

**Documento identificado** · `ist-v2/Paper-2-IST-v2.pdf`, SHA-256 calculado `A37F88D831165B5C3B15F066DE963072757AE27ED5F0DEF6D484010D2D91FE65`. Evalué el texto de `ist-v2/main.tex` y contrasté el diseño con `v2experiment/plan.md` y el dictamen de Claude sobre v1.

**Decisión científica simulada para IST — Revisión menor.** Se cumple la regla primaria. El aporte más convincente es el contraejemplo reproducible de una representación rota que deja una salida física indistinguible. El alcance de la recomendación práctica merece dos precisiones sobre selección y cobertura. La evidencia sostiene una comunicación breve sobre este arnés.

**Paso a un nuevo arbitraje crítico de Fable — APPROVE.** Los datos permiten someter el resultado a crítica independiente ya. Esta decisión interna no equivale a aceptación por IST ni autoriza el envío. La aprobación del autor, la atribución efectiva de contribuciones y la disponibilidad del paquete para publicación siguen pendientes de resolución por el autor.

## Qué comprobé

Con Python 3.12.14 escribí comprobaciones independientes en memoria. Partí de la copia local de `external_suite/.cache/3x2.txt` con la huella del importador. Excluí los programas antiguos por identificador y simulé directamente cada tabla usando un conjunto de posiciones marcadas. Reproduje pasos y marcas en blanco para 1 017 tablas y la elección de entrada, duración y marcas finales para los 204 programas. Hubo 88 cortos y 116 largos, con 8 a 53 acciones. El SHA-256 de `programs.tsv` coincide con el del protocolo. No puedo fechar independientemente el cierre de ese protocolo interno.

Verifiqué el cruce completo de cada programa con las variantes, la activación frente a las visitas limpias, las 5 412 vistas de referencia por intérprete y el anidamiento de los predicados. Recalculé los seis predicados del prototipo desde `prototype/run/first/{clean,variants}.log` para cada ejecución terminada. Los 16 728 intentos tienen registro de cierre. Las 450 239 comparaciones de contador y longitud corresponden a variantes, con otras 5 412 limpias y cero discrepancias. Para unaria reconté las filas de `pairs.tsv`, contrasté la carga, las acciones y los testigos de movimiento archivados.

| Panel | Activadas | Elegibles | D | F | FC | T | E | A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Prototipo corto | 2 078 | 1 430 | 1 077 | 1 427 | 1 430 | 1 430 | 1 430 | 1 430 |
| Prototipo largo | 2 602 | 1 915 | 1 210 | 1 908 | 1 915 | 1 915 | 1 915 | 1 915 |
| Unario corto | 3 296 | 215 | 0 | 174 | 206 | 208 | 215 | 215 |
| Unario largo | 4 240 | 202 | 0 | 195 | 202 | 202 | 202 | 202 |

De 26 928 intentos, el prototipo tuvo 1 335 activaciones truncadas. En unaria la exclusión por primera categoría aplicable suma 5 237 inválidas, 1 267 bloqueos y 615 límites. Entre las inválidas hubo también 1 558 bloqueos y 321 límites físicos, ya contabilizados. La sensibilidad compuesta de 408/5 654 da 7,2 %. No estima qué detectaría FC en los datos ausentes.

Repetí 10 000 extracciones comunes de 204 programas con reemplazo, semilla 20261229, en el orden del manifiesto. Dividí las sumas FC/A en cada extracción e interpolé los percentiles 2,5 y 97,5. Ningún denominador fue cero. Resultan 3 345/3 345 con intervalo 100–100 % y 408/417 con intervalo 96,4200–99,0632 %. Ambas arquitecturas superan los umbrales pactados. El intervalo degenerado refleja que el prototipo no perdió casos en esta muestra. El remuestreo conserva fijas las ediciones y la familia de programas.

## Qué cambia respecto del dictamen sobre v1

- **M1 y M2.** Confirmé la igualdad de conjuntos de variantes detectadas por F y A, 25 y 6 en los paneles nuevos. En los antiguos del prototipo son 47 y 73. Las 14 mejoras de T sobre F proceden del contador. Las ocho mejoras de A sobre E en palíndromos se reparten 6, 1 y 1 entre tres variantes y las diez de incremento proceden de una. La v2 reconoce esa concentración.
- **M3.** Queda explícito el uso de posiciones sucesivas en T unario y de instrumentación previa para F. Los nueve fallos unarios de FC proceden de `erase_007` en programas cortos. Dos cambian el orden de movimientos y los nueve divergen en la carga. La comparación FC más carga es retrospectiva. Los tres controles construidos separan contador, historial e interior, y hay seis incidencias previstas al alterar solo el registro.
- **M4.** En el panel antiguo E ya detectaba 379/379 pares elegibles. También en ambos paneles nuevos E agota el denominador. El aporte adicional procede del estudio retrospectivo de las exclusiones. De las 5 237 inválidas nuevas, 3 358 alcanzaron veredicto físico, 478 coincidieron en veredicto, 107 admitieron lectura local final y 94 coincidieron en estado y contenido relativo. En 91 coincidió la firma completa. En el catálogo anterior fueron 69 de 343, repartidas en 29 programas. No agrupé los dos paneles.
- **M5 a M7.** El texto incorpora los antecedentes centrales, retira la antigua argumentación de coste y describe asistencia de IA en métodos. No audité las fuentes bibliográficas ni las declaraciones personales.

Crucé por variante y caso `physical.tsv`, `posthoc.tsv`, `invalid_exits.tsv`, `clean_exits.tsv` y `pairs.tsv`. En los 91 y 69 testigos comprobé los once indicadores de igualdad, los campos disponibles de salida, el prefijo informado y el índice estrictamente interior. Al dividir la cinta dos en bloques, la primera captura inválida incumple la gramática y sustituir el blanco anterior a la cabeza por un separador la restaura. La salida sí la cumple. Todos corresponden a `erase_095`. Los 91 programas distintos muestran repetición del mecanismo bajo una sola edición.

## Cambios que recomendaría antes de enviar

1. **Mostrar la selección por edición junto al porcentaje principal.** De 82 y 50 ediciones se activan 26 y 42, y solo 25 y 6 aportan casos elegibles. En unaria son 417/7 536 activaciones (5,5 %) y 190/204 programas. Las 180 activaciones de `erase_095` quedan fuera. Dentro de `erase_007`, FC recupera 43/52 (82,7 %). Añadir estos denominadores explica cómo puede coexistir un 97,8 % global con un rendimiento menor para una edición específica. La regla primaria es agregada y sigue cumpliéndose.
2. **Precisar el alcance del bit persistente.** En `observables/check.py` la gramática de la cinta dos ya forma parte del decodificador. El aporte es conservar el síntoma hasta la salida. De 5 237 primeras invalideces, 3 970 se clasifican por esa gramática, 816 por estado, 337 por cambio de extensión y 114 por posición de cabeza. Esas categorías no miden sensibilidad del bit durante toda la ejecución. Recomiendo nombrarlo como indicador de la gramática de la cinta dos y mantener los otros controles de validez. No se ha evaluado el coste ni la cobertura global del monitor.
3. **Identificar la parte exploratoria en el método.** El plan contempla leer localmente la salida cuando sea posible. La firma física ampliada, la búsqueda de separadores y los controles diseñados son posteriores. Una frase que lo diga al introducir la repetición física y una nota con los cero remuestreos indefinidos completarían el informe del protocolo.

## Límites de la reproducción

También pasaron `python -B -m v2experiment.selection`, `python -B -m v2experiment.analysis`, `python -B -m v2experiment.flag` y las 12 pruebas de los módulos `prototype.test_study` y `unary.test_study` de ese paquete. No ejecuté JFLAP ni regeneré los ensayos Java. Revisé la comparación en `Physical.java`. Para las cintas uno y cuatro, y para parte de la comparación limpia en la primera frontera inválida, la verificación depende de indicadores archivados. El paquete permite volver a obtenerlos con dependencias externas. La auditoría confirma los recuentos y la coherencia de los registros, con esa limitación sobre la ejecución física.

## Adenda sobre la versión cerrada

**GPT-6.3 Astra Ultra** · SHA-256 comprobado de `ist-v2/Paper-2-IST-v2.pdf` `C01EC0148993DD7B45D5B4D27E5406EC9F752685E43DA7EDC00D3177A13AF4BB`.

Contrasté el texto del PDF y el fuente actualizado con los recuentos. Se resolvieron las tres observaciones. Se informan la selección por edición y programa, el 43/52 de `erase_007`, los denominadores positivos del remuestreo y el carácter exploratorio de los controles y la comparación física. La gramática se identifica como comprobación parcial del decodificador. Volví a cruzar los registros de las 180 activaciones de `erase_095`. En las 180 consta la pérdida del separador, 89 conservan una cinta inválida al salir y 91 recuperan la firma completa. El texto distingue acertadamente las detecciones por prueba de las variantes detectadas por la batería.

**Dictamen científico simulado para IST — Aceptar como comunicación breve desde el punto de vista empírico.** Se mantienen los límites de reproducción indicados arriba.

**Decisión final para paso a Fable — APPROVE.** Sin bloqueo empírico para ese arbitraje. El envío real sigue sujeto a la revisión y autorización del autor y a resolver la disponibilidad de los materiales.
