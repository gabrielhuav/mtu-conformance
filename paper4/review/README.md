# Revisión simulada del artículo largo

[Artículo 4.1](../article/Paper-2-IST-v4.1.pdf) · [Material de réplica](../README.md) · [Respuesta a los árbitros](changes.md) · [Versión 4.0 evaluada](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.0)

Se usaron tres sesiones separadas de GPT-6.3 Astra con esfuerzo Ultra. Cada una emitió un juicio inicial y revisó el candidato corregido. La independencia se refiere al trabajo separado de las sesiones. Las tres comparten modelo. Sus recomendaciones constituyen una revisión interna simulada y no corresponden a un arbitraje de la revista.

| Especialidad | [Versión 4.0](https://github.com/gabrielhuav/mtu-conformance/tree/4a7efceafe6659d99fd0c39b5112fb2d4dc6839f/paper4) | [Candidato 4.1](https://github.com/gabrielhuav/mtu-conformance/tree/bc11ed7c705f59de9f6e7c446d2e954d718b8922/paper4) | [PDF definitivo de esta ronda](https://github.com/gabrielhuav/mtu-conformance/blob/a87373e08cd709c047c0244b3adb228394ee57fc/paper4/article/Paper-2-IST-v4.1.pdf) |
|---|---|---|---|
| Semántica y pruebas | [MINOR REVISION](r1/theory.md) | [APPROVE](r2/theory.md) | [APPROVE](final/theory.md) |
| Evidencia y reproducción | [MINOR REVISION](r1/empirical.md) | [APPROVE](r2/empirical.md) | [APPROVE](final/empirical.md) |
| Novedad y adecuación a IST | [MAJOR REVISION](r1/editorial.md) | [APPROVE](r2/editorial.md) | [APPROVE](final/editorial.md) |

El control final se limitó a comprobar diferencias de redacción, referencias e identidad del archivo después de los ajustes opcionales. El PDF de 35 páginas tiene SHA-256 `0a94e5cfd6a7fdb2bbc985956c23d9aefeb1f428d9ce636358633851cbcb3db6`. El manuscrito conserva la declaración de que la revisión del autor sigue pendiente.

## Revisión posterior

Se remitió a Claude Fable 5.2 el mismo PDF, el [encargo](fable/prompt.md), las fuentes y los materiales de comprobación, sin incluir estos dictámenes en la carpeta entregada. La recepción del encargo y un dictamen científico son hechos distintos. Al publicar esta versión la revisión de Fable sigue pendiente.

El conjunto de 4.1 se reconstruyó desde los archivos versionados y se comprobó con dos procedimientos. El verificador autónomo cotejó 71 archivos internos. La repetición con JFLAP, JDK y Lean contrastó las series de ejecuciones de las máquinas. La prueba de portabilidad se ejecutó también en Go y Python. Las limitaciones de cada recuento se explican en la [guía del suplemento](../archive/README.md).
