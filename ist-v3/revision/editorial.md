# Dictamen editorial simulado de IST · Paper 2 v3

**Modalidad** · Short Communication, *Information and Software Technology*.

**Lectura independiente de IA** · GPT-6.3 Astra Ultra. Este informe carece de revisión humana y de autoridad editorial.

**Manuscrito** · [Which mutations disappear when test oracles require decodable runs?](../Paper-2-IST-v3.pdf), siete páginas. SHA-256 comprobado `4EF856438952B6F79961320D3EACBFD07864D93EB646F5B3249F2D381FED87BF`.

**Recomendación científica simulada para IST** · Revisión menor. Recomiendo someter la comunicación a arbitraje especializado en pruebas de software. Afinaría dos frases para que el lector distinga los paneles y pueda interpretar el contador tras perderse la decodificación.

**Decisión sobre una nueva lectura privada de Fable** · **APPROVE**. La tabla de desenlaces y la identificación de la transición que restaura el separador satisfacen las dos condiciones científicas decisivas del dictamen de Claude sobre v2. Las precisiones propuestas permiten debatir esta versión tal como está. Esta decisión se limita a la lectura privada.

## Pertinencia para ingeniería de software

La pregunta del título tiene una consecuencia práctica. Si un mutante daña la estructura que lee el oráculo, exigir que sea legible durante toda la ejecución selecciona casos según el efecto de la propia mutación. El 97,8 % parece describir el rendimiento de una estrategia hasta que se advierte que faltan 36 de las 42 ediciones activadas. Un equipo que compare oráculos puede aplicar mañana la misma comprobación a pruebas con salidas estructuradas. Basta con publicar cuántas ejecuciones y variantes entran en cada comparación y clasificar las exclusiones antes de calcular tasas.

El ejemplo añade algo que una simple discusión de terminaciones anómalas dejaría abierto. Una estructura puede recuperarse antes de salir y borrar la evidencia transitoria. La utilidad de observarla por pasos depende de las demás entradas de la batería. Esta es una contribución breve defendible. Su límite editorial es la generalización desde una única implementación unaria con defectos sintéticos. Cambiar de programas vuelve a poner a prueba el mecanismo, pero conserva la misma mutación.

## Contraste con las objeciones de la segunda ronda

| Objeción | Evaluación de v3 |
| --- | --- |
| R1. Denominadores y oráculo físico | Resuelta en el resumen y §3. La tabla 1 cubre las 7 536 activaciones. Frente al intérprete limpio difieren 3 684 de 3 775 salidas. Al añadir los 2 825 atascos se llega a las 42 ediciones. Solo bajo una política que también avisa de 936 cortes inconclusos se obtienen 7 445 alertas, incluidas 5 146 de 5 237 ejecuciones malformadas. La prueba frente al simulador responde a otra pregunta. |
| R2. Dependencia de dos ediciones | Resuelta en §§3–5. Sin `erase_007` quedan 365 de 365 recuperaciones. Sin `erase_095` desaparecen las 91 coincidencias. Otras 89 entradas del primer panel ya revelan esa edición. En los transductores las 117 salidas emparejadas la ocultan y un par alcanza el límite. El efecto a nivel de edición cambia con la batería. |
| R3. Selección y umbral | Resuelta para una inferencia descriptiva. El resumen ya da 417 de 7 536 y seis de 42. El §3 explica el cero del veredicto, las cuatro ediciones de movimiento, los 1 335 cortes del prototipo y la edición exclusiva de los cortes. Remuestrear programas mantiene fija la selección de ediciones. El intervalo degenerado del prototipo solo describe la muestra observada. |
| R4. Invariante y reparación | Resuelta en §4. La bandera requiere inspección en cada frontera y prescinde de una referencia. Las reglas 45 y 47 confluyen en el marcador y la 72 escribe el separador en otra posición. Se repararon 286 de 375 omisiones, con 131 nuevas omisiones en la misma acción y 89 huecos finales. Ninguna de las 5 412 fronteras limpias activó la bandera. |
| R5. Interés para IST | Resuelta en §§1 y 6. Du y colaboradores motivan distinguir desenlaces, Li y Offutt contextualizan frecuencia e invariantes y Korat aporta el antecedente del oráculo parcial. La contribución metodológica se entiende sin conocer JFLAP. El texto acota la firma reducida a una exploración y advierte que una optimización inocua puede cambiar el contador. |

## Dos precisiones de bajo coste

1. En *Methods* del resumen añadiría «We then replayed the 50 unary edits on 127 inputs to seven transducers.» Así se entiende de dónde proceden las seis tareas con coincidencias de *Results*. El §5 distingue correctamente las dos ediciones elegidas primero y las otras 48. Todas las 2 113 salidas emparejadas de esa segunda etapa fueron discordantes.
2. En §3 aclararía qué sigue contando el arnés cuando falla la lectura. Una formulación posible es «After decoding fails, the action counter records boundary crossings, which may no longer represent valid source actions.» La distinción figura en la [nota del análisis](../../v3experiment/outcomes/README.md) y evita confundir el contador físico de fronteras con el de acciones fuente de FC.

## Presentación y verificación

Inspeccioné las siete páginas renderizadas en gris. La tabla cabe en la página 3, aunque la regla superior queda muy próxima a la leyenda. La figura de la página 4 utiliza las dos cintas registradas para `bb3_0120` y hace visible el cabezal con marco y triángulo. Conviene distinguir en la lectura los números de paso de la figura y los índices XML del párrafo, que ya indica su base cero. No observé recortes ni citas sin resolver.

El PDF contiene 1 978 elementos al separar por espacios el texto extraído con PyMuPDF. Sumar 200 por la tabla y 200 por la figura da 2 378, incluso contando su texto dentro de la extracción. Queda margen frente al criterio de trabajo de 2 500. El resumen estructurado tiene cinco apartados y 155 elementos incluidos los rótulos. Hay cinco palabras clave y cinco [destacados](../highlights.txt) de 72, 76, 64, 72 y 75 caracteres. Se citan las diez entradas de la [bibliografía](../references.bib). El fuente, la bibliografía y la figura coinciden byte a byte con el ZIP LaTeX. Utilicé los criterios editoriales documentados para las rondas anteriores. No pude revalidar en línea la [guía vigente de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors).

Leí el fuente, la [nota bibliográfica](../lit/nota.md), el dictamen final de Claude sobre v2 y los planes y resultados archivados de v3. Ejecuté con Python 3.12 y `-B` los módulos `v3experiment.outcomes.analysis` y `v3experiment.mechanism.check`, además de las cinco pruebas de `v3experiment.transfer.test_panel`. Pasaron todas las comprobaciones. No ejecuté JFLAP, recompilé el artículo ni cotejé cada referencia con su original. Las igualdades de cintas no archivadas íntegramente dependen de los indicadores guardados. Tampoco verifiqué de manera independiente la fecha de fijación de los planes.

## Antes de un envío real

Quedan pendientes la revisión y aprobación personal del autor, la actualización veraz de la declaración de IA, la validación de los roles CRediT, la declaración editorial de intereses y la disponibilidad de datos. Bajo la opción C documentada para este proyecto, corresponde comprobar permisos y citar y enlazar un depósito o explicar una imposibilidad real. El paquete privado sigue pendiente de autorización. Ninguno de estos trámites se ha efectuado en esta lectura.

## Adenda · Versión final comprobada

**SHA-256 del PDF** · `095C295FB91F3D0DE5E8027146B15A923176EF274294EB579E839E6E629BB94C`.

Las dos precisiones quedan resueltas. El resumen identifica las 127 entradas y los siete transductores del segundo panel. El §3 explica qué mide el contador tras un fallo de decodificación. La figura diferencia los pasos físicos de los índices XML. Reconté los 604 pares con igual veredicto de la segunda etapa en `comparisons.tsv`. En 509 cambiaron ambos campos, en 85 solo el contador y en diez solo la cinta. Revisé las siete páginas y estimé 2 437 palabras equivalentes con el mismo criterio.

**Juicio científico simulado** · Favorable al arbitraje externo como Short Communication, sin correcciones editoriales pendientes sobre la ciencia.

**Nueva lectura privada de Fable** · **APPROVE**. Se mantienen los trámites pendientes para un envío real.
