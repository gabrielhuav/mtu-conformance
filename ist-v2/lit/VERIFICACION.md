# Antecedentes de los oráculos de prueba

Esta nota coteja los seis trabajos del punto M5 del dictamen con las afirmaciones propuestas para la sección de antecedentes. Se consultaron las secciones que se indican en cada caso. Las frases en inglés son síntesis para la versión breve. La selección procede del dictamen y no permite establecer prioridad.

## Cuándo comprobar

### `xie` · Xie y Memon (2007)

Xie and Memon compared six GUI oracles across four applications. Checking the full GUI at the end often gave the best return per comparison, although some test cases exposed a fault only during execution.

Las secciones 4.5.3, 4.6 y 5 del [manuscrito de los autores](https://www.cs.umd.edu/~atif/pubs/XieMemonTOSEM2006.pdf#page=29) distinguen el número de fallos por comparación del número de fallos detectados. Cuando se cierra una ventana puede perderse la evidencia. El beneficio depende de la interfaz. En los intérpretes se cuentan detecciones y transiciones internas, así que conviene evitar atribuirles la misma relación coste-beneficio. El [artículo de 2007](https://doi.org/10.1145/1189748.1189752) es distinto del de Memon y Xie de 2004, cuya clave es `memon`.

### `li` · Li y Offutt (2017)

Li and Offutt found no statistically significant advantage for checks after each transition over a single round of checks at the end of a model-based test. The latter could still inspect values associated with earlier transitions.

La [sección 4.2, pp. 379–380](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=8) especifica que las estrategias OT consideran los objetos y variables de todas las transiciones que siguen en alcance. Un objeto mutable puede haber cambiado de valor. La [sección 5.5.3, RQ2](https://mason.gmu.edu/~kbaral4/Papers/Li2017.pdf#page=21) precisa el resultado para los dos criterios de cobertura ensayados. La ausencia de significación no demuestra equivalencia. El [registro de IEEE](https://www.computer.org/csdl/journal/ts/2017/04/07529115/13rRUx0gerz) confirma el año del volumen y el [DOI](https://doi.org/10.1109/TSE.2016.2597136). En el estudio de intérpretes, conservar el historial de movimientos es una decisión separada de la frecuencia de comparación.

## Qué estado comparar y qué llega a la salida

### `jahangirova` · Jahangirova, Clark, Harman y Tonella (2020)

Jahangirova et al. aligned traces of faulty and corrected Java methods and measured failed error propagation per execution. For real faults, they observed no such cases in their unit tests but found them in system tests of Closure Compiler.

Las [secciones 4.3 y 4.4](https://arxiv.org/pdf/2011.10787#page=6) explican la correspondencia de puntos de programa mediante los árboles de sintaxis. Las [secciones 5.2.1–5.2.3 y la tabla 7](https://arxiv.org/pdf/2011.10787#page=10) separan fallos reales, mutantes y pruebas de sistema. La cifra de 60 ejecuciones de 528 corresponde solo a Closure Compiler. Aquí se alinean los límites de las reglas simuladas entre codificaciones distintas. El [registro de arXiv](https://arxiv.org/abs/2011.10787) y el [DOI de DataCite](https://doi.org/10.48550/arXiv.2011.10787) identifican un preprint.

### `gay` · Gay, Staats, Whalen y Heimdahl (2015)

Gay et al. used mutation analysis to rank candidate oracle variables on six industrial systems. Oracles that included selected internal variables often detected more faults than oracles that prioritised outputs, with gains depending on the test inputs.

El [análisis de eficacia](https://greg4cr.github.io/pdf/15oracles.pdf#page=12) y la [sección 5.6, tabla 9](https://greg4cr.github.io/pdf/15oracles.pdf#page=17) relacionan el beneficio con la selección de las variables y el tipo de pruebas. El [artículo](https://doi.org/10.1109/TSE.2015.2436920) estudia qué variables observar. Al añadir las configuraciones interiores en los intérpretes se observa antes la misma clase de información lógica, una vez que el oráculo ya dispone del estado final, el historial y la entrada cargada. Los resultados contestan preguntas diferentes.

### `androutsopoulos` · Androutsopoulos, Clark, Dan, Hierons y Harman (2014)

Androutsopoulos et al. studied how information loss relates to failed error propagation. Two of their five conditional entropy measures correlated strongly with propagation failure across the programs studied.

La [sección 7, tablas 4–6](https://discovery.ucl.ac.uk/id/eprint/1429464/1/icse_sq_rob.pdf#page=9) distingue las correlaciones de cada métrica y el tipo de programa. La tabla 4 da valores de Spearman de 0,956 y 0,948 en los experimentos 3 y 4, frente a 0,032 en el quinto. El [trabajo de ICSE](https://doi.org/10.1145/2568225.2568314) estudia asociaciones. Los recuentos directos de divergencias en los intérpretes no estiman entropía ni identifican una causa por sí solos.

## Qué revela el coste

### `delgado` · Delgado-Pérez, Sánchez, Segura y Medina-Bulo (2021)

Delgado-Pérez et al. designed mutations that aim to degrade performance while preserving functionality. They classified mutants that passed the functional tests as only potentially valid.

La [sección 3, definición 1](https://personales.us.es/sergiosegura/files/papers/delgado20-stvr.pdf#page=6) distingue la conservación semántica de la mera superación de las pruebas funcionales. La sección 5 y la tabla I describen siete operadores. El [artículo de Wiley](https://doi.org/10.1002/stvr.1728) ofrece un antecedente para separar coste y funcionalidad. La identidad sobre el número de transiciones de búsqueda en los intérpretes tiene hipótesis propias. Una coincidencia de costes tampoco acredita que se haya escrito el símbolo correcto.

## Integración de las referencias

El archivo [antecedentes.bib](antecedentes.bib) contiene seis registros. La clave `li` ya existe en la bibliografía original y debe quedar una sola vez al combinar las entradas. Se verificaron los datos editoriales en Crossref mediante los DOI y el preprint en DataCite. El campo `pages` conserva los identificadores de artículo 4 y e1728 para que los imprima `elsarticle-num`. El trabajo de Delgado-Pérez et al. apareció en línea en 2020 y pertenece al volumen 31(5) de 2021.

Se compiló la bibliografía por separado con pdfLaTeX, BibTeX y `elsarticle-num`. Se comprobaron las seis entradas, la impresión de e1728 y la presencia de los seis enlaces DOI en el PDF de prueba.
