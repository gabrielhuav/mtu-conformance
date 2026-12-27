# Estudio piloto para el paper 2

Este documento conserva el plan y los resultados del piloto inicial. Se completaron después la [prueba de preservación](../proof/README.md), la [comparación de tres intérpretes](../comparison/README.md) y la [observación de las configuraciones intermedias](../observables/README.md). La [etapa con programas externos](../replication/README.md) conserva las 54 variantes y añade 28 en otras cuatro fases. El equipo que realizó la réplica es el mismo.

**Título de trabajo**

*When Correct Outputs Hide Incorrect Simulations: Differential Testing of Turing Machine Interpreters at Step Boundaries*

**Pregunta.** ¿Qué defectos quedan ocultos al observar solamente el resultado terminal de un intérprete y cuándo compensa comparar estados intermedios?

## Protocolo

Se compara una máquina ordinaria ejecutada directamente en Python con el programa codificado que recibe una máquina fija en JFLAP 7.1. Se observan los estados READY, ACCEPT y REJECT. Los micropasos internos del intérprete se cuentan por separado. Las configuraciones de JFLAP se leen con Java. El cursor de la cinta física se coteja con la suma de movimientos registrados y se compensa la inserción de blancos por la izquierda.

El ejecutor directo y el codificador comparten la descripción fuente y la función que asigna códigos a los estados. La dinámica de la cinta, la selección de reglas y el manejo de la cabeza se implementan por separado. La lámina tiene además un criterio analítico de aceptación. Un error compartido de codificación podría pasar inadvertido. Se requiere una réplica independiente.

- La máquina de la lámina se evalúa con las 511 palabras binarias de longitud cero a ocho.
- Ocho comprobaciones cubren recuperación de una escritura, aceptación inicial, ausencia de reglas, bucle, extensión por la izquierda, dos finales alcanzados por separado y permutación de reglas.
- Se construyen 16 casos con dos escrituras sucesivas en la misma posición. La segunda restablece el valor original para cualquiera de los cuatro símbolos leídos.
- Se generan 32 programas con semilla 731027. Cada uno tiene entre dos y seis estados y una probabilidad de 0,68 de incluir cada regla de un estado ordinario. Se prueban siete palabras binarias hasta longitud dos por programa. La lista completa de entradas está en [inputs.tsv](../results/inputs.tsv).

La ejecución de la máquina fuente se corta si llega a READY con 20 pasos. La referencia y el ejecutor de JFLAP aplican el mismo criterio. Una aceptación en el paso 20 sí se observa. El límite adicional de 100 000 micropasos de la MTU detiene el experimento con error si llega a alcanzarse. Un atasco interno inesperado se trata también como error.

## Sin fallos inyectados

Hubo 759 ejecuciones de la MTU limpia. Las 2 491 fronteras observadas coincidieron con la referencia. Se registraron 342 aceptaciones, 402 paradas sin aceptación y 15 prefijos inconclusos. En la lámina III-225 se reprodujeron 247 aceptaciones y 264 paradas sin aceptación. El conjunto está acotado y no constituye una muestra representativa de todas las MT.

## Con fallos inyectados

Se construyeron 54 variantes del JFF generado. En 48 se sustituye el símbolo escrito por uno de los otros tres para cada combinación de símbolo leído y escritura solicitada. En seis se sustituye una dirección por otra en la transición MOVE, ajustando también el registro para que sea internamente coherente. Así la referencia externa debe detectar el error. Cada variante altera una sola transición. Las mutaciones simulan fallos, no son defectos descubiertos en código de terceros.

Cada variante se ejecuta con 224 casos generados, 16 casos de recuperación sistemática y un ejemplo explicativo. En total son 13 014 ejecuciones. Las filas siguientes cuentan cuántas de las 54 variantes se detectaron al menos una vez en cada familia, sin sumar entre familias.

| Información disponible | 32 programas generados | 16 casos de recuperación | Ejemplo de dos pasos |
| --- | ---: | ---: | ---: |
| Veredicto | 25 | 0 | 4 |
| Veredicto y cinta final | 50 | 38 | 7 |
| Observación terminal completa | 51 | 38 | 7 |
| Todas las observaciones | 51 | 50 | 8 |

La observación terminal completa incluye estado, fase, posición, contenido de cinta, número de pasos y la secuencia L/R/S acumulada. Por eso el ejemplo de dos pasos también controla el poder explicativo de la secuencia de movimientos por sí sola.

- **Programas generados.** Ambos lados terminaron en 11 256 de 12 096 pares. Hubo 89 discrepancias de veredicto. La cinta elevó el recuento a 704, la observación terminal completa a 925 y el seguimiento intermedio lo mantuvo en 925. No hay evidencia de ventaja adicional del seguimiento intermedio sobre la observación terminal completa en esta familia.
- **Resultados inconclusos.** Se excluyeron 840 pares con al menos un corte. En 216 de ellos las observaciones ya divergían antes del límite. No intervienen en las tasas de comparación terminal.
- **Recuperación sistemática.** Los 864 pares terminaron. Se detectaron 68 pares por observación terminal completa y 116 siguiendo todos los pasos. Las 12 variantes adicionales detectadas en esta familia reflejan el diseño dirigido a ocultar errores. No extrapolar el efecto a otros programas.
- **Ejemplo mínimo.** Para la variante `write_01_0` se solicita escribir 1 sobre 0 pero se escribe 0. El primer desacuerdo se observa tras un paso y desaparece tras el segundo. Las dos ejecuciones aceptan con la misma cinta, el mismo estado, la misma cabeza y los mismos movimientos. [Evidencia](../results/recovery.tsv).

El denominador incluye variantes que podrían no activarse o ser equivalentes para una familia. Los pares de prueba comparten máquinas y mutaciones. No son observaciones independientes. La ejecución se diseñó con conocimiento del ejemplo docente. Es un estudio exploratorio sin registro previo.

## Datos y próxima decisión

[Configuraciones base](../results/baseline.tsv) · [Pares por mutación](../results/mutations.tsv) · [Resumen y huellas de JFLAP y del modelo](../results/summary.json).

En los TSV, conservar como texto los códigos de estado con ceros a la izquierda. `data` enumera solo celdas no blancas con su posición entera. `trace` conserva la secuencia de movimientos. En los resultados de mutación, 1 significa diferencia y 0 coincidencia. NA indica comparación terminal indisponible. `first` identifica el paso de la primera discrepancia y `fields` los campos que difieren. El primer desacuerdo observable no identifica por sí solo la línea de código causal.

## Antes de presentar a una revista

1. Congelar este piloto. Definir por adelantado una segunda muestra y un criterio de éxito, reservando programas desconocidos durante el diseño.
2. Separar fallos del programa, del codificador y del intérprete. Añadir errores de búsqueda, estado, finalización y blanco. Medir activación de las reglas y descartar equivalencias justificadas.
3. Aplicar el protocolo en al menos un segundo intérprete de diseño independiente y reconstruir defectos reales publicados. Fijar la misma semántica, representar los alfabetos comunes y verificar los adaptadores por separado.
4. Medir detección, paso del primer desacuerdo y coste en tiempo y memoria frente a las tres alternativas terminales. Reportar incertidumbre por programa y por familia de defecto. Mantener separadas las pruebas diseñadas para recuperación.
5. Revisar el argumento formal y completar la búsqueda bibliográfica. Ya existen una [MTU verificada en Coq](https://doi.org/10.1145/3372885.3373816), [pruebas diferenciales guiadas por intérpretes](https://pldi22.sigplan.org/details/pldi-2022-pldi/32/Interpreter-guided-Differential-JIT-Compiler-Unit-Testing) y [pruebas metamórficas que incluyen autómatas finitos](https://doi.org/10.1016/j.infsof.2026.108150). La hipótesis publicable es delimitar cuándo, por qué y con qué coste adicional un cotejo intermedio descubre errores que parecen corregirse al final.
6. Primera opción editorial, [Information and Software Technology](https://www.sciencedirect.com/journal/information-and-software-technology), por su cobertura de verificación y validación. Su vía de suscripción no cobra tarifa de publicación al autor. Figura en [JIF Q1 de Computer Science, Software Engineering, JCR con datos de 2025, p. 187](https://uefiscdi.gov.ro/resource-832709-JCR-2025.iunie-2026.site.pdf#page=187). Volver a verificar cuartil, modalidad, originalidad y normas antes de enviar.
