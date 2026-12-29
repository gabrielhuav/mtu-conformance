# Paper 2 · Versión 3.1 del 29 de diciembre de 2026

**Which mutations disappear when test oracles require decodable runs?** · *Information and Software Technology* · Short Communication.

[Leer las siete páginas](Paper-2-IST-v3.1.pdf) · [LaTeX para Overleaf](Paper-2-IST-v3.1-LaTeX.zip) · [Destacados editables](highlights.txt) · [Código y datos](Paper-2-IST-v3.1-replication.zip) · [Verificaciones del autor](REVISION_AUTOR.md)

## Estado científico

**Cierre de Fable 5.2 · Aceptar en la simulación científica.** El [dictamen de cierre](revision/fable/01-cierre.md) da por resueltas S1–S4 sin nuevos errores numéricos. El [recuento de Fable](revision/fable/salida-contexto.txt) reproduce las lecturas del registro. Fable auditó las tablas. La ejecución de JFLAP se hizo en el proyecto local. Se preserva la huella exacta de esta versión. La decisión editorial real solo corresponde a la revista.

La [versión 3](../ist-v3/README.md) recibió una recomendación de revisión menor en la tercera ronda de Fable 5.2. La [respuesta a S1–S4](RESPUESTA.md) explica los cambios de esta versión. Son 26.928 pruebas del panel original y 6.350 del panel de transductores. Las repeticiones instrumentadas comprueban el mecanismo sin aumentar esos números.

En el primer panel, 91 ejecuciones terminaron con la firma esperada después de una violación del formato. En otras 89 salidas de la misma edición el hueco persistió. En el segundo panel, esa edición dejó una firma idéntica en sus 117 terminaciones emparejadas y alcanzó el límite junto con su control en otra entrada. Las tres políticas de salida, atasco y corte dejaron la edición sin señal en este segundo panel. El invariante intermedio permitió distinguirla. Se trata de un cambio artificial y el resultado depende de las entradas.

Los tres revisores simulados de GPT-6.3 Astra Ultra autorizaron que Fable comprobase el cierre de las observaciones en el mismo PDF. El [informe formal](revision/formal.md) cubre las transiciones y el dibujo. El [informe empírico](revision/empirica.md) verifica los denominadores y el [informe editorial](revision/editorial.md) evalúa las correcciones. La [solicitud de confirmación](PROMPT_FABLE.md) se entregó en el mismo hilo con el [paquete privado](Paper-2-IST-v3.1-Fable.zip). No duplicar el envío.

## Comprobaciones

- SHA-256 del manuscrito `CC153357D95935066AB4EF34D32D1071B0C9D12182DF5FD3C1739E8F2D2F7FBB`. La recompilación a partir del paquete científico, regenerando la figura, produjo el mismo PDF byte a byte.
- La portada, resumen de cinco apartados, tabla, figura y doce referencias están incluidas en el cómputo conservador. Se extrajeron 2.071 elementos separados por espacios. Añadir otras 400 palabras por figura y tabla da 2.471 frente al máximo de 2.500. La editorial aplicará su propio recuento.
- Pasaron 26 pruebas en cada archivo extraído y por separado los controles de mecanismos, políticas y manifiestos. [Cómo repetirlos](../v3experiment/README.md). Para revisar la numeración del XML consultar el [seguimiento de contexto](../v3experiment/context/README.md).
- La versión científica excluye el arbitraje privado. El paquete de Fable añade los dictámenes, instrucciones y notas. Ninguna versión contiene el JAR de JFLAP, el JFF del alumno, datos de Classroom ni historiales de conversaciones.

## Reproducción del manuscrito en el repositorio

```text
python -B ist-v3-1/build.py --regenerate
python -B ist-v3-1/pack.py --handoff
```

Se necesitan Python 3.12, ReportLab, pdfLaTeX, BibTeX y elsarticle. El segundo comando requiere la copia Git de la investigación. Las instrucciones de ejecución de JFLAP se encuentran en el paquete científico.

La aprobación del autor y el depósito se gestionan por separado. No hay aprobación humana registrada ni envío a la revista. Mantener privado el expediente de revisión.
