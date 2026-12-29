# Information and Software Technology · Segunda lectura simulada

**Dictamen único · APPROVE**

*Auditing interpreter changes when program semantics and task requirements disagree* · Research Paper · Semántica, pruebas formales y novedad matemática. Modelo indicado para la simulación — GPT-6.3 Astra Ultra. Este dictamen independiente se refiere al mérito científico del manuscrito. Carece de efectos editoriales y no sustituye la revisión ni la aprobación del autor.

**Versión revisada** — Candidata v4.1, commit `bc11ed7c705f59de9f6e7c446d2e954d718b8922`, coincidente con HEAD local y la rama principal remota al comprobarlos. PDF de 35 páginas con SHA-256 `94db608f9fb29efc73bb14ab6983c4431f24b1a020c43da2d761dc3d4561e693`. Contrasté los cambios del fuente con v4.0 y examiné visualmente las páginas 16, 20, 24–25 y 28–29.

## Fundamento

Los tres puntos de mi primera revisión quedan resueltos. El dominio de entrada y la inicialización están definidos en §5.1. La proposición 3 fija exactamente los códigos y su orden de lectura, lo que excluye el contraejemplo de bits invertidos. §2 distingue las dos restricciones binarias de las explicaciones para un único umbral, tratadas, por ejemplo, por [Barceló y colaboradores, proposición 6](https://proceedings.neurips.cc/paper_files/paper/2020/file/b1adda14824f50ef24ff1c05bb66faf3-Paper.pdf). Los destacados limitan correctamente las afirmaciones de verificación formal y cobertura del palíndromo.

**Decisiones y certificados, §7.3.** Ejecuté `sensitivity.py` y reconstruí por separado los conjuntos de contribuciones fila a fila desde los dos TSV originales. Enumeré las combinaciones de ambos estratos en los 147 cortes y en ambos sentidos. Se confirma la ausencia de cambios de decisión para k = 0 y 1 en el sentido original. A 256 el techo conjunto es 14 frente a 34 para el menor máximo marginal. Al invertir la comparación, 366 es el único corte donde diverge la decisión estricta. El techo conjunto es 0 y el marginal 2. El texto diferencia correctamente esta prueba de posibilidad de la garantía universal adelantada al retener celdas.

Con las 275 parejas completas a 452 obtuve S ∈ [−219,253] y H ∈ [−247,225]. Ocultar más parejas solo amplía las posibilidades. Al final elegí las 240 parejas de conflicto y las últimas 32 unánimes, en lugar de las primeras 32 del script. Resultan S ∈ [1,479] y H ∈ [−479,−1]. Las 272 parejas alcanzan el mínimo porque 271 contienen apenas 542 celdas. Recompilé las pruebas de contratos, mínimo y coste con Lean 4.12.0.

**Portabilidad, §§6.5 y 8.3.** Repetí la ejecución nativa con Go 1.27.5 y CPython 3.12.14, también con 3.12.4. Se reprodujeron los registros y el resumen. Regeneré por separado el dominio, contrasté cada cadena con la [gramática de SemVer](https://semver.org/) y comprobé las diferencias de dígitos y anclaje documentadas por [Python](https://docs.python.org/3.12/library/re.html) y [Go](https://go.dev/src/regexp/syntax/doc.go). De 15.944 cadenas, 154 eran válidas. Las 5.360 discrepancias por dígitos y las tres por salto de línea son disjuntas. Bajo el referente Python, 2 × 15.945 − 10.726 da 21.164 celdas. Cambiar el referente invierte S y deja H fijo.

## Límites

El panel de portabilidad explora un [problema conocido](https://github.com/semver/semver/issues/1266) y dos requisitos hipotéticos. El manuscrito evita atribuir un defecto a los motores o inferir prevalencias. El oráculo abreviado se justifica únicamente en este dominio de una inserción. No repetí todo JFLAP en esta ronda ni evalué una publicación posterior al commit. No encuentro obstáculos científicos pendientes para esta versión.
