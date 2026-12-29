# Paper 2 · Segunda versión, 29 de diciembre de 2026

[Manuscrito en inglés](Paper-2-IST-v2.pdf) · [LaTeX editable](Paper-2-IST-v2-LaTeX.zip) · [Destacados](highlights.txt) · [Paquete científico](Paper-2-IST-v2-replication.zip) · [Respuesta a M1–M7](RESPUESTA.md)

**What can an interpreter test miss when final tapes and step counts agree?** Comunicación breve para *Information and Software Technology*. La categoría se ajustó después del rechazo simulado del Research Paper de 24 páginas. El manuscrito vigente tiene siete páginas y SHA-256 `C01EC0148993DD7B45D5B4D27E5406EC9F752685E43DA7EDC00D3177A13AF4BB`.

## Registro de revisión

Los tres informes de GPT-6.3 Astra Ultra corresponden a evaluaciones internas simuladas. Al final de cada archivo hay una adenda con la lectura del PDF vigente. La huella al inicio de cada informe identifica el corte anterior sobre el que se pidieron cambios.

| Revisión | Juicio simulado sobre el texto final | Circulación interna a Fable |
|---|---|---|
| [Semántica y prueba](revision/formal.md) | Favorable en el ámbito formal | APPROVE |
| [Experimento y reproducibilidad](revision/empirica.md) | Favorable como comunicación breve en el ámbito empírico | APPROVE |
| [Adecuación editorial](revision/editorial.md) | Favorable al arbitraje externo | APPROVE |

Se envió la [solicitud](PROMPT_FABLE.md) junto al [paquete privado](Paper-2-IST-v2-Fable.zip) a la conversación existente **Paper 2 arbitraje simulado** de Fable 5.2. El mensaje quedó registrado y el modelo inició la segunda ronda. El nuevo dictamen se solicitó en `claude-review-v2/` del espacio de revisión. No repetir el envío. No confundir estas aprobaciones de circulación interna con aceptación de la revista. La verificación humana, la autorización del autor y el tratamiento público de los datos siguen abiertos.

## Reproducción

El [protocolo](../v2experiment/plan.md) precede a las nuevas ejecuciones. La [guía](../v2experiment/README.md) distingue el recuento de las tablas de la regeneración en JFLAP. Dentro del repositorio se pueden reconstruir los productos con Python 3.12, ReportLab y TeX.

```text
python -B -m v2experiment.check
python -B ist-v2/build.py --regenerate
python -B ist-v2/pack.py --handoff
```

El paquete científico incluye el PDF y excluye las revisiones. El archivo para Fable incluye además la respuesta, las notas bibliográficas, el ZIP LaTeX y las tres revisiones. Se verificaron ambas extracciones por separado. Los registros internos de curso, las transcripciones, las copias de trabajo de terceros y los temporales no forman parte de los paquetes.
