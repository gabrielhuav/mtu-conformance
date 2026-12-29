# Which mutations disappear when test oracles require decodable runs?

**Versión 3.2 de trabajo** · Short Communication en plantilla de Elsevier · Gabriel Hurtado Avilés

[PDF](Paper-2-IST-v3.2.pdf) · [LaTeX para Overleaf](Paper-2-IST-v3.2-LaTeX.zip) · [Destacados](highlights.txt) · [Resultados y límites](../research-audit/README.md) · [Historial de versiones](../HISTORIAL.md)

## Decisión científica

No recomendaría presentar la 3.1 como prueba general de la suficiencia de los oráculos finales. El dictamen simulado trató las observaciones de aquella revisión. No midió la probabilidad de aceptación. El borrador 3.2 conserva el estudio como comunicación breve y centra la aportación en cómo los requisitos de lectura y terminación cambian las ediciones que llegan a compararse.

La hipótesis sobre el conjunto original se conserva. Las secciones 3 a 6 identifican qué ocurre al retirar cambios de movimiento, por qué varía el resultado con las tareas y cómo se comporta un cambio análogo en otra representación. El análisis por edición y el contraste en tres cintas son posteriores. Los dos paneles no se tratan como replicaciones independientes. La nueva documentación permite seguir la exclusión desde el registro hasta la figura y volver a ejecutar las máquinas.

El caso de curso merece un tratamiento distinto. La [comparación de tres veredictos](../research-audit/three-oracles.md) y la [familia infinita](../research-audit/course/zeros.md) ofrecen una pregunta verificable sin depender de defectos inyectados. El ejemplo es anterior y una sola tabla limita la generalización empírica. Conservarlo como línea de investigación separada evita adjudicar al artículo corto evidencia de otro estudio.

## Criterio editorial

*Information and Software Technology* aparece en el [listado institucional de JCR 2025 publicado en junio de 2026](https://uefiscdi.gov.ro/resource-832709-JCR-2025.iunie-2026.site.pdf#page=187) como JIF Q1 en Software Engineering y Q2 en Information Systems. El cuartil clasifica la revista por categoría. La [vía de suscripción](https://www.sciencedirect.com/journal/information-and-software-technology/about/insights) no cobra publicación al autor.

La [guía de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors) contempla comunicaciones breves de hasta 2.500 palabras, referencias incluidas, y asigna 200 a cada tabla o figura. En esta compilación la estimación conservadora es de 2.456 unidades, contando también el texto extraído de la portada, los pies y la tabla. El depósito y la cita de datos siguen la opción C. La versión enlaza la publicación de GitHub. Conviene añadir un identificador persistente de archivo y la licencia que el autor decida antes del envío.

No se han certificado aportaciones nuevas del autor ni su revisión humana. Confirmar texto, autoría, condiciones de uso de los materiales y declaración de IA antes de cualquier envío. No consta decisión de la revista.

## Construcción

Con Python 3.12, ReportLab 4.4.9, pdflatex, BibTeX y elsarticle, ejecutar `python ist-v3-2/build.py --regenerate`. El programa compila en una carpeta limpia, comprueba las citas y prepara el ZIP. La versión 3.1 permanece sin cambios.

SHA-256 del PDF `cef2f299cd9f9373087699be63b5e8eea2a7eed2822b21fc8c35a1077a1f1249`.
