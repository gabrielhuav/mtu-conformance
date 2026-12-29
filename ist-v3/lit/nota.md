# Desenlaces e invariantes en la comparación de oráculos

La pregunta de ingeniería es qué ejecuciones y qué variantes siguen representadas al exigir una salida interpretable. La mutación puede alterar esa salida. Conviene presentar primero los desenlaces de todas las activaciones y después el resultado de la comparación entre las ejecuciones que la admiten. Una variante sin ejecuciones comparables queda fuera del análisis y su ausencia no demuestra que haya sobrevivido a los oráculos.

## Qué se pierde al filtrar por desenlace

**Du, Palepu y Jones (2023), `du`.** En diez proyectos Java separaron los fallos de los oráculos de prueba, los de las comprobaciones internas del código y las terminaciones por excepciones externas a ambos. En Commons JEXL, de los 2 281 mutantes detectados por al menos una terminación de este último tipo, 548 solo se detectaron así. La [sección 5, RQ2, p. 721](https://superhangdu.com/publications/issta-23/conference-paper.pdf#page=7) da el desglose. En la [p. 722](https://superhangdu.com/publications/issta-23/conference-paper.pdf#page=8), la tabla 3 cuenta ejecuciones fallidas y la figura 3 muestra las intersecciones por mutante. [ISSTA 2023, pp. 715–726](https://doi.org/10.1145/3597926.3598090).

> In Commons JEXL, Du et al. found 548 mutants killed only by crashes.

El estudio muestra que el tipo de desenlace importa al atribuir detecciones. No estima el sesgo de exigir una salida decodificable. Al descartar los fallos por excepción se perderían esas detecciones, aunque otros ensayos del mismo mutante podrían conservarse. La desaparición de variantes completas del conjunto comparable se mide en el panel de intérpretes. Un límite de ejecución tampoco prueba por sí solo que el programa no termine.

## Qué comprueba la bandera

**Boyapati, Khurshid y Marinov (2002), `korat`.** La [sección 4.2, p. 129](https://mir.cs.illinois.edu/marinov/publications/BoyapatiETAL02Korat.pdf#page=7) explica cómo usar `repOk` después de una operación para comprobar si se conserva el invariante de clase. Es un oráculo parcial. Una estructura puede satisfacer el invariante y contener datos erróneos. La bandera del intérprete aplica esta idea en cada frontera fuente y recuerda si alguna comprobación falló, incluso si la representación vuelve a ser legible. No necesita consultar una ejecución de referencia. La inspección de cada frontera sigue siendo necesaria. El [DOI de las actas de ISSTA 2002, pp. 123–133](https://doi.org/10.1145/566172.566191) identifica la edición citada.

> Boyapati et al. describe checking a representation invariant after a method call as a partial oracle.

**Li y Offutt (2017), `li`.** Su estrategia SIOS comprueba invariantes del modelo tras cada transición. OS5 añade campos de objetos y parámetros y valores de retorno. Las [definiciones, pp. 378–379](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=8) y la [discusión, §5.5.2, p. 392](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=21) sustentan la comparación. La [tabla 5, p. 385](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=14) da proporciones medias de 0,53 para SIOS y 0,61 para OS5 con cobertura de aristas, y 0,56 y 0,63 con cobertura de pares de aristas. El 80 % se refiere a los fallos que reveló OS5. Los autores generaron las entradas para satisfacer invariantes del modelo y [aproximaron el coste con el número de aserciones distintas, p. 381, ec. 1](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=10). Esta medida cuantifica el trabajo de escribir aserciones y no permite inferir el coste de observar una cinta. [IEEE TSE 43(4), 2017, pp. 372–395](https://doi.org/10.1109/TSE.2016.2597136).

> In model-based tests, Li and Offutt’s state invariants caught over 80% of the failures detected by their most detailed per-transition oracle, with fewer assertions.

**Matiz sobre la frecuencia.** La [tabla 8 y el texto de RQ2, pp. 387–388](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=16) aconsejan hablar de diferencias medias pequeñas. Los autores declaran significativas algunas comparaciones, aunque en OT1 frente a OS1 con cobertura de aristas la tabla informa de 0,0969 y la prosa incluye ese par entre los rechazos al nivel 0,05. Es preferible evitar tanto un recuento de contrastes significativos como una afirmación general de ausencia de significación.

[extra.bib](extra.bib) contiene las dos claves nuevas. La clave `li` ya figura en la bibliografía anterior.
