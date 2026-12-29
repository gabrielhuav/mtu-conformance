# Q3. Selección de mutantes según el desenlace

Dos estudios empíricos documentan que el resultado de una ejecución determina qué mutantes entran en un análisis posterior. Cada uno delimita una pregunta específica. La exclusión por falta de una configuración final decodificable y su efecto sobre la comparación de oráculos se documentan aquí en el propio estudio de intérpretes. Estos antecedentes no permiten estimar la frecuencia de esa práctica ni atribuir un sesgo a los estudios citados.

## Tiempos de ejecución

Pedro Delgado-Pérez, Ana Belén Sánchez, Sergio Segura e Inmaculada Medina-Bulo, [*Performance mutation testing*](https://doi.org/10.1002/stvr.1728), *Software Testing, Verification and Reliability* 31(5), e1728, 2021. La bibliografía de antecedentes ya incluye la clave `delgado`.

En [§6.2, pp. 14–15 del manuscrito](https://idus.us.es/server/api/core/bitstreams/53c58383-05ea-4bb4-ad6e-df3c9c8dc3a1/content#page=15), los autores explican que, entre los mutantes que superaron las pruebas funcionales, retiraron de la evaluación de rendimiento aquellos cuya ejecución agotó el tiempo. Al interrumpir la ejecución desconocían si el comportamiento funcional acabaría cambiando.

> Therefore, we discarded those mutants causing a timeout in our evaluation.

En [§7.2, tabla III, p. 16](https://idus.us.es/server/api/core/bitstreams/53c58383-05ea-4bb4-ad6e-df3c9c8dc3a1/content#page=16), los autores atribuyen explícitamente a esa exclusión la diferencia entre los mutantes potencialmente válidos y los clasificados como detectados o supervivientes. En la fila de XmlRPC++, de 112 mutantes tradicionales potencialmente válidos, 65 quedaron detectados y 17 sobrevivieron con el umbral de 0,1. El texto confirma que 30 agotaron el tiempo. La unidad que se excluye es el mutante. El vencimiento del plazo deja sin observar la duración completa.

## Oráculos de calidad de conducción

Gunel Jahangirova, Andrea Stocco y Paolo Tonella, [*Quality Metrics and Oracles for Autonomous Vehicles Testing*](https://doi.org/10.1109/ICST49551.2021.00030), IEEE ICST 2021, pp. 194–204. La [ficha institucional](https://portal.fis.tum.de/en/publications/quality-metrics-and-oracles-for-autonomous-vehicles-testing/) identifica la publicación. Es un artículo distinto del de Jahangirova et al. de 2020 sobre propagación de errores en Java.

En [§IV-B, RQ3, p. 9 del manuscrito y tabla IV](https://tsigalko18.github.io/assets/pdf/2021-Jahangirova-ICST.pdf#page=9), los autores simularon 50 mutantes de cada modelo y calcularon las métricas de conducción para los 61 que quedaron tras aplicar esta regla.

> We excluded 22 mutants of DAVE-2 and 17 of Chauffeur because they were experiencing either a crash or line crossing.

Usaron los 28 de DAVE-2 para ajustar los umbrales y los 33 de Chauffeur para evaluar la detección. Por eso el 100 % de la columna *Mutants Killed* en varias filas de la tabla IV representa 33 mutantes. Las colisiones y los cruces de línea son incidentes de conducción observados en el simulador. El software puede completar la ejecución. Los autores buscaban medir el deterioro de la conducción incluso cuando no se producían incidentes críticos, como explican al discutir [RQ2, p. 7](https://tsigalko18.github.io/assets/pdf/2021-Jahangirova-ICST.pdf#page=7).

## Redacción breve para el artículo

> Delgado-Pérez et al. excluded timed-out mutants from their performance evaluation. Jahangirova et al. excluded 39 of 100 mutants after simulated collisions or lane-line crossings. We examine how requiring a decodable exit changes which runs and variants enter our oracle comparison.

En ambos antecedentes ya se habían ejecutado los mutantes. Un error de compilación impide llegar a esa etapa. En el intérprete, una ejecución puede terminar y dejar una representación indescifrable. La distinción entre ejecuciones y variantes importa porque descartar una ejecución solo elimina la variante del análisis si ninguna otra ejecución suya satisface el criterio.
