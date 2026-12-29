# Ronda de control interno de la versión 1

**Resultado del 28 de diciembre de 2026 · 3 de 3 APPROVE para la lectura crítica de Claude.**

Tres agentes de IA con contextos separados revisaron el primer corte completo de 23 páginas [14d3ad7](https://github.com/gabrielhuav/mtu-conformance/commit/14d3ad724b9014b1d01dfba0d085be68d1ea0b85). Tras las enmiendas, los mismos tres agentes volvieron a revisar sus respectivas áreas. Las adendas de los tres informes corresponden al [PDF de 24 páginas](../Paper-2-IST-v1.pdf) de [8cd50fb](https://github.com/gabrielhuav/mtu-conformance/commit/8cd50fb22a3b121a48b474372a08a49e38ffd150).

**SHA-256 del PDF al que se refieren las tres adendas**

`C7FB64865C56193FC9DD7C329202B5506D589C9D36151C21213D3966FF4E99D6`

| Lectura | Decisión | Cambios comprobados |
| --- | --- | --- |
| [Formal](formal.md) | APPROVE | Origen físico de T2, posiciones de T1 por fase, presupuesto común de reglas simuladas y predicado de búsqueda. |
| [Empírica](empirica.md) | APPROVE | Comparación de ambos extremos en la tabla 4 y separación de salidas tempranas de las diferencias en índices comunes. Se extendió el verificador de datos. |
| [Editorial](editorial.md) | APPROVE | Resumen por panel, casos evaluables, cinco destacados, referencias directas a JFLAP y Lean y fuentes de software. |

Los informes conservan el dictamen inicial y la adenda. Para el primer corte regía otra huella. El verificador de fuentes cuenta palabras del resumen por espacios y el lector del PDF puede separar las etiquetas del cuerpo.

**Recomendación abierta de estilo.** En la siguiente versión conviene comprobar si el lector del resumen entiende que la igualdad de variantes entre T y A se limita a pares terminados y decodificables. La tabla 3 y el cuerpo imponen esa condición. Una opción que se deja para la siguiente lectura es “On completed pairs, full traces and history-sensitive terminal records identified the same variants.” Se mantiene el PDF evaluado sin alteraciones.

**Alcance.** Es una evaluación interna de preparación para una segunda herramienta de crítica. Las tres decisiones proceden de agentes de IA de un mismo entorno. No son dictámenes de revisores humanos independientes ni anticipan una decisión editorial. El autor aún debe comprobar el trabajo y aprobar su versión definitiva. Los trámites pendientes constan en [SELECCION.md](../SELECCION.md).
