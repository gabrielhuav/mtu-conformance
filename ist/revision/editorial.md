# Dictamen editorial interno · Paper 2 · IST · v1

**APPROVE para la lectura crítica de Claude.** No encontré bloqueantes para esa etapa. La decisión se limita a la preparación del manuscrito para una segunda lectura interna. La aprobación humana, el arbitraje de la revista y la autorización de envío siguen pendientes. No se ha transferido el manuscrito a ningún servicio.

**Versión examinada** — [Paper-2-IST-v1.pdf](../Paper-2-IST-v1.pdf), 23 páginas. SHA-256 calculado sobre el PDF congelado `8DC643C07027D0828AEAE2360A7A2CF03F0D40EC0E816A4A5CEE1AB771E3590D`.

## Fundamento y comprobaciones

- **Pertinencia.** El [alcance de IST](https://www.sciencedirect.com/journal/information-and-software-technology/about/aims-and-scope) incluye pruebas, verificación y validación. Las secciones 3.4, 4.3–4.5 y 6.1 permiten evaluar una decisión de ingeniería concreta. Un equipo que ya conserva el historial de movimientos puede medir qué errores localiza al observar también la carga y los pasos intermedios. El texto distingue entradas que revelan un fallo de variantes diferentes detectadas. La comparación de costes acota qué puede inferirse de una ejecución con la misma salida.
- **Extensión y portada.** Contrasté la [guía de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors) con el artículo. Para *Research Paper* conté 7.222 unidades separadas por espacios en el texto extraído, referencias incluidas. Sumando 200 por cada figura y tabla resulta una estimación conservadora de 9.022 frente al máximo de 15.000. El resumen tiene 148 palabras incluidos los cinco encabezados requeridos, con límite de 300. Hay seis palabras clave en inglés. Los cinco [highlights](../highlights.txt) miden 81, 79, 74, 77 y 80 caracteres contando los guiones, espacios y puntos. La firma visible, las dos afiliaciones y la correspondencia son compatibles con revisión simple anonimizada.
- **Formato.** [La fuente](../main.tex) usa `elsarticle` con `preprint,12pt` y `elsarticle-num`. El [ZIP LaTeX](../Paper-2-IST-LaTeX.zip) es plano, de acuerdo con las [instrucciones de Elsevier](https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions). El TEX, el BIB y los cuatro PDF de figuras coinciden byte a byte con los archivos locales. Incluye además el BBL con 24 entradas. Inspeccioné las 23 páginas renderizadas, con especial atención a portada, cinco tablas editables y cuatro figuras vectoriales con fuentes incrustadas. No vi recortes ni solapamientos evidentes. La página 5 dedica bastante espacio a una sola figura. No hay referencias sin resolver marcadas con `??`.
- **Atribución.** La introducción distingue la reconstrucción de Copstein y Melo [1], la revisión de Rico Espluga [2] y el intérprete propuesto. La tabla 1 y los agradecimientos mantienen esa distinción. Identifiqué 16 destinos DOI y ocho enlaces de GitHub con revisión fijada en el PDF. Las leyendas declaran la asistencia en el código gráfico. La declaración final explicita la intervención de IA y la validación humana pendiente.

## Prioridades para la lectura crítica

1. **Comprobar si la contribución se entiende sin consultar las tablas.** En el resumen conviene nombrar catálogo, transductores e intérprete unario y definir una pareja evaluable. El último panel produjo 0 casos adicionales entre 1.253 evaluables de 4.150 intentos. La selección de apenas el 30,2 % condiciona la lectura del cero. El tercer *highlight* omite ese resultado.
2. **Distinguir rendimiento del oráculo y alcance de la muestra.** En la tabla 3 se verifican 1.777 − 1.003 = 774 y los incrementos interiores de 8, 10 y 0 a 32 pasos. La mejora interior del prototipo se concentra en palíndromos e incremento. Pedir a Claude que contraste la utilidad práctica que defiende la sección 6.1 con esa concentración, la reconstrucción retrospectiva de E y la ausencia de nuevas variantes frente a T en pares completados. La tabla 4 ganaría claridad si mostrara E junto a A y T.
3. **Delimitar el resultado formal.** La sección 5.2 separa los costes de fase asumidos en Lean de las comprobaciones del XML y de la ejecución Java. Conviene conservar esa condición en el cuarto *highlight* y explicar en el resumen qué significa JFLAP para lectores ajenos al simulador.
4. **Mejorar las referencias de software.** Citar directamente JFLAP 7.1 y Lean 4.12.0. El libro y el ejemplo archivado de Rodger y Finley [15] documentan el comparador. Para las fuentes web, hacer visibles las URL completas y fechas de acceso también en papel. Varios enlaces quedan detrás del texto «Source snapshot».

## Pendientes que sí impiden considerar la versión lista para envío

- El autor debe revisar críticamente el artículo, las referencias, el código y los resultados, confirmar CRediT y aprobar la versión final. Verificar la identificación exacta de las herramientas de IA y actualizar la declaración según el trabajo efectivamente realizado. Completar la declaración editorial de intereses.
- Resolver la opción C de la [guía de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors). Revisar permisos, depositar el material autorizado y enlazarlo y citarlo, o justificar una imposibilidad real de compartirlo. El [paquete local](../REPLICATION.md) sigue siendo privado.

**Límites de esta revisión.** La guía se consultó mediante el texto indexado de la página oficial, cuya apertura directa falló. Verifiqué el contenido de los enlaces incrustados sin validar cada destino, licencia o dato bibliográfico. No recompilé el manuscrito, repetí los experimentos ni certifiqué las pruebas formales. Este dictamen no estima la probabilidad de aceptación.

## Adenda · Reevaluación frente a `14d3ad7`

**APPROVE para la revisión crítica interna de Claude.** Verifiqué las 24 páginas y la huella SHA-256 del PDF `C7FB64865C56193FC9DD7C329202B5506D589C9D36151C21213D3966FF4E99D6`.

El resumen de 141 palabras identifica los tres paneles y contextualiza el cero del intérprete unario con 1.253 de 4.150 pares evaluables. Recalculé las siete filas y los totales de la tabla 4. La nueva columna E separa las ocho detecciones de carga en borrado de las diez interiores en incremento. Los totales T, E y A coinciden con la tabla 3. La página 24 incluye JFLAP 7.1 [20] y Lean 4.12.0 [26]. Los cinco *highlights* miden entre 79 y 84 caracteres, incluyen el resultado nulo y precisan los supuestos de la prueba.

Sin bloqueantes para esta lectura. Conviene restituir «among completed pairs» en la frase del resumen sobre las mismas variantes, dado que los prefijos excluidos aportan otras. Siguen pendientes los requisitos de envío del dictamen anterior.
