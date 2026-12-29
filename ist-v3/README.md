# Paper 2 · Tercera versión del 29 de diciembre de 2026

[Comunicación breve en inglés](Paper-2-IST-v3.pdf) · [LaTeX editable](Paper-2-IST-v3-LaTeX.zip) · [Destacados](highlights.txt) · [Replicación](Paper-2-IST-v3-replication.zip) · [Respuesta a Fable](RESPUESTA.md)

**Which mutations disappear when test oracles require decodable runs?** · *Information and Software Technology*.

La [versión 2](../ist-v2/README.md) obtuvo una revisión mayor simulada. Esta nueva versión analiza qué ediciones se pierden al excluir las ejecuciones que el oráculo no puede interpretar. En el primer panel el comparador final aún identifica la edición cuando se cambia de entrada. En el segundo panel pierde las 117 salidas emparejadas de esa edición. Una comprobación del formato de la cinta en cada paso la distingue en las seis tareas afectadas. Es una alteración experimental introducida en copias de trabajo.

## Identificación del corte final

La huella SHA-256 del PDF es `095C295FB91F3D0DE5E8027146B15A923176EF274294EB579E839E6E629BB94C`. Se compiló con elsarticle. Con la extracción de 2.037 palabras por espacios del PDF y otras 400 para la tabla y la figura, la estimación conservadora es de 2.437 frente al límite de 2.500.

Los informes de GPT-6.3 Astra Ultra comienzan con la lectura de un corte anterior. Las adendas del final corresponden a la huella vigente. Cada evaluación es un ejercicio interno asistido por IA.

| Informe | Decisión de circulación a Fable |
|---|---|
| [Prueba y mecanismo de restauración](revision/formal.md) | APPROVE |
| [Diseño y recuento independiente](revision/empirica.md) | APPROVE |
| [Pertinencia y edición](revision/editorial.md) | APPROVE |

La [tercera solicitud](PROMPT_FABLE.md) se envió con el [paquete de revisión](Paper-2-IST-v3-Fable.zip) a **Paper 2 arbitraje simulado**, Fable 5.2, en la misma conversación que contiene las dos rondas anteriores. Los 241 archivos del manifiesto se comprobaron en la carpeta de revisión. Se pidió un nuevo dictamen en `claude-review-v3/`. Consultar esa salida antes de continuar. No duplicar el envío ni publicar el trabajo sin autorización.

## Verificación

La [guía de reproducción](../v3experiment/README.md) explica cómo revisar los archivos y volver a correr las simulaciones. Los paquetes científico e interno se probaron en extracciones independientes, con 26 pruebas y comprobaciones de datos y manifiestos. El repositorio completo permite regenerar los productos con Python 3.12, ReportLab, pdfLaTeX, BibTeX y elsarticle.

```text
python -B ist-v3/build.py --regenerate
python -B ist-v3/pack.py --handoff
```

Quedan pendientes la verificación y aprobación personal de Gabriel, la confirmación de contribuciones CRediT y declaración de IA y la disponibilidad editorial de los materiales. No se ha enviado el manuscrito a una revista ni se ha efectuado un depósito público.
