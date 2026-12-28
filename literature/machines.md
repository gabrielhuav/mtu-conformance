# Antecedentes de simulación y conformidad de máquinas de Turing

Consulta exploratoria del 27 de diciembre de 2026. La pregunta es qué fallos deja pasar el resultado final y cómo comprobarlos en intérpretes que codifican de manera distinta un mismo paso. La [procedencia de los programas](../docs/procedencia.md) se documenta por separado.

## Antecedentes próximos

1. **Susan H. Rodger y Thomas W. Finley (2006).** [*JFLAP: An Interactive Formal Languages and Automata Package*](https://jflap.org/csed/jflap/jflapbook/), [§9.3.2, p. 138 y fig. 9.13](https://jflap.org/jflapbook/jflapbook2006.pdf#page=154). Su `ex9-universal` separa programa, cinta y estado en tres cintas y codifica L, S y R. Es un antecedente directo de la arquitectura. El presente prototipo añade una cinta de movimientos y coteja las configuraciones reconstruidas de tres intérpretes. La [cuarta implementación](../rodger/README.md) se incorporó posteriormente como control en JFLAP 7.1.

2. **Sumitha C. H y Krupa Ophelia Geddam (2011).** [*Implementation of Recursively Enumerable Languages in Universal Turing Machine*](https://doi.org/10.7763/IJCTE.2011.V3.298), [§§III–IV, p. 155 y figuras 3–4](https://www.ijcte.org/papers/298-L344.pdf#page=3). Ilustran en JFLAP una MT y una MTU para la misma tarea sobre palabras de la forma aⁿbⁿcⁿ. Explicitan el coste de varios movimientos por paso y un límite de diez estados en la máquina simulada. Aquí se decodifican observaciones tras cada regla de la fuente en varios modelos y se comparan automáticamente con una referencia.

3. **Marco T. Morazán, Oliwia Kempinski y Andrés M. Garced (2025).** [*Design Support for Multitape Turing Machines*](https://doi.org/10.4204/EPTCS.424.1), [§§2.1–2.2 y 4](https://arxiv.org/pdf/2508.03638#page=3). En el lenguaje FSM trabajan con trazas de configuraciones, predicados invariantes por estado y grafos de cómputo. El contraste relevante aquí es la correspondencia entre codificaciones externas. Por ejemplo, al traducir S a R y L en CS 154 se comprueba la etapa auxiliar y se conserva una observación lógica después de L.

4. **Andrea Asperti y Wilmer Ricciotti (2015).** [*A formalization of multi-tape Turing machines*](https://doi.org/10.1016/j.tcs.2015.07.013), [§7, figuras 1–2 y §11](https://www.pure.ed.ac.uk/ws/portalfiles/portal/23785532/turing_final_1.pdf#page=21). Su máquina de tres cintas en Matita simula un paso mediante `unistep`, especifica posiciones de las cabezas y demuestra resultados de corrección y terminación. El antecedente cubre la descomposición del paso lógico. Nuestra evaluación mide también la correspondencia con las configuraciones que devuelve el motor real de JFLAP.

5. **Yannick Forster, Fabian Kunze y Maximilian Wuttke (2020).** [*Verified Programming of Turing Machines in Coq*](https://doi.org/10.1145/3372885.3373816), [§8, teoremas 8.1–8.3](https://www.ps.uni-saarland.de/Publications/documents/ForsterEtAl_2019_VerifiedTMs.pdf#page=11). Verifican una universal en Coq y acotan su tiempo y espacio. En este proyecto conviene separar la [prueba abstracta en Lean](../proof/README.md), la inspección del XML y las mediciones de transiciones en JFLAP. Una coincidencia experimental de conteos no certifica el ejecutor Java ni el compilador Python.

6. **Guillermo Polito, Stéphane Ducasse y Pablo Tesone (2022).** [*Interpreter-guided Differential JIT Compiler Unit Testing*](https://doi.org/10.1145/3519939.3523457), [PLDI 2022](https://pldi22.sigplan.org/details/pldi-2022-pldi/32/Interpreter-guided-Differential-JIT-Compiler-Unit-Testing), [§§2.2–2.4 del manuscrito](https://rmod-files.lille.inria.fr/Team/Texts/Papers/Poli22a-InterpreterGuided-PLDI-22.pdf#page=4). Usan la semántica ejecutable de un intérprete para generar pruebas y contrastar instrucciones con compiladores JIT de Pharo. Aquí hay que recuperar una misma configuración de la MT fuente desde representaciones físicas distintas, incluso cuando cambia el número de pasos simulados.

7. **Hang Du, Vijay Krishna Palepu y James A. Jones (2024).** [*Ripples of a Mutation — An Empirical Study of Propagation Effects in Mutation Testing*](https://doi.org/10.1145/3597503.3639179), [§§2–3 y figura 1](https://labsoft-ufmg.github.io/seminars/2024a/icse2024du.pdf#page=2). Distinguen la alteración del estado, su propagación y la capacidad de una prueba para revelarla. En el [control de escritura y restauración](../results/recovery.tsv) una discrepancia se borra antes de finalizar. Interesa medir por separado esa recuperación y el caso en que una diferencia terminal persiste pero el veredicto la oculta.

## Qué conviene defender

La [comparación entre intérpretes](../observables/README.md) cobra interés al publicar las funciones de proyección, las condiciones de alineación y el primer paso divergente reproducible. Para medir su aporte, evaluar con los mismos casos el veredicto, la cinta final, la configuración terminal completa y cada configuración lógica. Separar fallos sembrados en el intérprete de cambios en la máquina fuente, y los controles diseñados de una batería reservada. Una comparación favorable en un ejemplo elegido demuestra posibilidad. Estimar frecuencia exige una muestra independiente.

## Búsqueda y límites

Consultas ejecutadas en el buscador web, entre otras, con comprobación posterior de títulos, apartados y enlaces en las fuentes disponibles.

- `"JFLAP" "universal Turing machine" simulation example tape 9.3.2 Rodger Finley`
- `"Turing machines" "differential testing" Turing machine simulator verification testing oracle configurations comparisons tape head`
- `"formalization" "universal Turing machine" multi-tape verified steps correctness Asperti Forster Coq Lean`
- `"interpreter-guided differential jit compiler unit testing" steps semantic execution expected results snapshot states`
- `"weak mutation" state infection "masking" tests coincidental correctness masking mutated programs testing transient failure tester DOI java discrepancy infection propagation`

Dos consultas adicionales en la búsqueda de literatura con cobertura de arXiv.

- `differential testing equivalence of Turing machine simulators JFLAP trace`
- `formal verification universal Turing machines simulation step compile Turing machines logarithmic alphabet reduction`

Selección dirigida de trabajos que cubren al menos una de las dimensiones de la pregunta. La cobertura depende del índice web, el idioma y el texto accesible. Se consultaron fuentes primarias y versiones depositadas por sus autores. Para el libro de JFLAP se usó el extracto indexado de la sección citada. Quedan pendientes búsquedas estructuradas en bases bibliográficas y rastreo sistemático de citas. Esta selección no establece prioridad científica.
