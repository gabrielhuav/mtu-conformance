# Revisión editorial simulada de IST · ronda 2

**Dictamen científico único — APPROVE**

**Modelo de la simulación** — GPT-6.3 Astra Ultra. Revisión independiente para el autor como *Research Paper*, sin participación ni decisión de *Information and Software Technology*. 29 de diciembre de 2026.

**Candidato v4.1** — [Manuscrito en el commit bc11ed7c705f59de9f6e7c446d2e954d718b8922](https://github.com/gabrielhuav/mtu-conformance/blob/bc11ed7c705f59de9f6e7c446d2e954d718b8922/paper4/article/main.tex). PDF de 35 páginas, SHA‑256 `94db608f9fb29efc73bb14ab6983c4431f24b1a020c43da2d761dc3d4561e693`.

## Fundamento

La revisión resuelve mis tres objeciones científicas. Para un equipo que evalúa un cambio de intérprete, el artículo identifica qué puede concluir a partir de registros parciales, qué evidencia debe conservar y cuándo revisar el requisito antes de revertir el cambio. La contribución es suficientemente precisa y útil para el [ámbito de pruebas y validación de IST](https://www.sciencedirect.com/journal/information-and-software-technology/about/aims-and-scope). La evidencia sustenta un método para suites binarias fijas. La frecuencia de estos casos en producción sigue abierta.

1. **Atribución y novedad, líneas 60, 94–98, 203 y 354–358.** Se acreditan las trazas, ambos diagnósticos y la prueba del blanco documentados por [Rico Espluga, §5](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md#L184-L214). Se distinguen las dos posiciones finales de cabeza y la reutilización de datos propios. Frente a [razones suficientes para un umbral](https://proceedings.neurips.cc/paper_files/paper/2020/file/b1adda14824f50ef24ff1c05bb66faf3-Paper.pdf#page=7) y [modelos con rechazo](https://link.springer.com/chapter/10.1007/978-3-032-45473-7_11), el trabajo acota su novedad a dos cambios de error con créditos unitarios compartidos o exclusivos.
2. **Valor del cálculo conjunto, líneas 484–487.** Reejecuté `sensitivity.py`. Conservar celdas adelanta la garantía de signos de 551 a 452. Frente a los máximos marginales, la posibilidad conjunta aporta cero diferencias en los 147 límites originales para k = 0 y 1. Con límite 256, el máximo común es 14, aunque los márgenes por separado admiten 254 y 34. En sentido inverso aparece una única diferencia estricta en 366. Los contrastes posteriores están identificados como tales.
3. **Utilidad del certificado, líneas 489–494.** Confirmé los conteos de celdas y casos y la comparación con parejas completas. En 452 los 275 pares terminados no bastan y el testigo ahorra solo 15 celdas disponibles. Al final, 272 pares completos alcanzan también el mínimo de 544 veredictos. Se explica el trabajo del receptor y se evita atribuir al certificado un ahorro de ejecución.

## Nueva evidencia de portabilidad

El [diseño c65a273](https://github.com/gabrielhuav/mtu-conformance/blob/c65a273/paper4/port/design.md) precede en Git al registro de resultados y coincide con el diseño del candidato. La elección fue dirigida por el [problema Unicode ya conocido](https://github.com/semver/semver/issues/1266). Comprobé la [expresión de SemVer](https://github.com/semver/semver/blob/f99d5485190a47c0863949e7da810a5553e0ed4d/semver.md#L298-L306) y las reglas de [Go](https://go.dev/src/regexp/syntax/doc.go) y [Python](https://docs.python.org/3.12/library/re.html). Repetí el recuento sin conexión y la ejecución nativa con Go 1.27.5, CPython 3.12.14 y la especificación fijada. Los registros se reprodujeron íntegramente.

Un cálculo independiente desde el CSV confirmó 15 944 cadenas distintas, 154 válidas, 5360 discrepancias por dígitos y tres por salto de línea. Para Go → Python, (S,H) es (5363,−5363) con la referencia Python y (−5363,−5363) con la referencia Go. El primer escenario exige 21 164 veredictos. Los dos controles combinados eliminan los errores observados. Es un caso útil de elección del contrato de migración. Ambos motores siguen sus reglas y la suite dirigida no representa usos típicos.

**Ajustes de estilo opcionales.** En las líneas 565 y 576 acotaría las «dos tareas binarias» y el uso compartido de JFLAP a las máquinas de Turing. En la línea 584 escribiría «digit insertions» y nombraría el ejemplo docente al aludir a las cuatro codificaciones. Son aclaraciones locales de alcance.

## Verificación y preparación del envío

Contrasté el texto con v4.0 y la respuesta a mi dictamen. Revisé visualmente las páginas 1, 14, 20, 24–25, 28, 30–31 y 34–35. El texto y la bibliografía del ZIP LaTeX coinciden con Git. El archivo de resultados incluye los controles y registros nuevos. La estimación conservadora de 12 739 elementos extraídos más 1800 por tablas y figuras queda bajo el máximo. No repetí Lean ni JFLAP en esta ronda, ni realicé una búsqueda sistemática de prioridad.

**Trámites separados del dictamen.** La sección 6.6 documenta la asistencia computacional. De acuerdo con la [guía de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors), corresponden al autor la revisión crítica, la aprobación final y la confirmación de CRediT y de las declaraciones. Los enlaces de publicación de v4.1 están pendientes de activación y comprobación al cerrar el candidato. Esta evaluación no acredita esos actos.
