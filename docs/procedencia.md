# Origen docente, créditos y alcance de la autoría

**Autor propuesto del manuscrito**

Gabriel Hurtado Avilés

**Origen**

Curso de Teoría de la Computación, Escuela Superior de Cómputo, Instituto Politécnico Nacional. El profesor seleccionó el caso de estudio, explicó la codificación y documentó las discrepancias de la lámina III-225. El punto de partida es la [máquina de cuatro cintas y el ejemplo 2 de Copstein y Melo](https://github.com/rcopstein/universal-turing-machine/tree/6103b3a7491a002264da34b404dbf1998778c99c). Se distinguen la implementación publicada en ese repositorio y el motor que la ejecuta en JFLAP.

**Antecedentes del alumnado**

El [README del curso mantenido por Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/7135261378cbabd61e075e35a14a73af2e621417/README.md#L8) identifica al profesor. La Práctica 9 [explica la selección de la máquina](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/7135261378cbabd61e075e35a14a73af2e621417/Practicas/practica9/docs/practica9/02-mtu-jflap.md#L19), [reconoce una indicación docente sobre el movimiento S](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/7135261378cbabd61e075e35a14a73af2e621417/Practicas/practica9/docs/practica9/03-correcciones-mtu.md#L136) y [cita las diapositivas de la Unidad III](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/7135261378cbabd61e075e35a14a73af2e621417/Practicas/practica9/docs/practica9/bibliografia.md#L11). La implementación de las correcciones y la evaluación que describe su [informe](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/7135261378cbabd61e075e35a14a73af2e621417/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) se atribuyen a Rico Espluga.

**Evidencia docente fechada**

Se consultaron en modo de lectura cinco cursos archivados de TC y el curso vigente. Se preservan los enlaces únicamente en el registro local privado del profesor. Las publicaciones y consignas revisadas permiten establecer lo siguiente.

| Fecha del registro | Evidencia que sustenta |
| --- | --- |
| 16 y 17 de diciembre de 2024 | En dos grupos la Práctica 9 ya señalaba los repositorios de CS 154 y de Copstein y Melo como referencias para diseñar y probar una MTU en JFLAP. |
| 5 de junio de 2025 | Se repite la consigna con ambas referencias en un nuevo periodo. |
| Enero y junio de 2026 | Las prácticas adjuntas vuelven a incluir ambos modelos. En junio se pide probar los dos y documentar la codificación. El adjunto de enero conserva una fecha interna de 2025. |
| 12 de diciembre de 2026 | El anuncio del profesor pide estudiar la representación del movimiento S, señala las diferencias de la lámina III-225 y solicita contrastar las ejecuciones y documentar ajustes. |

Esta evidencia acredita la continuidad del problema docente y la indicación técnica sobre S. Las publicaciones se pueden editar y la fecha de publicación no fecha de forma independiente cada parte del material. La consigna de 2024 no establece que ya se hubieran identificado entonces todos los contraejemplos ni todas las reparaciones. El anuncio de 2026 no da la cadena exacta de S. El README de Rico Espluga consigna como fecha de entrega el mismo 12 de diciembre. El commit posterior no acredita el orden de las aportaciones en ese día.

El profesor informa de soluciones entregadas en cursos anteriores. No se han cotejado individualmente. Se reconoce colectivamente al alumnado sin identificar a estudiantes con trabajos privados. Las medidas sobre la revisión de Rico Espluga se obtuvieron de nuevas ejecuciones del JFF publicado por él.

**Procedencia técnica**

Se consultaron las soluciones anteriores durante la identificación del problema. No se presenta este proceso como desarrollo a ciegas. El generador construye el XML desde una tabla propia de fases y transiciones. El diseño, las herramientas, el análisis piloto y los textos se elaboraron con asistencia de Codex de OpenAI. Los resultados proceden de ejecutar el modelo generado en JFLAP 7.1 y el simulador de referencia de Python. Se mantuvieron fuera del repositorio los archivos del alumnado, el JAR, los historiales de chat y los materiales privados del curso.

**Borrador de reconocimiento para el manuscrito**

> This research originated in the Theory of Computation course taught by Gabriel Hurtado Avilés at ESCOM, Instituto Politécnico Nacional. The course examined discrepancies between an ordinary Turing machine and its simulation using the four-tape model by Copstein and Melo. The author acknowledges the students who explored this problem in class, including Juan Diego Rico Espluga, whose publicly documented implementation addressed limitations of the earlier model.

Antes de enviar, obtener conformidad para el agradecimiento nominal si lo exige la revista y citar formalmente las implementaciones. La autoría individual es una propuesta de trabajo. El autor deberá dirigir y revisar críticamente el diseño y el análisis, validar el código y los resultados, redactar o revisar el manuscrito, aprobar su versión final y asumir la responsabilidad por su contenido. Si otros participantes hacen aportaciones que cumplan los criterios de autoría se deberá revisar la firma antes del envío. La [guía de la revista](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors) exige declarar el uso de IA generativa en la elaboración del manuscrito. Registrar también en el método la asistencia que afecte al software y a la investigación.
