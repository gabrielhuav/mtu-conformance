# Paper 2 · Primer borrador integrado

**Beyond output equivalence**

*Semantic and cost-based conformance testing of universal Turing machine interpreters*

[PDF con firma](paper-2.pdf) · [PDF sin firma](paper-2-anonymous.pdf) · [LaTeX para editar](paper-2-source.zip) · [Highlights](highlights.txt) · [Dictámenes y respuestas](../review/README.md)

El borrador en inglés propone a Gabriel Hurtado Avilés como único autor, sujeto a validación humana. La [nota sobre la Unidad III y la práctica 9](course-notes.md) documenta el origen de la pregunta, la convención de aceptación, los trabajos de Copstein y Melo y la implementación publicada de Juan Diego Rico Espluga. Los reconocimientos al alumnado no establecen prioridad entre entregas.

## Lectura y reproducción

1. En la página 3 se presenta el intérprete de cuatro cintas. En el [simulador sin conexión](../simulator/MTU.html) se puede repetir la figura 1 mediante un avance de **Regla** sobre `0101`.
2. Las páginas 7 a 9 distinguen ejecución correcta de una tabla, cumplimiento de la tarea y detección de una alteración. Las páginas 10 y 11 explican el lema de coste, los controles negativos y las mediciones de observación en línea.
3. Para editar en Overleaf, importar el ZIP de fuentes y elegir `main.tex` con pdfLaTeX. La variante sin firma usa `anonymous.tex`. Para compilar localmente ejecutar `python manuscript/build.py` desde la raíz. El proceso realiza dos pasadas por versión.
4. Para repetir la auditoría sin conexión ejecutar `python review/check.py` desde la raíz. Los [recuentos](audit.json) mantienen separadas las baterías y las cotas. Para la máquina formal y sus supuestos consultar la [demostración](../proof/README.md).

El trabajo se mantiene en un repositorio privado. La revisión editorial es un ejercicio interno. Las declaraciones de autor y el acceso a los materiales deberán completarse antes de cualquier envío.
